# KSR-96 — one page

**CAIN-43 VISION · GAP-OP · 2026-12-07**

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTIONS: 0.

## The question

Can a discovery engine diagnose a capability gap it was not told about, synthesise
an operator outside its frozen closure, prove an advantage at equal evaluation
budget, inherit it into another lineage, and improve the mechanism that selects
operators?

## What was run

A 24-seed, 8-generation, 12-arm experiment on unary maps over Z/257. Frozen base:
affine only. Held-out battery: fresh affine, quadratic, cubic, quartic and Möbius
tasks. 0 model calls, $0 API, one CPU host, ~27 s.

## The ladder

| | |
|---|---|
| G0 frozen affine | 0.20 |
| G1 first-order operator synthesis | 0.40 |
| G2 selector learns from failure memory | 0.80 |
| G3 update rule of the selector improves | 1.00 |

## The five findings that matter

1. **First-order invention works, narrowly.** G2 beats the frozen process by
   +0.60 and double compute by +0.60, but is **inferior to a hand-written human
   rule by −0.20**.
2. **Diagnosis alone is a cost.** G1 (diagnosis, no learning) scores 0.40 vs
   0.60 for no diagnosis. Introspection must be trained.
3. **Transfer stops at the signature bucket.** G2 transfers to an unseen
   polynomial degree (1.00) but transfers **nothing** to a Möbius constructor
   (0.00). This is the central null.
4. **A one-bit meta-rule fixes the null.** G3 installs an unseen-bucket spread
   rule after a paired counterfactual test on a disjoint split. It solves Möbius
   and lifts 0.80 → 1.00. This is a narrow second-order gain, not Level E.
5. **Compounding is bounded.** The curve rises to 1.00 at generation 4 and
   saturates. Late−early +0.37, then a ceiling.

## Novelty and safety

- 48 candidate operators, 48/48 behaviourally outside the frozen affine closure.
- 0/480 false inventions on random permutations.
- Every operator is published as an executable specification and re-executed by
  the offline verifier.

## Collective

Three lineages under a declared disjoint-family partition: best single 0.80,
no exchange 0.66, governed re-validated exchange **1.00**, random exchange 0.29.

## What this is not

Not AGI. Not general RSI. Not Level E. Not independent reproduction. Not an
OMEGA-sealed result. A constructed, preregistered, offline-verifiable
demonstration of a four-rung discovery ladder and its exact failure boundary.

**Verify:** `python3 -I verify_ksr96_offline.py .` → 380 checks, 0 failures;
tamper 3/3 rejected.
