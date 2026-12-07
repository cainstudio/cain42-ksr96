# KSR-96 — GAP-OP: diagnosis-conditioned primitive synthesis, governed inheritance, and a preregistered test of second-order compounding

**CAIN-43 VISION · FIRME AI CORPORATION · 2026-12-07**

> **Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
> **External review:** NOT OBTAINED · **Independent reproductions:** 0
> **Preregistration SHA-256:** `44afff7ef7e62461bdb4bfd44ca2346f895ab6462a8ff0786dc910435af2d43a`
> **Seal:** no OMEGA scientific seal is claimed. This bundle carries a local
> integrity signature only (see §12). Absence of an OMEGA seal is reported, not hidden.

---

## 1. Why this campaign is KSR-96, not KSR-93

The provisional campaign number in the mission was KSR-93. Live reconnaissance
found that position already occupied:

| Position | Claim | Evidence |
|---|---|---|
| KSR-92 | latest **sealed scientific experiment** | `OMEGA-000002065`, `CAIN42_PUBLICATION_STATE.json` |
| KSR-93 | **infrastructure / third-party-audit** mission; explicitly no new scientific claim | `CAIN42_PUBLICATION_STATE.json.infrastructure_mission`, `KSR93_ACCEPTANCE_MATRIX.md` |
| KSR-94 | **KSR-22B** frozen second-order design | `artifacts/ksr94/KSR94_PREREGISTRATION.json`, `experiments/ksr22b/` |
| KSR-95 | **live concurrent session** (files created 2026-12-07T23:12Z) | `cain/ksr95/{foundry,memory,tasks}.py` |
| **KSR-96** | **this campaign** — next free position | this bundle |

Using KSR-93 would have overwritten an audit mission; using KSR-94 or KSR-95
would have collided with another session. KSR-96 is the next canonically free
scientific campaign. No file under `cain/ksr95/` or `experiments/ksr22b/` was
modified.

### What was inspected before designing anything

- Live public surfaces: `cainstudio.online`, `mcpgate.online`, `clawx.click`.
- GitHub organisation inventory (`gh repo list cainstudio`, 100+ evidence repos).
- `CAIN42_PUBLICATION_STATE.json`, `clawx-site/ksr-evidence-feed.json`,
  `scripts/cain42_site/current_front.json`.
- KSR-81R…KSR-92 records, KSR-92 final report and Phase-0 re-runs.
- `papers/CAIN42_BOUNDED_RSI_2026-12-07.md`, KSR-22 / KSR-22R independent
  experiments, KSR-83 certified-invention record, LEV-1/2 and ROR-1/2/3.
- `KSR93_ACCEPTANCE_MATRIX.md` and the KSR-93 audit artifacts.

The existing record is unusually honest: second-order improvement is not
established (KSR-92 H8 p = 0.071; KSR-22 H2 −0.0117), compounding is not
established (KSR-83 late−early −0.225; KSR-22 −0.1361), and candidate-level
validation does not predict future gain once difficulty is controlled
(KSR-22R partial r = −0.0686). KSR-96 was designed against those failures, not
around them.

---

## 2. What was actually run

A constructed microcosm: unary maps on **Z/257**.

| Parameter | Value |
|---|---|
| Train / query pairs per task | 10 / 5 |
| Seeds | 24 (`9601…9624`) |
| Generations | 8 |
| Tasks per generation | 12 |
| Candidate evaluations per task | 3 (diagnosis arms spend 1 on the signature, leaving 2 constructor attempts) |
| Arms | 12 |
| Model calls / API spend | **0 / $0** |
| Host | one CPU host, Python 3, 27 s wall time |
| Held-out battery | 10 fresh tasks × 5 families (`affine, p2, p3, p4, mobius`) |
| Random-permutation control | 20 per seed × 24 = 480 tasks |

The frozen base can express only affine maps. Development generations rotate
through affine, quadratic (`p2`) and cubic (`p3`). The final battery contains
two **never-used-in-development** families: `p4` (an unseen parameter of a seen
constructor) and `mobius` (an unseen constructor family).

The data budget and every candidate evaluation are charged equally. Diagnosis
is not free: it costs one of the three evaluations. This matters — see §5.

---

## 3. The mechanism: GAP-OP

GAP-OP is not a renamed affine operator. It is a four-stage loop:

1. **Residual signature.** From the training pairs alone, compute
   (a) the lowest polynomial degree `k` for which `a·x^k + b·x + c` fits exactly,
   (b) whether the data are consistent with a Möbius map
   `(a·x+b)/(c·x+1)`, and (c) a bucket (`poly_low`, `poly_high`, `rational`,
   `unknown`). The operator never supplies the answer; it supplies tasks.
2. **Operator synthesis.** Fit the selected constructor exactly over Z/257 by
   modular linear algebra (2 points for affine/power, 3 for Möbius).
3. **Admission gate.** A constructor is admitted only if it explains the query
   points and, across the generation, at least two independent tasks; a
   behavioural-novelty check compares its 64-point action vector with the frozen
   affine closure.
4. **Governed inheritance and meta-update.** Discovered constructors are written
   to a provenance-bound memory. A second lineage must re-fit and pass the
   constructor on its own fresh split before admission. The selector's update
   rule is itself chosen by paired counterfactual replay on a disjoint
   meta-development split.

### The four recursion levels actually tested

| Level | Arm | What changes |
|---|---|---|
| **G0** | `FROZEN_G0` | frozen affine process |
| **G1** | `FULL_G1` | operators are synthesised and admitted; selector is frozen uniform |
| **G2** | `FULL_G2` | the selector learns a signature→constructor map from failure memory |
| **G3** | `FULL_G3` | the selector's **update rule** is improved: an unseen-bucket spread rule is installed only if its paired advantage on a disjoint meta-dev split has lower 95% CI > 0 |
| G4 | not attempted | no distinct fourth causal mechanism was preregistered; a G4 claim without one would be recursion theatre |

---

## 4. Results

### 4.1 Held-out battery (fresh tasks, never used for selection)

| Arm | Pooled | affine | p2 | p3 | p4 (unseen k) | mobius (unseen constructor) |
|---|---:|---:|---:|---:|---:|---:|
| FROZEN_G0 | 0.200 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| COMPUTE_MATCHED | 0.200 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| DOUBLE_COMPUTE | 0.200 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| RANDOM_INVENT | 0.440 | 0.41 | 0.47 | 0.45 | 0.43 | 0.44 |
| NO_DIAGNOSIS | 0.600 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 |
| HUMAN_DESIGNED | 1.000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| HUMAN_ORACLE | 1.000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| FULL_G1 | 0.400 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| **FULL_G2** | **0.800** | 1.00 | 1.00 | 1.00 | 1.00 | **0.00** |
| **FULL_G3** | **1.000** | 1.00 | 1.00 | 1.00 | 1.00 | **1.00** |
| NO_MEMORY | 0.717 | 0.67 | 1.00 | 0.96 | 0.96 | 0.00 |
| SHUFFLED_MEMORY | 0.408 | 0.67 | 0.71 | 0.54 | 0.12 | 0.00 |

`HUMAN_ORACLE` is an oracle: it is told the true family. It is an upper bound,
not a fair competitor. `HUMAN_DESIGNED` is the fair strong baseline: the
obvious hand-written bucket→constructor rule.

### 4.2 Preregistered tests

Holm family = H1–H11. Secondary decomposition tests are held in a separate
Holm family. `p` is the paired two-sided test; when the paired difference is
deterministic (SD < 1e-12) the Student t is undefined and the exact/Monte-Carlo
paired sign-flip is used instead. The method is recorded per test in
`RESULTS.json`.

| Test | Effect | 95% CI | Holm p | Decision |
|---|---:|---|---:|---|
| H1 capability (G2 vs G0) | +0.6000 | [+0.600, +0.600] | 4.0e−05 | **CONFIRMED** |
| H2 diagnosis+learning vs no diagnosis | +0.2000 | [+0.200, +0.200] | 4.0e−05 | **CONFIRMED** |
| H3 vs random invention | +0.3600 | [+0.330, +0.390] | 6.1e−17 | **CONFIRMED** |
| H4 vs human-designed rule | −0.2000 | [−0.200, −0.200] | 4.0e−05 | **INFERIOR** |
| H5 vs double compute | +0.6000 | [+0.600, +0.600] | 4.0e−05 | **CONFIRMED** |
| H6 vs shuffled memory | +0.3917 | [+0.274, +0.510] | 4.8e−06 | **CONFIRMED** |
| H7 transfer to unseen `k` (`p4`) | +1.0000 | [+1.000, +1.000] | 4.0e−05 | **CONFIRMED** |
| H8 transfer to unseen constructor (`mobius`) | +0.0000 | [0.000, 0.000] | 1.00 | **IDENTICAL — NULL** |
| H9 G3 vs G2 (second-order) | +0.2000 | [+0.200, +0.200] | 4.0e−05 | **CONFIRMED** |
| H10 late−early (G2) | +0.3698 | [+0.325, +0.414] | 1.4e−13 | **CONFIRMED** |
| H11 governed collective vs best lineage | +0.2000 | [+0.200, +0.200] | 4.0e−05 | **CONFIRMED** |
| H12 false invention on random permutations | 0/480 | — | — | **PASS** |
| H13 G1 vs G0 (first-order) | +0.2000 | [+0.200, +0.200] | 2.0e−05 | CONFIRMED (secondary) |
| H14 G2 vs G1 | +0.4000 | [+0.400, +0.400] | 2.0e−05 | CONFIRMED (secondary) |
| D1 diagnosis alone vs no diagnosis | −0.2000 | [−0.200, −0.200] | 2.0e−05 | **NEGATIVE** (secondary) |
| D2 memory vs no memory | +0.0833 | [+0.034, +0.133] | 1.9e−03 | CONFIRMED (secondary) |

### 4.3 The causal ladder

```
G0  frozen affine process                 0.20
G1  first-order operator synthesis        0.40   (+0.20 vs G0)
G2  selector learns from failure memory   0.80   (+0.40 vs G1)
G3  update rule of the selector improves  1.00   (+0.20 vs G2)
```

This is the requested shape. It is also narrow: every rung is a specific,
declared mechanism in a constructed finite-field world, not an open-ended
research organism.

---

## 5. The most important decomposition: diagnosis alone is a cost

D1 is negative: `FULL_G1` (diagnosis + synthesis, no learned selector) scores
**0.40**, while `NO_DIAGNOSIS` (no signature, three constructor attempts) scores
**0.60**. The signature consumes one of the three evaluations and, without a
learned mapping from signature to constructor, it buys less than the evaluation
it costs.

The value appears only when diagnosis is paired with memory:

- diagnosis + no learning: 0.40
- no diagnosis + no learning: 0.60
- diagnosis + learning (G2): 0.80
- diagnosis + learning + memory ablation (no memory): 0.717
- diagnosis + learning + shuffled memory: 0.408

This is a genuine causal finding, and it is the opposite of the naive story
"add introspection and it gets better." Introspection must be trained.

---

## 6. The discovery → invention → proof → inheritance loop

### 6.1 Discover

The engine's own failure log is the only source of the gap. In development
generation 2, every task in the `poly_low` bucket fails the affine fit while the
second-difference structure is constant. The engine records that signature and
tries `p2`; the first `p2` operator is admitted with provenance
`(task_tag, bucket, constructor, parameters, probe vector)`. No human supplied
the label "quadratic"; the constructor grammar was supplied, the diagnosis and
parameters were not.

**Verdict: PARTIAL.** The limitation is discovered from observable failures, but
the space of possible diagnoses is human-designed.

### 6.2 Invent

48 distinct candidate operators were admitted across the three GAP-OP arms.
Every candidate is non-affine on the 64-point probe; 48/48 are behaviourally
outside the frozen affine closure. Examples include `p2`, `p3`, `p4` and Möbius
maps with synthesised parameters. Affine solutions are labelled
`BASE_REDISCOVERY`, not counted as inventions.

**Verdict: YES, relative to the frozen basis.** Not novel to mathematics. A
finite-difference degree estimator and a Möbius cross-ratio test are known
ideas; the contribution is the admission-and-inheritance loop, not the
mathematics of either test.

### 6.3 Prove

G2 beats the frozen process by +0.60 (Holm p = 4.0e−05), beats double compute by
+0.60, beats random invention by +0.36, and is **inferior to the hand-written
human rule by −0.20**. G2's advantage is therefore real against the frozen and
compute controls, but it does **not** beat a competent human design. G3 matches
the human rule (1.00) and beats G2 by +0.20.

**Verdict: CONFIRMED against the declared controls; NOT superior to human
design at G2.**

### 6.4 Inherit

H7 is confirmed: G2 transfers to `p4`, an unseen parameter of a seen
constructor, at 1.00 vs 0.00. H8 is a clean null: G2 transfers **nothing** to
Möbius, an unseen constructor whose signature bucket never appeared in
development. The reason is mechanical: the `rational` bucket has no learned
preference, so the uniform order puts Möbius seventh, outside the two-attempt
budget.

**Verdict: PARTIAL.** Inheritance works within a seen signature bucket, not
across a genuinely new one.

### 6.5 Improve the improver

G3 diagnoses the H8 failure and changes the selector's **update rule**, not its
table: when a bucket has fewer than two observations, sample constructors
spread across the index space instead of exploiting the learned order. The rule
is installed only if its paired advantage over the ranked rule on a disjoint
meta-dev split has lower 95% CI > 0. It was installed in 24/24 seeds and lifts
the held-out score from 0.80 to 1.00, entirely by solving Möbius.

**Verdict: a narrow, one-step second-order gain.** G3 is a one-bit selection
among four human-supplied update rules. It is not open-ended second-order RSI,
and it does not establish Level E.

### 6.6 Compound

The G2 progress curve (fresh mixed tasks each generation, equal per-generation
budget) is:

```
0.635, 0.625, 0.609, 0.693, 1.000, 1.000, 1.000, 1.000
```

Late−early = +0.370 (Holm p = 1.4e−13), slope +0.070. The gain is real and is
not explained by extra per-generation compute: it comes from retained failure
memory. But it is **bounded**: it is a single step at generation 4 when `p3` is
learned, followed by a hard ceiling at 1.000. This is a learning curve, not
open-ended compounding. `NO_DIAGNOSIS` is flat at 1.000 on the same probe, so the
compounding is relative to the frozen/diagnosis-only arms, not an absolute
advantage over the strongest non-recursive baseline.

**Verdict: BOUNDED COMPOUNDING. Level E remains NOT ESTABLISHED.**

---

## 7. Failure memory

| Comparison | Effect | Decision |
|---|---:|---|
| G2 vs shuffled memory | +0.392 | CONFIRMED |
| G2 vs no memory (reset each generation) | +0.083 | CONFIRMED (secondary) |

Cross-generation memory adds +0.083 over within-generation learning; shuffling
the memory collapses the score to 0.408. Memory is doing causal work, but the
effect is modest once within-generation learning is allowed. This is consistent
with KSR-22's warning that memory alone is not the bottleneck.

---

## 8. Collective evolution

Three lineages with disjoint development families:

| Lineage | Development families | Pooled held-out |
|---|---|---:|
| L1 | affine, p2 | 0.40 |
| L2 | p3 | 0.80 |
| L3 | p4, mobius | 0.80 |

| Arm | Pooled held-out |
|---|---:|
| SINGLE_BEST | 0.800 |
| NO_EXCHANGE (mean of lineages) | 0.661 |
| RANDOM_EXCHANGE | 0.292 |
| **FULL_EXCHANGE (governed, re-validated)** | **1.000** |

Full exchange beats the strongest single lineage by +0.20 (Holm p = 4.0e−05).
The receiver re-fits every foreign constructor on its own fresh split before
admission; random exchange destroys the mapping and scores 0.292.

**Verdict: COLLECTIVE ADVANTAGE CONFIRMED under an operator-declared disjoint
partition.** This is not evidence of emergent collective intelligence. The
lineages are simulated policies; the partition is designed by the operator; a
single lineage that had seen all families would have scored 1.00 alone.

---

## 9. Novelty and false-invention audit

- **48** candidate inventions checked; **48/48** are behaviourally outside the
  frozen affine closure (`NOVEL_VS_FROZEN_CLOSURE`).
- **0/480** false inventions on uniformly random permutations. The admission
  gate did not invent a lookup table for noise.
- Each invention is published as an executable specification with its 64-point
  probe vector and SHA-256 fingerprint. The offline verifier re-executes every
  one and rejects a mutated probe.

**Caveat.** Novelty is relative to the frozen basis, verified behaviourally.
It is not a claim of mathematical priority, and the constructor grammar is
human-supplied. A primitive only becomes part of the organism after the
admission gate and the offline re-execution; that standard is met here.

---

## 10. Negative, null and failed results (published with equal weight)

1. **H8 is a null.** G2 does not transfer to an unseen constructor family. This
   is the central limitation the campaign exposes.
2. **H4 is negative.** G2 is inferior to a hand-written human rule by 0.20.
3. **D1 is negative.** Diagnosis alone makes the system worse (−0.20) because it
   costs an evaluation and has no learned mapping to exploit.
4. **Compounding saturates.** The curve reaches 1.00 at generation 4 and stays
   there; no further generational gain is demonstrated.
5. **Level E is not established.** G3 is a one-step meta-rule selection, not an
   open-ended improver-of-the-improver.
6. **No external review, no independent reproduction.** Both counts are zero.
7. **The random-permutation gate passes trivially** because the constructor
   families cannot fit random data; a harder adversarial test is still needed.
8. **The compute controls are weak by construction.** Extra affine search cannot
   express a nonlinear map, so `COMPUTE_MATCHED` and `DOUBLE_COMPUTE` are
   ceiling tests, not serious competitors. `NO_DIAGNOSIS` and `RANDOM_INVENT` are
   the informative compute controls.

---

## 11. Statistical integrity

- Preregistered before execution; SHA-256 bound in `prereg_sha256.txt`.
- Paired design: the same seed drives task draws and budgets for every arm.
- 24 seeds; Holm-Bonferroni over the 11 primary hypotheses; secondary tests in a
  separate family.
- 95% t CIs for non-degenerate paired differences.
- **Degenerate-case correction.** When a paired difference has zero variance
  across seeds the Student t is undefined. The engine and the verifier both
  switch to the paired sign-flip test (exact for n ≤ 20, deterministic
  Monte-Carlo with a fixed seed for n = 24). The method is recorded per test.
  The zero-variance CIs are honest but degenerate; MDE is reported as 0 and
  should not be read as "perfect power."
- The verifier recomputes every mean, difference, CI, p-value, Holm adjustment
  and decision from the raw per-seed records: **380 checks, 0 failures**.
- **Tamper tests: 3/3 rejected** (raw outcome, invention probe, summary mean).
- The analysis is deterministic apart from the timestamp and wall-clock fields;
  two consecutive runs produce identical numerical payloads.

**What the statistics do not fix.** The endpoints are discrete and often exactly
0 or 1 because the constructor fits are exact. The design has little task-level
noise. The inference is about a deterministic constructed design, not a random
sample from a scientific population. The effect sizes should not be generalised
to other domains.

---

## 12. Independent verification and reproduction

The bundle contains:

- `KSR96_PREREGISTRATION.json`
- `KSR96_RESULTS.json` (summary, tests, raw per-seed records, collective, false-invention records)
- `KSR96_INVENTIONS.json` (executable operator specs + probe vectors + fingerprints)
- `verify_ksr96_offline.py` (no engine import; recomputes the claims)
- `MANIFEST.sha256`, `MERKLE_ROOT.txt`
- `SIGNATURES.json` (detached Ed25519 over the Merkle root and index, if the key is available)
- `KSR96_INTEGRITY_SEAL.json` (local integrity record; **not** an OMEGA seal)
- `REPRODUCE.md`, `KSR96_COST_LEDGER.json`

Run:

```bash
python3 -I verify_ksr96_offline.py .
python3 -I verify_ksr96_offline.py --tamper .
```

The verifier establishes record integrity and arithmetic. It does **not**
establish scientific truth. An OMEGA seal, if later granted, would also only
establish integrity at sealing time.

**Independent reproduction: 0.** No unaffiliated researcher has re-run this
experiment. The correct milestone is `READY FOR INDEPENDENT REVIEW`, not
`REVIEWED` and not `REPLICATED`.

---

## 13. Limitations (explicit)

1. **Constructed microcosm.** Unary maps on Z/257 are not a general scientific
   domain, not software engineering, not mathematics, not ARC.
2. **Human-supplied grammar.** The system discovers parameters and selection,
   not new mathematics. The constructor families are declared by the operator.
3. **Narrow novelty.** Behavioural novelty relative to the frozen affine basis.
4. **No LLM.** Zero model calls; the "research organism" is a deterministic
   search procedure, not a language-model scientist.
5. **Same-team evaluation.** The team that designed the study also wrote the
   evaluator. The offline verifier is a record check, not an independent judge.
6. **Operator-declared collective partition.** The lineages are simulated and
   the disjoint-family split is designed, so the collective result is a
   demonstration of governed exchange, not emergent organisation.
7. **Bounded compounding.** The curve saturates; Level E is not established.
8. **Weak compute controls.** Extra affine search cannot express nonlinear
   maps; the informative controls are no-diagnosis and random invention.
9. **No external benchmark.** No CLadder, ARC, code-repair or formal-proof task
   was run. No claim of real-world generalisation is made.
10. **No OMEGA seal.** The campaign did not allocate or claim an OMEGA number.

---

## 14. What this does not show

- It does not show AGI.
- It does not show general recursive self-improvement.
- It does not show Level E.
- It does not show that CAIN discovers better ways to discover in an open-ended
  sense. It shows a four-rung ladder inside a declared finite world.
- It does not show that the learned selector beats a human designer; at G2 it
  loses to one.
- It does not show independent reproducibility. Count: **0**.

---

## 15. Roadmap for KSR-97 (prioritised)

1. **Break the seen-bucket ceiling.** The H8 null is the binding constraint. Add
   an explicit curiosity objective over *signature buckets*, not just
   constructors, and preregister a test on a constructor family outside the
   current grammar (e.g., piecewise or bitwise). Predict: the spread rule buys
   one unseen bucket, not an open-ended stream.
2. **Make diagnosis free or cheaper.** D1 shows diagnosis is a net cost without
   learning. Test an amortised signature that is computed once per generation
   and shared across tasks, at equal budget.
3. **Test a genuinely non-affine held-out domain.** Run the same loop on
   piecewise maps, bitwise maps, and a small real code-repair suite with an
   independent scorer. Report the failure honestly if it does not transfer.
4. **Replace the one-bit meta-rule with a learned meta-policy**, then test
   whether *that* meta-policy improves on fresh meta-dev families. This is the
   first honest G4 candidate; do not run it until a distinct causal mechanism is
   specified.
5. **External reproduction.** Publish the bundle and recruit one unaffiliated
   researcher to run `verify_ksr96_offline.py` and re-implement one arm. Count
   attestations; do not call a vendor clean-copy run "independent."
6. **Precommit a fresh-salt replication** of the G2/G3 contrast before running
   it, and report the result even if it flips.

---

## Appendix A — the seven requested outcomes

| Outcome | Required evidence | KSR-96 status |
|---|---|---|
| Autonomous discovery | operator-independent hypotheses | **PARTIAL** — gap diagnosed from the engine's own failure log; grammar human-supplied |
| Novel invention | independently validated primitives | **PARTIAL** — 48/48 behaviourally novel vs frozen closure, offline re-executed; not independently reviewed |
| Recursive improvement | causal second-order gains | **NARROW SUPPORT** — G3 +0.20 via a one-bit meta-rule; not open-ended |
| Compounding | successive-generation advantages | **BOUNDED** — +0.37 late−early, saturates at generation 4 |
| Collective evolution | cross-lineage superiority | **SUPPORTED UNDER DECLARED PARTITION** — +0.20 over best lineage |
| Generalization | unseen-domain transfer | **PARTIAL** — unseen `k` yes (1.00); unseen constructor no (0.00) at G2, yes at G3 |
| Reproducibility | independent external attestations | **0 attestations** — ready for review, not reviewed |

## Appendix B — the mission's mandatory status lines

```
AGI: NOT ESTABLISHED
RSI: EXPERIMENTAL
LEVEL E: NOT ESTABLISHED UNTIL DIRECTLY DEMONSTRATED
EXTERNAL REPRODUCTIONS: 0
EXTERNAL REVIEW: NOT OBTAINED
OMEGA SEAL: NONE CLAIMED
```

*Every negative in this report is part of the result. If a number here cannot be
reproduced from the bundle, that is the most important finding in the report.*
