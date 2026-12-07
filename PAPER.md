# PAPER-07 — KSR-96: GAP-OP, diagnosis-conditioned primitive synthesis and the boundary of second-order improvement

**CAIN-43 VISION · FIRME AI CORPORATION · 2026-12-07**

> **Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTIONS: 0 · EXTERNAL REVIEW: NOT OBTAINED.
> **No OMEGA seal is claimed.** The bundle carries a local Ed25519 publication-integrity signature only.

## Abstract

We report a preregistered 24-seed, 8-generation, 12-arm experiment on a
constructed microcosm (unary maps over Z/257) that tests whether a discovery
engine can diagnose a capability gap it was not told about, synthesise an
operator outside its frozen closure, prove an advantage at equal evaluation
budget, inherit the operator into a second lineage, and then improve the
mechanism that selects operators. The system climbs a four-rung ladder: frozen
0.20 → first-order synthesis 0.40 → learned selector 0.80 → improved selector
update rule 1.00 on a fresh held-out battery. Three results constrain the
interpretation. First, diagnosis alone is a net cost (−0.20 versus an
undiagnosed search); it pays only when paired with a learned signature→
constructor map. Second, transfer stops at the signature bucket: the learned
selector transfers to an unseen polynomial degree (1.00) but transfers nothing
to an unseen Möbius constructor (0.00). Third, a one-bit meta-rule selected by
paired counterfactual replay on a disjoint split repairs that specific null
(0.80 → 1.00) but is not open-ended second-order RSI. The learned selector is
inferior to a hand-written human rule by 0.20 at G2 and matches it only at G3.
Compounding is bounded and saturates at generation 4. 48/48 candidate operators
are behaviourally outside the frozen affine closure, and 0/480 false inventions
occur on random permutations. All raw records, executable operator
specifications, a standalone verifier (382 checks, 3/3 tamper rejected) and a
manifest/Merkle root are published. Independent reproduction count: 0.

## 1. Introduction

The CAIN-42 record is a sequence of bounded gains and published nulls. Its
strongest current result is first-order: certified out-of-closure primitive
invention with inheritance (KSR-83, +0.398, seal denied). Second-order
improvement is not established: KSR-92 H8 is an informative null (p = 0.071),
KSR-22's meta-selector evolution is negative (−0.0117), and KSR-22R found that
candidate-level validation does not predict future gain once difficulty is
controlled (partial r = −0.0686). KSR-96 was designed against that record.

The question is narrow: **can the organism discover a better way to discover,
prove it at equal budget, inherit it, and then improve the improver?** We do not
claim AGI, general RSI, or Level E.

## 2. Method

### 2.1 Substrate

Tasks are unary maps `f: Z/257 → Z/257` with 10 training pairs and 5 query
pairs. The frozen base expresses only affine maps. Development generations
rotate through affine, quadratic (`p2`) and cubic (`p3`). The final battery has
fresh tasks from five families: `affine`, `p2`, `p3`, `p4` (unseen degree) and
`mobius` (unseen constructor).

### 2.2 GAP-OP

1. **Residual signature** from training pairs: lowest exact polynomial degree
   `k`, Möbius consistency, and a bucket (`poly_low`, `poly_high`, `rational`).
2. **Operator synthesis** by exact modular fitting (2 points for affine/power,
   3 for Möbius).
3. **Admission** on query accuracy, two independent tasks per structural
   constructor, and behavioural novelty against the frozen affine closure.
4. **Governed inheritance**: a receiving lineage re-fits and validates every
   foreign constructor on its own fresh split.
5. **Meta-update**: an unseen-bucket spread rule is installed only if its paired
   advantage over the ranked rule on a disjoint meta-dev split has lower 95%
   CI > 0.

### 2.3 Design

24 seeds, 8 generations, 12 tasks per generation, 3 candidate evaluations per
task (diagnosis costs 1). Arms: `FROZEN_G0`, `COMPUTE_MATCHED`,
`DOUBLE_COMPUTE`, `RANDOM_INVENT`, `NO_DIAGNOSIS`, `HUMAN_DESIGNED`,
`HUMAN_ORACLE`, `FULL_G1`, `FULL_G2`, `FULL_G3`, `NO_MEMORY`,
`SHUFFLED_MEMORY`. Hypotheses, endpoints, SESOI = 0.05, Holm family and
stopping rule were frozen before execution (preregistration SHA-256
`44afff7e…`). Zero model calls, $0 API, one CPU host.

## 3. Results

| Arm | Pooled | affine | p2 | p3 | p4 | mobius |
|---|---:|---:|---:|---:|---:|---:|
| FROZEN_G0 | 0.20 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| DOUBLE_COMPUTE | 0.20 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| RANDOM_INVENT | 0.44 | 0.41 | 0.47 | 0.45 | 0.43 | 0.44 |
| NO_DIAGNOSIS | 0.60 | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 |
| HUMAN_DESIGNED | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| FULL_G1 | 0.40 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| **FULL_G2** | **0.80** | 1.00 | 1.00 | 1.00 | 1.00 | **0.00** |
| **FULL_G3** | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | **1.00** |
| NO_MEMORY | 0.717 | 0.67 | 1.00 | 0.96 | 0.96 | 0.00 |
| SHUFFLED_MEMORY | 0.408 | 0.67 | 0.71 | 0.54 | 0.12 | 0.00 |

Primary paired tests (Holm over H1–H11): G2−G0 +0.60 (p = 4.0e−05),
G2−NO_DIAGNOSIS +0.20 (p = 4.0e−05), G2−RANDOM +0.36 (p = 6.1e−17),
G2−HUMAN −0.20 (**INFERIOR**), G2−DOUBLE +0.60, G2−SHUFFLED +0.392,
G2 on p4 vs G0 +1.00, G2 on mobius vs G0 0.00 (**IDENTICAL**),
G3−G2 +0.20 (p = 4.0e−05), late−early G2 +0.370 (p = 1.4e−13),
collective +0.20 (p = 4.0e−05). Secondary: G1−G0 +0.20,
G2−G1 +0.40, diagnosis-alone −0.20 (**NEGATIVE**), memory +0.083.

## 4. The five findings

1. **First-order synthesis works but does not beat a human rule at G2.**
2. **Diagnosis alone is a cost.** Introspection must be trained.
3. **Transfer stops at the signature bucket.** The H8 null is the boundary.
4. **A one-bit meta-rule repairs the boundary** (0.80 → 1.00), but it is not
   open-ended second-order improvement.
5. **Compounding is bounded** and saturates at generation 4.

## 5. Novelty and safety

48/48 candidate operators are behaviourally outside the frozen affine closure;
0/480 false inventions on random permutations. Each operator is published as an
executable specification and re-executed by the verifier. Novelty is relative to
the frozen basis, not mathematical priority; the constructor grammar is
human-supplied.

## 6. Limitations

Constructed microcosm; human-supplied grammar; no language model; same-team
evaluation; operator-declared collective partition; discrete endpoints;
degenerate-variance inference corrected by sign-flip tests; no external
benchmark; no OMEGA seal; **0 independent reproductions**.

## 7. Reproduction

```bash
python3 -I verify_ksr96_offline.py .
python3 -I verify_ksr96_offline.py --tamper .
python3 experiments/ksr96/ksr96.py
```

Bundle: `clawx-site/evidence/ksr96-gapop-diagnosis-conditioned-primitive-synthesis-2026-12-07/`.
Merkle root: `d5d42012ca8c474fc32b5fdaada2e32c76c695fd2accc7f2f0f8fa79a99b5fab`.
