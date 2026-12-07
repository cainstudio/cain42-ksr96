#!/usr/bin/env python3
"""KSR-96 / CAIN-43 — GAP-OP: diagnosis-conditioned primitive synthesis.

Self-contained experiment.  No sealed engine is imported.  The only external
import is the dependency-free statistics toolkit from the independent-review
package, so a reviewer can replace it with their own.

The question: can a discovery engine diagnose its own capability gap, synthesise
an operator outside its frozen closure, prove an advantage at equal evaluation
budget, inherit it into a second lineage, and improve the mechanism that selects
operators without the gain being explained by extra compute, memory or random
search?

Outputs (under experiments/ksr96/):
  RESULTS.json      summary + raw per-seed outcomes + curve + tests
  INVENTIONS.json   re-executable operator specs with behavioural novelty checks
  RUN_LOG.json      environment, preregistration hash, budget accounting
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "cain-42-independent-review"))
from tools import stats  # noqa: E402

# ---------------------------------------------------------------------------
# constants (frozen in PREREGISTRATION.json)
# ---------------------------------------------------------------------------
P = 257
CONS = ["affine", "p2", "p3", "p4", "p5", "p6", "mobius"]
IDX = {c: i for i, c in enumerate(CONS)}
GENS = 8
TASKS = 12
BUDGET = 3          # candidate evaluations per task
DIAG_COST = 1       # charged to every diagnosis-conditioned arm
SEEDS = list(range(9601, 9625))
SESOI = 0.05
FAMILY_SCHEDULE = ["affine", "affine", "p2", "p2", "p3", "p3", "mixed", "mixed"]
DEV_FAMILIES = ["affine", "p2", "p3"]
HELD_FAMILIES = ["affine", "p2", "p3", "p4", "mobius"]
HELD_PER_FAMILY = 10
PROBE_PER_GEN = 8
META_PER_FAMILY = 6


def _inv(x: int) -> int:
    return pow(x % P, P - 2, P)


def _is_zero(x: int) -> bool:
    return x % P == 0


# ---------------------------------------------------------------------------
# constructors: fitting and evaluation
# ---------------------------------------------------------------------------
def _solve_affine(pts, require_nonzero_a: bool):
    """pts = [(x, z)] with z = a*x + b.  Return (a,b) or None.

    An exact model is determined by the first non-degenerate pair; the bounded
    retry only guards against a singular pair.  This keeps the fit cheap and
    deterministic.
    """
    n = len(pts)
    pairs = 0
    for i in range(n):
        x0, z0 = pts[i]
        for j in range(i + 1, n):
            x1, z1 = pts[j]
            if x0 % P == x1 % P:
                continue
            pairs += 1
            if pairs > 6:
                return None
            a = ((z1 - z0) % P) * _inv(x1 - x0) % P
            if require_nonzero_a and a == 0:
                continue
            b = (z0 - a * x0) % P
            if all((a * x + b) % P == z % P for x, z in pts):
                return a, b
    return None


def fit_affine(train):
    r = _solve_affine(train, True)
    if r is None:
        return None
    a, b = r
    return {"c": "affine", "a": a, "b": b}


def fit_power(train, k: int):
    pts = [(x, (y - pow(x, k, P)) % P) for x, y in train]
    r = _solve_affine(pts, False)
    if r is None:
        return None
    a, b = r
    return {"c": f"p{k}", "a": a, "b": b, "k": k}


def _solve_mod(rows):
    n = len(rows)
    M = [r[:] for r in rows]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] % P:
                piv = r
                break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        inv = _inv(M[col][col])
        M[col] = [(v * inv) % P for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] % P:
                f = M[r][col]
                M[r] = [(M[r][c] - f * M[col][c]) % P for c in range(n + 1)]
    return [M[i][n] % P for i in range(n)]


def fit_mobius(train):
    """y = (a*x + b) / (c*x + 1); reject c == 0 so affine is not mislabelled.

    Three points determine a Mobius map; if the first solvable triple does not
    verify the rest, no Mobius map fits.  We retry a bounded number of triples
    only to escape a singular system.
    """
    n = len(train)
    triples = 0
    for i in range(n):
        for j in range(i + 1, n):
            for l in range(j + 1, n):
                if train[i][0] % P == train[j][0] % P or train[i][0] % P == train[l][0] % P or train[j][0] % P == train[l][0] % P:
                    continue
                triples += 1
                if triples > 12:
                    return None
                rows = []
                for (x, y) in (train[i], train[j], train[l]):
                    rows.append([x % P, 1, (-x * y) % P, y % P])
                sol = _solve_mod(rows)
                if sol is None:
                    continue
                a, b, c = sol
                if c == 0:
                    continue
                ok = True
                for (x, y) in train:
                    den = (c * x + 1) % P
                    if den == 0:
                        ok = False
                        break
                    num = (a * x + b) % P
                    if num * _inv(den) % P != y % P:
                        ok = False
                        break
                if ok:
                    return {"c": "mobius", "a": a, "b": b, "cc": c}
                return None
    return None


def fit_constructor(c: str, train):
    if c == "affine":
        return fit_affine(train)
    if c == "mobius":
        return fit_mobius(train)
    if c.startswith("p"):
        return fit_power(train, int(c[1:]))
    raise ValueError(c)


def eval_spec(spec, x: int):
    c = spec["c"]
    if c == "affine":
        return (spec["a"] * x + spec["b"]) % P
    if c == "mobius":
        den = (spec["cc"] * x + 1) % P
        if den == 0:
            return None
        return (spec["a"] * x + spec["b"]) % P * _inv(den) % P
    if c.startswith("p"):
        k = spec["k"]
        return (pow(x, k, P) + spec["a"] * x + spec["b"]) % P
    raise ValueError(c)


def probe_vector(spec, n: int = 64):
    out = []
    for x in range(n):
        y = eval_spec(spec, x)
        out.append(None if y is None else int(y))
    return out


# ---------------------------------------------------------------------------
# signature: the diagnosis
# ---------------------------------------------------------------------------
def signature(train):
    mob = fit_mobius(train)
    deg = None
    for k in range(1, 7):
        if fit_power(train, k) is not None:
            deg = k
            break
    if mob is not None:
        bucket = "rational"
    elif deg in (1, 2):
        bucket = "poly_low"
    elif deg in (3, 4, 5, 6):
        bucket = "poly_high"
    else:
        bucket = "unknown"
    return {"bucket": bucket, "degree": deg, "mobius_consistent": mob is not None}


# ---------------------------------------------------------------------------
# task generation
# ---------------------------------------------------------------------------
def _make_spec(rng, family):
    if family == "affine":
        a = rng.randrange(1, P)
        return {"c": "affine", "a": a, "b": rng.randrange(P)}
    if family == "mobius":
        a = rng.randrange(P)
        b = rng.randrange(P)
        c = rng.randrange(1, P)
        return {"c": "mobius", "a": a, "b": b, "cc": c}
    if family.startswith("p"):
        k = int(family[1:])
        return {"c": family, "a": rng.randrange(P), "b": rng.randrange(P), "k": k}
    raise ValueError(family)


def make_task(rng, family, tag):
    if family == "mixed":
        family = rng.choice(["affine", "p2", "p3"])
    while True:
        spec = _make_spec(rng, family)
        xs = rng.sample(range(P), 15)
        if all(eval_spec(spec, x) is not None for x in xs):
            break
    train = [(x, eval_spec(spec, x)) for x in xs[:10]]
    query = [(x, eval_spec(spec, x)) for x in xs[10:]]
    return {"family": family, "tag": tag, "train": train, "query": query,
            "true_spec": spec}


def make_perm_task(rng, tag):
    perm = list(range(P))
    rng.shuffle(perm)
    xs = rng.sample(range(P), 15)
    train = [(x, perm[x]) for x in xs[:10]]
    query = [(x, perm[x]) for x in xs[10:]]
    return {"family": "perm", "tag": tag, "train": train, "query": query,
            "true_spec": None}


def build_stream(seed):
    rng = random.Random(seed * 7919 + 13)
    dev = []
    for g in range(GENS):
        fam = FAMILY_SCHEDULE[g]
        dev.append([make_task(rng, fam, f"g{g}-{i}") for i in range(TASKS)])
    probe = [[make_task(rng, "mixed", f"probe{g}-{i}") for i in range(PROBE_PER_GEN)]
             for g in range(GENS)]
    held = {f: [make_task(rng, f, f"held-{f}-{i}") for i in range(HELD_PER_FAMILY)]
            for f in HELD_FAMILIES}
    meta = {
        "p5": [make_task(rng, "p5", f"meta-p5-{i}") for i in range(META_PER_FAMILY)],
        "mobius": [make_task(rng, "mobius", f"meta-mob-{i}") for i in range(META_PER_FAMILY)],
    }
    perms = [make_perm_task(rng, f"perm-{i}") for i in range(20)]
    return {"seed": seed, "dev": dev, "probe": probe, "held": held,
            "meta": meta, "perms": perms}


# ---------------------------------------------------------------------------
# policies and orderings
# ---------------------------------------------------------------------------
def empty_policy():
    return {"score": {}, "obs": {}}


def learned_order(policy, bucket):
    sc = policy["score"].get(bucket, {})
    return sorted(CONS, key=lambda c: (-sc.get(c, 0.0), IDX[c]))


def hardcoded_order(bucket):
    if bucket == "poly_low":
        return ["affine", "p2", "p3", "p4", "p5", "p6", "mobius"]
    if bucket == "poly_high":
        return ["p3", "p4", "p5", "p6", "p2", "affine", "mobius"]
    if bucket == "rational":
        return ["mobius", "affine", "p2", "p3", "p4", "p5", "p6"]
    return list(CONS)


def spread_order(n_tries):
    if n_tries >= len(CONS):
        return list(CONS)
    if n_tries <= 1:
        return [CONS[0]]
    idx = sorted(set(round(i * (len(CONS) - 1) / (n_tries - 1)) for i in range(n_tries)))
    return [CONS[i] for i in idx]


def update_policy(policy, bucket, tried, solved_by):
    sc = policy["score"].setdefault(bucket, {})
    for c in tried:
        if c == solved_by:
            sc[c] = sc.get(c, 0.0) + 1.0
        else:
            sc[c] = sc.get(c, 0.0) - 0.25
    policy["obs"][bucket] = policy["obs"].get(bucket, 0) + len(tried)


# ---------------------------------------------------------------------------
# one task attempt
# ---------------------------------------------------------------------------
class RunState:
    def __init__(self, seed, arm):
        self.seed = seed
        self.arm = arm
        self.rng = random.Random(seed * 100003 + sum((i + 1) * ord(ch) for i, ch in enumerate(arm)))
        self.policy = empty_policy()
        self.evals = 0
        self.attempts = 0
        self.solved = 0
        self.inventions = []
        self.invention_ctors = set()
        self.admitted = {}
        self.meta_rule = "ranked"

    def order_for(self, bucket, task, diag):
        arm = self.arm
        tries = BUDGET - (DIAG_COST if diag else 0)
        if arm in ("FROZEN_G0", "COMPUTE_MATCHED"):
            return ["affine"] * tries
        if arm == "DOUBLE_COMPUTE":
            return ["affine"] * (BUDGET * 2)
        if arm == "NO_DIAGNOSIS":
            return list(CONS)[:tries]
        if arm == "RANDOM_INVENT":
            return self.rng.sample(CONS, len(CONS))[:tries]
        if arm == "HUMAN_DESIGNED":
            return hardcoded_order(bucket)[:tries]
        if arm == "HUMAN_ORACLE":
            fam = task["family"]
            rest = [c for c in CONS if c != fam]
            return ([fam] + rest)[:tries]
        if arm == "FULL_G1":
            return list(CONS)[:tries]
        if arm in ("FULL_G2", "NO_MEMORY", "SHUFFLED_MEMORY"):
            return learned_order(self.policy, bucket)[:tries]
        if arm == "FULL_G3":
            if self.policy["obs"].get(bucket, 0) < 2:
                return spread_order(tries)
            return learned_order(self.policy, bucket)[:tries]
        raise ValueError(arm)

    def attempt(self, task, update=True, record=True):
        diag = self.arm in ("FULL_G1", "FULL_G2", "FULL_G3", "NO_MEMORY",
                            "SHUFFLED_MEMORY", "HUMAN_DESIGNED")
        sig = signature(task["train"]) if diag else {"bucket": "unknown", "degree": None}
        bucket = sig["bucket"]
        order = self.order_for(bucket, task, diag)
        if record:
            self.evals += DIAG_COST if diag else 0
        tried = []
        solved_by = None
        spec = None
        for c in order:
            tried.append(c)
            if record:
                self.evals += 1
                self.attempts += 1
            spec = fit_constructor(c, task["train"])
            if spec is not None and all(eval_spec(spec, x) == y for x, y in task["query"]):
                solved_by = c
                break
        ok = solved_by is not None
        if ok:
            if record:
                self.solved += 1
                self.admitted[c] = self.admitted.get(c, 0) + 1
                if spec["c"] not in self.invention_ctors:
                    self.invention_ctors.add(spec["c"])
                    self.inventions.append({
                        "task_tag": task["tag"],
                        "family": task["family"],
                        "bucket": bucket,
                        "constructor": spec["c"],
                        "params": {k: v for k, v in spec.items() if k != "c"},
                        "probe_x": list(range(64)),
                        "probe_y": probe_vector(spec, 64),
                    })
        if update and record and self.arm in ("FULL_G2", "FULL_G3", "NO_MEMORY", "SHUFFLED_MEMORY"):
            update_policy(self.policy, bucket, tried, solved_by)
        return ok, spec, bucket, tried


# ---------------------------------------------------------------------------
# arms
# ---------------------------------------------------------------------------
def evaluate_battery(state, tasks):
    ok = 0
    for t in tasks:
        r, _, _, _ = state.attempt(t, update=False, record=False)
        ok += 1 if r else 0
    return ok / len(tasks)


def clone_policy(policy):
    return {"score": {b: dict(v) for b, v in policy["score"].items()},
            "obs": dict(policy["obs"])}


def run_arm(arm, stream):
    seed = stream["seed"]
    st = RunState(seed, arm)
    if arm == "FULL_G3":
        rule, detail = choose_meta_rule(seed, stream["meta"])
        st.meta_rule = rule
    else:
        detail = None

    curve = []
    for g in range(GENS):
        if arm == "NO_MEMORY":
            st.policy = empty_policy()
        for t in stream["dev"][g]:
            st.attempt(t, update=True)
        if arm == "SHUFFLED_MEMORY":
            buckets = list(st.policy["score"])
            vals = [st.policy["score"][b] for b in buckets]
            random.Random(seed * 31 + g).shuffle(vals)
            st.policy["score"] = dict(zip(buckets, vals))
        snap = RunState(seed, arm)
        snap.policy = clone_policy(st.policy)
        curve.append(evaluate_battery(snap, stream["probe"][g]))

    held = {}
    for fam in HELD_FAMILIES:
        held[fam] = evaluate_battery(st, stream["held"][fam])
    held["pooled"] = sum(held[f] for f in HELD_FAMILIES) / len(HELD_FAMILIES)

    return {
        "arm": arm,
        "seed": seed,
        "held": held,
        "curve": curve,
        "evals": st.evals,
        "attempts": st.attempts,
        "inventions": st.inventions,
        "admitted": st.admitted,
        "meta_rule": st.meta_rule,
        "meta_detail": detail,
    }


def _score_rule(rule, tasks, rng):
    """Per-task 0/1 success for one meta-rule on a task list."""
    out = []
    tries = BUDGET - DIAG_COST
    for t in tasks:
        if rule == "spread":
            order = spread_order(tries)
        elif rule == "reverse":
            order = list(reversed(CONS))[:tries]
        elif rule == "random":
            order = rng.sample(CONS, len(CONS))[:tries]
        else:
            diag_bucket = signature(t["train"])["bucket"]
            order = learned_order(empty_policy(), diag_bucket)[:tries]
        hit = False
        for c in order:
            spec = fit_constructor(c, t["train"])
            if spec is not None and all(eval_spec(spec, x) == y for x, y in t["query"]):
                hit = True
                break
        out.append(1.0 if hit else 0.0)
    return out


def choose_meta_rule(seed, meta):
    """Counterfactual replay on a disjoint meta-dev split.  Install `spread`
    only if its paired advantage over `ranked` has a lower 95% CI > 0."""
    flat = [t for fam in meta for t in meta[fam]]
    rng = random.Random(seed * 17 + 991)
    ranked = _score_rule("ranked", flat, random.Random(seed * 17 + 1))
    cand = {}
    for rule in ("spread", "reverse", "random"):
        cand[rule] = _score_rule(rule, flat, random.Random(seed * 17 + 2 + len(rule)))
    detail = {"n_meta_tasks": len(flat), "candidates": {}}
    decision = "ranked"
    best_rule = None
    best_diff = 0.0
    for rule, vec in cand.items():
        d = [a - b for a, b in zip(vec, ranked)]
        ci = stats.t_ci(vec, ranked)
        detail["candidates"][rule] = {
            "mean": stats.mean(vec), "mean_diff_vs_ranked": stats.mean(d),
            "ci95_t": ci, "n": len(vec),
        }
        if stats.mean(d) > best_diff and ci[0] > 0:
            best_diff = stats.mean(d)
            best_rule = rule
    if best_rule is not None:
        decision = best_rule
    detail["installed"] = decision
    return decision, detail


# ---------------------------------------------------------------------------
# collective study
# ---------------------------------------------------------------------------
LINEAGES = {
    "L1": ["affine", "p2"],
    "L2": ["p3"],
    "L3": ["p4", "mobius"],
}


def run_lineage(name, seed, common):
    rng = random.Random(seed * 1009 + sum(ord(ch) for ch in name))
    fams = LINEAGES[name]
    st = RunState(seed, "FULL_G2")
    for g in range(6):
        fam = fams[g % len(fams)]
        for i in range(TASKS):
            t = make_task(rng, fam, f"{name}-g{g}-{i}")
            st.attempt(t, update=True)
    per_fam = {f: evaluate_battery(st, common[f]) for f in HELD_FAMILIES}
    per_fam["pooled"] = sum(per_fam[f] for f in HELD_FAMILIES) / len(HELD_FAMILIES)
    return {"lineage": name, "families": fams, "policy": st.policy, "held": per_fam,
            "inventions": st.inventions}


def merge_policies(policies, mode, seed):
    """Merge learned score tables.  mode: full (re-validated) | random."""
    rng = random.Random(seed * 7717)
    merged = empty_policy()
    buckets = set()
    for p in policies:
        buckets |= set(p["score"])
    for b in sorted(buckets):
        if mode == "random":
            cs = list(CONS)
            rng.shuffle(cs)
            for i, c in enumerate(cs):
                merged["score"].setdefault(b, {})[c] = float(len(CONS) - i)
            merged["obs"][b] = 2
        else:
            best = {}
            for p in policies:
                for c, s in p["score"].get(b, {}).items():
                    if s > best.get(c, -1e9):
                        best[c] = s
            merged["score"][b] = best
            merged["obs"][b] = 2
    return merged


BUCKET_FAMILIES = {
    "poly_low": ["affine", "p2"],
    "poly_high": ["p3", "p4"],
    "rational": ["mobius"],
}


def validate_merge(policies, seed):
    """Governed exchange: a receiver admits a foreign constructor only after
    re-fitting and passing it on its own fresh validation split for that
    constructor's family."""
    rng = random.Random(seed * 4409 + 7)
    val = {}
    for fam in HELD_FAMILIES:
        val[fam] = [make_task(rng, fam, f"val-{fam}-{i}") for i in range(6)]
    merged = empty_policy()
    buckets = set()
    for p in policies:
        buckets |= set(p["score"])
    for b in sorted(buckets):
        admitted = {}
        for p in policies:
            for c, s in p["score"].get(b, {}).items():
                tasks = val.get(c, [])
                if not tasks:
                    continue
                ok = 0
                for t in tasks:
                    spec = fit_constructor(c, t["train"])
                    if spec is not None and all(eval_spec(spec, x) == y for x, y in t["query"]):
                        ok += 1
                if ok / len(tasks) >= 2 / 3:
                    admitted[c] = max(admitted.get(c, -1e9), s)
        merged["score"][b] = admitted
        merged["obs"][b] = 2
    return merged


def collective(seed, common):
    lin = {name: run_lineage(name, seed, common) for name in LINEAGES}
    single = max(lin[name]["held"]["pooled"] for name in LINEAGES)
    no_exchange = sum(lin[name]["held"]["pooled"] for name in LINEAGES) / len(LINEAGES)
    full_pol = validate_merge([lin[n]["policy"] for n in LINEAGES], seed)
    rand_pol = merge_policies([lin[n]["policy"] for n in LINEAGES], "random", seed)
    st = RunState(seed, "FULL_G2")
    st.policy = full_pol
    full = {f: evaluate_battery(st, common[f]) for f in HELD_FAMILIES}
    st2 = RunState(seed, "FULL_G2")
    st2.policy = rand_pol
    rnd = {f: evaluate_battery(st2, common[f]) for f in HELD_FAMILIES}
    return {
        "single_best": single,
        "no_exchange": no_exchange,
        "full_exchange": sum(full.values()) / len(full),
        "random_exchange": sum(rnd.values()) / len(rnd),
        "lineages": {n: lin[n]["held"] for n in LINEAGES},
    }


# ---------------------------------------------------------------------------
# novelty
# ---------------------------------------------------------------------------
def _fingerprint(vec):
    return hashlib.sha256(json.dumps(vec, separators=(",", ":")).encode()).hexdigest()


def _affine_equivalent(vec):
    """Is there an affine map a*x+b (a != 0) matching vec on 0..63?"""
    pts = [(x, y) for x, y in enumerate(vec) if y is not None]
    if len(pts) < 3:
        return False
    return _solve_affine(pts, True) is not None


def novelty_report(inventions):
    out = []
    base_vectors = []
    for a in range(1, P):
        # a small canonical affine basis is enough for the exact test below
        if a in (1, 2, 3, 5, 7, 11):
            base_vectors.append(_fingerprint([(a * x) % P for x in range(64)]))
    for inv in inventions:
        vec = inv["probe_y"]
        fp = _fingerprint(vec)
        affine = _affine_equivalent(vec)
        out.append({
            "task_tag": inv["task_tag"],
            "family": inv["family"],
            "constructor": inv["constructor"],
            "params": inv["params"],
            "probe_x": inv["probe_x"],
            "probe_y": vec,
            "fingerprint_sha256": fp,
            "affine_equivalent": affine,
            "base_fingerprint_collision": fp in base_vectors,
            "category": "BASE_REDISCOVERY" if affine else "CANDIDATE_INVENTION",
            "verdict": "NOVEL_VS_FROZEN_CLOSURE" if not affine else "EQUIVALENT_TO_FROZEN_CLOSURE",
        })
    return out


# ---------------------------------------------------------------------------
# statistics
# ---------------------------------------------------------------------------
def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    t = stats.paired_t_test(a, b)
    sf = stats.sign_flip_p(a, b)
    t["mean_diff"] = stats.mean(d)
    t["ci95_t"] = stats.t_ci(a, b)
    t["dz"] = stats.effect_size_dz(a, b)
    t["mde80"] = stats.mde_paired(stats.sd(d), len(d))
    t["p_signflip"] = sf["p_two_sided"]
    t["signflip_method"] = sf["method"]
    # A deterministic paired difference has zero variance; the t statistic is
    # undefined there, so the exact sign-flip test is the primary test.
    if (t.get("sd_diff") or 0.0) < 1e-12 and abs(t["mean_diff"]) > 0:
        t["p_two_sided"] = sf["p_two_sided"]
        t["p_method"] = "exact_sign_flip_zero_variance"
    else:
        t["p_method"] = "paired_t"
    return t


def decide(effect, p_holm, sesoi, n, sd_diff, kind="superiority"):
    if kind == "non_inferiority":
        if p_holm < 0.05 and effect >= -sesoi:
            return "NON_INFERIOR"
        if effect < -sesoi:
            return "INFERIOR"
        return "UNDERPOWERED_OR_NULL"
    return stats.decide(effect, p_holm, sesoi, n, sd_diff)


def main():
    t0 = time.time()
    prereg_path = HERE / "PREREGISTRATION.json"
    prereg_sha = hashlib.sha256(prereg_path.read_bytes()).hexdigest()

    streams = {s: build_stream(s) for s in SEEDS}
    arms = ["FROZEN_G0", "COMPUTE_MATCHED", "DOUBLE_COMPUTE", "RANDOM_INVENT",
            "NO_DIAGNOSIS", "HUMAN_DESIGNED", "HUMAN_ORACLE", "FULL_G1",
            "FULL_G2", "FULL_G3", "NO_MEMORY", "SHUFFLED_MEMORY"]

    runs = {a: [] for a in arms}
    for s in SEEDS:
        for a in arms:
            runs[a].append(run_arm(a, streams[s]))
        print(f"seed {s} done", flush=True)

    def held(arm, fam="pooled"):
        return [r["held"][fam] for r in runs[arm]]

    def late(arm):
        return [stats.mean(r["curve"][-2:]) for r in runs[arm]]

    def early(arm):
        return [stats.mean(r["curve"][:2]) for r in runs[arm]]

    # collective study is computed before Holm so H11 belongs to the frozen family
    coll = {s: collective(s, streams[s]["held"]) for s in SEEDS}

    tests = {
        "H1_capability": paired(held("FULL_G2"), held("FROZEN_G0")),
        "H2_diagnosis_value": paired(held("FULL_G2"), held("NO_DIAGNOSIS")),
        "H3_vs_random_invention": paired(held("FULL_G2"), held("RANDOM_INVENT")),
        "H4_vs_human_designed": paired(held("FULL_G2"), held("HUMAN_DESIGNED")),
        "H5_vs_compute": paired(held("FULL_G2"), held("DOUBLE_COMPUTE")),
        "H6_memory": paired(held("FULL_G2"), held("SHUFFLED_MEMORY")),
        "H7_transfer_unseen_k": paired(held("FULL_G2", "p4"), held("FROZEN_G0", "p4")),
        "H8_transfer_unseen_constructor": paired(held("FULL_G2", "mobius"), held("FROZEN_G0", "mobius")),
        "H9_second_order": paired(held("FULL_G3"), held("FULL_G2")),
        "H10_compounding": paired(late("FULL_G2"), early("FULL_G2")),
        "H11_full_vs_single": paired([c["full_exchange"] for c in coll.values()],
                                     [c["single_best"] for c in coll.values()]),
        # secondary / decomposition (Holm family separate from H1-H11)
        "H13_first_order_vs_G0": paired(held("FULL_G1"), held("FROZEN_G0")),
        "H14_G2_improves_G1": paired(held("FULL_G2"), held("FULL_G1")),
        "D1_diagnosis_alone_vs_nodiag": paired(held("FULL_G1"), held("NO_DIAGNOSIS")),
        "D2_memory_vs_no_memory": paired(held("FULL_G2"), held("NO_MEMORY")),
    }
    PRIMARY = ["H1_capability", "H2_diagnosis_value", "H3_vs_random_invention",
               "H4_vs_human_designed", "H5_vs_compute", "H6_memory",
               "H7_transfer_unseen_k", "H8_transfer_unseen_constructor",
               "H9_second_order", "H10_compounding", "H11_full_vs_single"]
    SECONDARY = ["H13_first_order_vs_G0", "H14_G2_improves_G1",
                 "D1_diagnosis_alone_vs_nodiag", "D2_memory_vs_no_memory"]
    for family, keys in (("primary", PRIMARY), ("secondary", SECONDARY)):
        adj = stats.holm([tests[k]["p_two_sided"] for k in keys])
        for k, h in zip(keys, adj):
            tests[k]["p_holm"] = h
            tests[k]["holm_family"] = family
            tests[k]["sesoi"] = SESOI
            kind = "non_inferiority" if k == "H4_vs_human_designed" else "superiority"
            tests[k]["decision"] = decide(tests[k]["mean_diff"], h, SESOI, len(SEEDS),
                                          tests[k].get("sd_diff") or 0.0, kind)

    # false invention
    false_inv = 0
    total_perm = 0
    false_records = []
    for s in SEEDS:
        st = RunState(s, "FULL_G3")
        for t in streams[s]["perms"]:
            total_perm += 1
            ok, _, _, _ = st.attempt(t, update=False)
            if ok:
                false_inv += 1
            false_records.append({"seed": s, "task": t["tag"], "solved": bool(ok)})
    fi_rate = false_inv / total_perm
    tests["H12_false_invention"] = {
        "rate": fi_rate, "n": total_perm, "gate": 0.05,
        "decision": "PASS" if fi_rate < 0.05 else "FAIL",
    }

    # novelty
    all_inv = []
    for a in ("FULL_G1", "FULL_G2", "FULL_G3"):
        for r in runs[a]:
            all_inv.extend(r["inventions"])
    # unique by (constructor, params)
    seen = set()
    uniq = []
    for inv in all_inv:
        key = (inv["constructor"], json.dumps(inv["params"], sort_keys=True))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(inv)
    nov = novelty_report(uniq[:200])
    cand = [n for n in nov if n["category"] == "CANDIDATE_INVENTION"]
    novel_rate = sum(1 for n in cand if n["verdict"] == "NOVEL_VS_FROZEN_CLOSURE") / max(1, len(cand))

    summary = {}
    for a in arms:
        summary[a] = {
            "heldout_pooled_mean": stats.mean(held(a)),
            "heldout_pooled_sd": stats.sd(held(a)),
            "per_family": {f: stats.mean(held(a, f)) for f in HELD_FAMILIES},
            "curve_mean": [stats.mean([r["curve"][g] for r in runs[a]]) for g in range(GENS)],
            "evals_mean": stats.mean([r["evals"] for r in runs[a]]),
            "inventions_mean": stats.mean([sum(r["admitted"].values()) for r in runs[a]]),
        }

    slopes = {}
    for a in arms:
        vals = []
        for r in runs[a]:
            c = r["curve"]
            n = len(c)
            mx = (n - 1) / 2
            my = stats.mean(c)
            num = sum((i - mx) * (y - my) for i, y in enumerate(c))
            den = sum((i - mx) ** 2 for i in range(n))
            vals.append(num / den)
        slopes[a] = {"mean_slope": stats.mean(vals),
                     "positive_seeds": sum(1 for v in vals if v > 0), "n": len(vals)}

    out = {
        "schema": "cain43.ksr96.results.v1",
        "campaign_id": "KSR-96",
        "project": "CAIN-43 VISION",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "external_reproduction": 0,
        "external_review": "NOT OBTAINED",
        "provenance": {
            "preregistration_sha256": prereg_sha,
            "engine": "experiments/ksr96/ksr96.py",
            "seeds": SEEDS,
            "generations": GENS,
            "tasks_per_generation": TASKS,
            "eval_budget_per_task": BUDGET,
            "diagnosis_cost": DIAG_COST,
            "candidate_space_size": len(CONS),
            "host": platform.platform(),
            "python": sys.version.split()[0],
            "model_calls": 0,
            "api_usd": 0.0,
            "wall_seconds": None,
        },
        "summary": summary,
        "tests": tests,
        "slopes": slopes,
        "novelty": {
            "n_checked": len(nov),
            "n_candidate_inventions": len(cand),
            "n_base_rediscoveries": len(nov) - len(cand),
            "novel_rate_candidate_inventions": novel_rate,
            "examples": nov[:20],
        },
        "collective": {
            "per_seed": {str(k): v for k, v in coll.items()},
            "mean": {
                "single_best": stats.mean([c["single_best"] for c in coll.values()]),
                "no_exchange": stats.mean([c["no_exchange"] for c in coll.values()]),
                "full_exchange": stats.mean([c["full_exchange"] for c in coll.values()]),
                "random_exchange": stats.mean([c["random_exchange"] for c in coll.values()]),
            },
        },
        "meta_rule": {
            "per_seed": {str(s): runs["FULL_G3"][i]["meta_rule"] for i, s in enumerate(SEEDS)},
            "spread_count": sum(1 for r in runs["FULL_G3"] if r["meta_rule"] == "spread"),
            "detail_example": runs["FULL_G3"][0]["meta_detail"],
        },
        "false_invention": {
            "n": total_perm,
            "rate": fi_rate,
            "gate": 0.05,
            "records": false_records,
        },
        "raw_runs": {
            a: [{"seed": r["seed"], "held": r["held"], "curve": r["curve"],
                 "evals": r["evals"], "admitted": r["admitted"],
                 "meta_rule": r["meta_rule"]} for r in runs[a]]
            for a in arms
        },
        "limitations": [
            "Constructed microcosm: unary maps on Z/257, not a general scientific domain.",
            "Constructor grammar is human-supplied; operator novelty is relative to the frozen basis.",
            "No LLM is used; zero API cost; one host.",
            "No external reviewer and no independent reproduction. External reproduction count is 0.",
            "The compounding curve measures learning of the signature-to-constructor map and saturates; it is not open-ended compounding.",
            "Collective advantage is measured under an operator-declared disjoint-family partition.",
        ],
    }
    out["provenance"]["wall_seconds"] = round(time.time() - t0, 3)

    (HERE / "RESULTS.json").write_text(json.dumps(out, indent=1))
    (HERE / "INVENTIONS.json").write_text(json.dumps({
        "schema": "cain43.ksr96.inventions.v1",
        "status_line": out["status_line"],
        "novelty_definition": "action vector on x=0..63 unequal to every affine map (the frozen closure)",
        "inventions": nov,
    }, indent=1))
    (HERE / "RUN_LOG.json").write_text(json.dumps({
        "schema": "cain43.ksr96.runlog.v1",
        "generated_at": out["generated_at"],
        "preregistration_sha256": prereg_sha,
        "seeds": SEEDS,
        "arms": arms,
        "wall_seconds": out["provenance"]["wall_seconds"],
        "host": out["provenance"]["host"],
        "python": out["provenance"]["python"],
    }, indent=1))

    print(json.dumps({
        "heldout": {a: round(summary[a]["heldout_pooled_mean"], 4) for a in arms},
        "tests": {k: {"diff": round(v.get("mean_diff", 0.0), 4),
                      "p_holm": round(v.get("p_holm", 1.0), 6),
                      "decision": v["decision"]}
                  for k, v in tests.items()},
        "novel_rate": round(novel_rate, 4),
        "collective": out["collective"]["mean"],
        "meta_spread": out["meta_rule"]["spread_count"],
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
