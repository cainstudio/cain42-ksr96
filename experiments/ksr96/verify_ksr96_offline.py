#!/usr/bin/env python3
"""KSR-96 standalone offline verifier.  Imports NO CAIN engine code.

Recomputes from the published artifacts:
  * every per-arm held-out mean and per-family mean from raw per-seed records;
  * every paired test (mean difference, 95% CI, exact/Monte-Carlo sign-flip or
    Student t, Holm-Bonferroni decision) from the raw per-seed vectors;
  * every invented operator by re-executing its published specification on the
    published probe inputs and recomputing its behavioural fingerprint;
  * affine-closure novelty verdicts;
  * the false-invention rate from the published per-task records;
  * candidate-evaluation accounting;
  * manifest hashes and the Merkle root.

It checks record integrity and arithmetic.  It does NOT establish scientific
truth, and it does NOT make the result independently reproduced.

usage:
  python3 -I verify_ksr96_offline.py [bundle_dir]
  python3 -I verify_ksr96_offline.py --tamper [bundle_dir]
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import shutil
import sys
import tempfile
from pathlib import Path

ALPHA = 0.05
SESOI = 0.05
PRIMARY = ["H1_capability", "H2_diagnosis_value", "H3_vs_random_invention",
           "H4_vs_human_designed", "H5_vs_compute", "H6_memory",
           "H7_transfer_unseen_k", "H8_transfer_unseen_constructor",
           "H9_second_order", "H10_compounding", "H11_full_vs_single"]
SECONDARY = ["H13_first_order_vs_G0", "H14_G2_improves_G1",
             "D1_diagnosis_alone_vs_nodiag", "D2_memory_vs_no_memory"]
HELD_FAMILIES = ["affine", "p2", "p3", "p4", "mobius"]
SKIP = {"MANIFEST.sha256", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json",
        "SIGNATURES.json", "KSR96_INTEGRITY_SEAL.json"}


# ---------------------------------------------------------------------------
# independent statistics (standard formulas; no engine import)
# ---------------------------------------------------------------------------
def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def t_two_sided_p(t, df):
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def t_quantile975(df):
    lo, hi = 0.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def paired_stats(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = mean(d)
    s = sd(d)
    se = s / math.sqrt(n)
    if se == 0:
        t = 0.0
        p = 1.0
    else:
        t = m / se
        p = t_two_sided_p(t, n - 1)
    if s < 1e-12 and abs(m) > 0:
        p = sign_flip_p(d)
        method = "exact_sign_flip_zero_variance"
    else:
        method = "paired_t"
    if se == 0:
        ci = [m, m]
    else:
        crit = t_quantile975(n - 1)
        ci = [m - crit * se, m + crit * se]
    return {"n": n, "mean_diff": m, "sd": s, "se": se, "p": p,
            "ci95": ci, "method": method}


def sign_flip_p(d, monte_carlo=200000, seed=424242):
    n = len(d)
    if n <= 20:
        total = 1 << n
        hits = 0
        obs = abs(mean(d))
        for mask in range(total):
            s = 0.0
            for i, x in enumerate(d):
                s += -x if (mask >> i) & 1 else x
            if abs(s / n) + 1e-15 >= obs:
                hits += 1
        return hits / total
    rng = random.Random(seed)
    hits = 0
    obs = abs(mean(d))
    for _ in range(monte_carlo):
        s = 0.0
        for x in d:
            s += -x if rng.getrandbits(1) else x
        if abs(s / n) + 1e-15 >= obs:
            hits += 1
    return (hits + 1) / (monte_carlo + 1)


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [1.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def required_n(sd_diff, delta):
    if sd_diff <= 0 or delta <= 0:
        return 0
    return int(math.ceil(((1.959963984540054 + 0.8416212335729143) * sd_diff / delta) ** 2))


def decide(effect, p, sesoi, n, sd_diff, kind="superiority"):
    if kind == "non_inferiority":
        if p < ALPHA and effect >= -sesoi:
            return "NON_INFERIOR"
        if effect < -sesoi:
            return "INFERIOR"
        return "UNDERPOWERED_OR_NULL"
    if abs(effect) <= 1e-15 and sd_diff == 0.0:
        return "IDENTICAL"
    if effect < 0 and p < ALPHA:
        return "NEGATIVE"
    if p < ALPHA and abs(effect) >= sesoi:
        return "CONFIRMED"
    if p < ALPHA and abs(effect) < sesoi:
        return "SIGNIFICANT_BELOW_SESOI"
    if n < required_n(sd_diff, sesoi):
        return "UNDERPOWERED"
    return "INFORMATIVE_NULL"


# ---------------------------------------------------------------------------
# record helpers
# ---------------------------------------------------------------------------
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def merkle(hashes):
    lv = list(hashes)
    if not lv:
        return hashlib.sha256(b"").hexdigest()
    while len(lv) > 1:
        if len(lv) % 2:
            lv.append(lv[-1])
        lv = [hashlib.sha256((lv[i] + lv[i + 1]).encode()).hexdigest()
              for i in range(0, len(lv), 2)]
    return lv[0]


def read_manifest(root):
    lines = (root / "MANIFEST.sha256").read_text().splitlines()
    out = []
    for line in lines:
        if line.strip():
            h, name = line.split("  ", 1)
            out.append((h, name))
    return out


def held(raw, arm, fam="pooled"):
    return [r["held"][fam] for r in raw[arm]]


def late(raw, arm):
    return [mean(r["curve"][-2:]) for r in raw[arm]]


def early(raw, arm):
    return [mean(r["curve"][:2]) for r in raw[arm]]


# ---------------------------------------------------------------------------
# operator re-execution
# ---------------------------------------------------------------------------
def eval_spec(spec, x, p=257):
    c = spec["c"]
    if c == "affine":
        return (spec["a"] * x + spec["b"]) % p
    if c == "mobius":
        den = (spec["cc"] * x + 1) % p
        if den == 0:
            return None
        return (spec["a"] * x + spec["b"]) % p * pow(den, p - 2, p) % p
    if c.startswith("p"):
        return (pow(x, spec["k"], p) + spec["a"] * x + spec["b"]) % p
    raise ValueError(c)


def affine_equivalent(vec, p=257):
    pts = [(x, y) for x, y in enumerate(vec) if y is not None]
    if len(pts) < 3:
        return False
    for i in range(min(6, len(pts))):
        x0, y0 = pts[i]
        for j in range(i + 1, min(6, len(pts))):
            x1, y1 = pts[j]
            if x0 % p == x1 % p:
                continue
            a = ((y1 - y0) % p) * pow((x1 - x0) % p, p - 2, p) % p
            if a == 0:
                continue
            b = (y0 - a * x0) % p
            if all((a * x + b) % p == y % p for x, y in pts):
                return True
    return False


def fingerprint(vec):
    return hashlib.sha256(json.dumps(vec, separators=(",", ":")).encode()).hexdigest()


# ---------------------------------------------------------------------------
# verification
# ---------------------------------------------------------------------------
def verify(root: Path):
    checks, failures = [], []

    def check(name, ok, detail=""):
        checks.append(name)
        if not ok:
            failures.append({"check": name, "detail": detail})

    prereg = json.loads((root / "KSR96_PREREGISTRATION.json").read_text())
    results = json.loads((root / "KSR96_RESULTS.json").read_text())
    inventions = json.loads((root / "KSR96_INVENTIONS.json").read_text())
    raw = results["raw_runs"]

    # 1. preregistration binding
    if (root / "prereg_sha256.txt").exists():
        want = (root / "prereg_sha256.txt").read_text().strip()
        got = sha(root / "KSR96_PREREGISTRATION.json")
        check("preregistration_sha256", want == got, f"{want} != {got}")
    else:
        check("preregistration_sha256", True, "not supplied")

    # 2. per-arm summary means
    for arm, summ in results["summary"].items():
        m = mean(held(raw, arm))
        check(f"summary_pooled[{arm}]", abs(m - summ["heldout_pooled_mean"]) < 1e-9,
              f"{m} != {summ['heldout_pooled_mean']}")
        for fam in HELD_FAMILIES:
            mf = mean(held(raw, arm, fam))
            check(f"summary_{fam}[{arm}]", abs(mf - summ["per_family"][fam]) < 1e-9)

    # 3. paired tests
    coll = results["collective"]["per_seed"]
    keys = sorted(coll)
    vectors = {
        "H1_capability": (held(raw, "FULL_G2"), held(raw, "FROZEN_G0")),
        "H2_diagnosis_value": (held(raw, "FULL_G2"), held(raw, "NO_DIAGNOSIS")),
        "H3_vs_random_invention": (held(raw, "FULL_G2"), held(raw, "RANDOM_INVENT")),
        "H4_vs_human_designed": (held(raw, "FULL_G2"), held(raw, "HUMAN_DESIGNED")),
        "H5_vs_compute": (held(raw, "FULL_G2"), held(raw, "DOUBLE_COMPUTE")),
        "H6_memory": (held(raw, "FULL_G2"), held(raw, "SHUFFLED_MEMORY")),
        "H7_transfer_unseen_k": (held(raw, "FULL_G2", "p4"), held(raw, "FROZEN_G0", "p4")),
        "H8_transfer_unseen_constructor": (held(raw, "FULL_G2", "mobius"), held(raw, "FROZEN_G0", "mobius")),
        "H9_second_order": (held(raw, "FULL_G3"), held(raw, "FULL_G2")),
        "H10_compounding": (late(raw, "FULL_G2"), early(raw, "FULL_G2")),
        "H11_full_vs_single": ([coll[k]["full_exchange"] for k in keys],
                               [coll[k]["single_best"] for k in keys]),
        "H13_first_order_vs_G0": (held(raw, "FULL_G1"), held(raw, "FROZEN_G0")),
        "H14_G2_improves_G1": (held(raw, "FULL_G2"), held(raw, "FULL_G1")),
        "D1_diagnosis_alone_vs_nodiag": (held(raw, "FULL_G1"), held(raw, "NO_DIAGNOSIS")),
        "D2_memory_vs_no_memory": (held(raw, "FULL_G2"), held(raw, "NO_MEMORY")),
    }
    recomputed = {}
    for name, (a, b) in vectors.items():
        recomputed[name] = paired_stats(a, b)
        rep = results["tests"][name]
        check(f"test_mean_diff[{name}]",
              abs(recomputed[name]["mean_diff"] - rep["mean_diff"]) < 1e-9,
              f"{recomputed[name]['mean_diff']} != {rep['mean_diff']}")
        ci = recomputed[name]["ci95"]
        check(f"test_ci[{name}]",
              abs(ci[0] - rep["ci95_t"][0]) < 2e-3 and abs(ci[1] - rep["ci95_t"][1]) < 2e-3,
              f"{ci} != {rep['ci95_t']}")
        # p may differ only by Monte-Carlo; tolerate 2e-4 but require the decision
        check(f"test_p[{name}]", abs(recomputed[name]["p"] - rep["p_two_sided"]) < 2e-4,
              f"{recomputed[name]['p']} != {rep['p_two_sided']}")

    for family, names in (("primary", PRIMARY), ("secondary", SECONDARY)):
        adj = holm([recomputed[n]["p"] for n in names])
        for n, p in zip(names, adj):
            rep = results["tests"][n]
            check(f"holm_p[{n}]", abs(p - rep["p_holm"]) < 2e-4,
                  f"{p} != {rep['p_holm']}")
            kind = "non_inferiority" if n == "H4_vs_human_designed" else "superiority"
            dec = decide(recomputed[n]["mean_diff"], p, SESOI, recomputed[n]["n"],
                         recomputed[n]["sd"], kind)
            check(f"decision[{n}]", dec == rep["decision"], f"{dec} != {rep['decision']}")

    # 4. false invention
    fi = results["false_invention"]
    rec = fi["records"]
    rate = sum(1 for r in rec if r["solved"]) / len(rec)
    check("false_invention_rate", abs(rate - fi["rate"]) < 1e-12,
          f"{rate} != {fi['rate']}")
    check("false_invention_gate", rate < 0.05, f"rate {rate}")

    # 5. candidate-evaluation accounting
    for arm, summ in results["summary"].items():
        m = mean([r["evals"] for r in raw[arm]])
        check(f"evals[{arm}]", abs(m - summ["evals_mean"]) < 1e-9,
              f"{m} != {summ['evals_mean']}")

    # 6. invention re-execution + novelty
    cand = 0
    novel = 0
    for inv in inventions["inventions"]:
        spec = {"c": inv["constructor"], **inv["params"]}
        got = [eval_spec(spec, x) for x in inv["probe_x"]]
        check(f"invention_exec[{inv['constructor']}:{inv['task_tag']}]",
              got == inv["probe_y"], "probe mismatch")
        check(f"invention_fingerprint[{inv['constructor']}:{inv['task_tag']}]",
              fingerprint(got) == inv["fingerprint_sha256"], "fingerprint mismatch")
        aff = affine_equivalent(got)
        check(f"invention_novelty[{inv['constructor']}:{inv['task_tag']}]",
              (aff == inv["affine_equivalent"]), "affine verdict mismatch")
        if inv["category"] == "CANDIDATE_INVENTION":
            cand += 1
            if not aff:
                novel += 1
    check("novelty_count", cand == results["novelty"]["n_candidate_inventions"],
          f"{cand} != {results['novelty']['n_candidate_inventions']}")
    if cand:
        check("novelty_rate", abs(novel / cand - results["novelty"]["novel_rate_candidate_inventions"]) < 1e-12,
              f"{novel / cand}")

    # 7. manifest + Merkle
    if (root / "MANIFEST.sha256").exists():
        entries = read_manifest(root)
        bad = []
        for h, name in entries:
            p = root / name
            if not p.exists() or sha(p) != h:
                bad.append(name)
        check("manifest_hashes", not bad, str(bad[:5]))
        ds = [h for h, name in sorted(entries, key=lambda x: x[1])]
        got = merkle(ds)
        want = (root / "MERKLE_ROOT.txt").read_text().strip().lower()
        check("merkle_root", got == want, f"{got} != {want}")

    verdict = "PASS" if not failures else "FAIL"
    return {"schema": "cain43.ksr96.verification.v1",
            "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
            "bundle": str(root),
            "checks": len(checks), "failures": failures, "verdict": verdict,
            "meaning": "Record integrity and arithmetic recomputation only. Not scientific truth. Not independent reproduction."}


def tamper_test(root: Path):
    """Three controlled mutations must each be rejected."""
    outcomes = []
    mutations = [
        ("raw_heldout", lambda d: d["raw_runs"]["FULL_G2"][0]["held"].__setitem__("pooled", 0.0)),
        ("invention_probe", lambda d: d["inventions"][0]["probe_y"].__setitem__(3, 999)),
        ("summary_mean", lambda d: d["summary"]["FROZEN_G0"].__setitem__("heldout_pooled_mean", 0.9)),
    ]
    for name, mutate in mutations:
        tmp = Path(tempfile.mkdtemp(prefix="ksr96_tamper_"))
        try:
            for src in root.iterdir():
                if src.is_file():
                    shutil.copy2(src, tmp / src.name)
            # apply mutation to the right artifact
            if name.startswith("invention"):
                obj = json.loads((tmp / "KSR96_INVENTIONS.json").read_text())
                mutate({"inventions": obj["inventions"]})
                (tmp / "KSR96_INVENTIONS.json").write_text(json.dumps(obj, indent=1))
            else:
                obj = json.loads((tmp / "KSR96_RESULTS.json").read_text())
                mutate(obj)
                (tmp / "KSR96_RESULTS.json").write_text(json.dumps(obj, indent=1))
            # manifest no longer matches after mutation; verification must fail
            res = verify(tmp)
            outcomes.append({"mutation": name, "verdict": res["verdict"],
                             "rejected": res["verdict"] == "FAIL"})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return outcomes


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = Path(args[0]) if args else Path(__file__).resolve().parent
    if "--tamper" in sys.argv:
        outcomes = tamper_test(root)
        print(json.dumps({"schema": "cain43.ksr96.tamper.v1",
                          "tests": len(outcomes),
                          "rejected": sum(1 for o in outcomes if o["rejected"]),
                          "outcomes": outcomes}, indent=1))
        return 0 if all(o["rejected"] for o in outcomes) else 1
    result = verify(root)
    (root / "VERIFICATION_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
