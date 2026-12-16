---
license: other
pretty_name: CAIN-43 KSR-96 GAP-OP
tags:
  - recursive-self-improvement
  - program-synthesis
  - reproducibility
  - cain-42
---

# CAIN-43 / KSR-96 — GAP-OP

## Verified external review

**External Reviewer Attestations Verified: 1** — Amanda (`1amanda-ctrl`), Ed25519 public key
`yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`, signature `eJtdev9VxF3skSe5BL1hJyi5TXIVWAX3jj8t3DJTVuMZaab1QvHtqoX3Wy7OzxWlvMy+2k2alrTlXbW2KiEmAw==`, reviewed `2026-12-07T18:21:15Z`, result **PASS**.
[Ledger](https://github.com/cainstudio/cain-42-external-review-ledger) · [Reviewer repository](https://github.com/1amanda-ctrl/cain-42-3rd-party-independent-auditor-reviewer-assessment-analysis-) · [Signed document](https://github.com/cainstudio/cain-42-external-review-ledger/blob/main/ATTESTATION_1AMANDA_2026-12-07.json).

**Independent Offline Artifact & Statistical Replications: 1** — `cain-42-algorithmic-rsi-evidence`
(`3/3` packaging, `34/34` standalone offline bundle verifiers, `10/12` tamper rejection) and
`cain42-ksr81r-engine-replay` (`10/10` offline seal & statistical checks across seeds `1000–1007`,
`15/16` deterministic arms bit-identical): **47 deterministic checks**, plus the tamper test.

**Withheld-source live engine: not rerun externally** — `cain.ksr81r.engine` remains withheld; live
source re-execution, external review of this KSR-96 campaign, and broad real-world benchmark
generalisation remain open.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of this repository: open.**
No OMEGA seal is claimed. The evidence bundle carries a local Ed25519 integrity
signature only.

Diagnosis-conditioned primitive synthesis, governed inheritance, and a
preregistered test of second-order compounding on a constructed Z/257 microcosm.

- Ladder: G0 0.20 → G1 0.40 → G2 0.80 → G3 1.00.
- 48/48 candidate operators behaviourally outside the frozen affine closure.
- 0/480 false inventions on random permutations.
- Offline verifier: 382 checks, 0 failures; tamper 3/3 rejected.
- Central null: no transfer to an unseen constructor at G2; a one-bit meta-rule
  repairs it at G3. Compounding is bounded.

Verify: `python3 -I evidence/verify_ksr96_offline.py evidence`.

This is not AGI, not general RSI, not Level E, and not independently reproduced.

# CAIN-43 / KSR-96 — GAP-OP

**Diagnosis-conditioned primitive synthesis, governed inheritance, and a preregistered test of second-order compounding.**

> **Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

> **External Reviewer Attestations Verified: 1** — Amanda (`1amanda-ctrl`), Ed25519 public key
> `yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=`, `cain42.external-review.v1` signature verified in
> `cainstudio/cain-42-external-review-ledger`.
>
> **Independent Offline Artifact & Statistical Replications: 1** — full deterministic recomputation of
> SHA-256 manifests, Merkle roots, bundle Ed25519 signatures, active tamper rejection and raw experimental
> statistics across `cain-42-algorithmic-rsi-evidence` (`3/3`, `34/34`, `10/12` tamper) and
> `cain42-ksr81r-engine-replay` (`10/10` across seeds `1000–1007`, `15/16` deterministic arms
> bit-identical): **47 deterministic checks**, plus the tamper test.
>
> **Withheld-source live engine: not rerun externally** — `cain.ksr81r.engine` remains withheld; live source
> re-execution, external review of this KSR-96 campaign, and broad real-world benchmark generalisation remain open.
>
> **Standing:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`.

> **OMEGA seal:** none claimed. The evidence bundle carries a local Ed25519
> publication-integrity signature only. This campaign is **not** covered by the
> external attestation, which is scoped to the two offline repositories named above.

## The question

Can a discovery engine diagnose a capability gap it was not told about,
synthesise an operator outside its frozen closure, prove an advantage at equal
evaluation budget, inherit it into another lineage, and then improve the
mechanism that selects operators — without the gain being explained by extra
compute, memory, or random search?

## The ladder (24 seeds, 8 generations, 12 arms, Z/257)

| Level | Mechanism | Held-out |
|---|---|---:|
| G0 | frozen affine process | 0.20 |
| G1 | first-order operator synthesis | 0.40 |
| G2 | selector learns from failure memory | 0.80 |
| G3 | update rule of the selector improves | 1.00 |

## Five findings

1. **First-order synthesis works, narrowly.** G2 beats frozen and double compute
   by +0.60, but is **inferior to a hand-written human rule by −0.20**.
2. **Diagnosis alone is a cost.** G1 (diagnosis, no learning) 0.40 vs
   no-diagnosis 0.60. Introspection must be trained.
3. **Transfer stops at the signature bucket.** G2 transfers to an unseen degree
   (1.00) but transfers nothing to an unseen Möbius constructor (0.00). This is
   the central null.
4. **A one-bit meta-rule repairs that null.** G3 installs an unseen-bucket spread
   rule after a paired counterfactual test on a disjoint split: 0.80 → 1.00.
   This is a narrow second-order gain, not Level E.
5. **Compounding is bounded.** The curve reaches 1.00 at generation 4 and
   saturates.

## Novelty and safety

- 48/48 candidate operators are behaviourally outside the frozen affine closure.
- 0/480 false inventions on random permutations.
- Every operator is published as an executable specification and re-executed by
  the offline verifier.

## Verify

```bash
python3 -I evidence/verify_ksr96_offline.py evidence
python3 -I evidence/verify_ksr96_offline.py --tamper evidence
```

Expected: **382 checks, 0 failures, PASS**; **3/3** tamper mutations rejected.
The verifier imports no engine code. It recomputes every mean, paired
difference, CI, p-value, Holm adjustment and decision from the raw records, and
re-executes every invented operator from its published specification.

## Reproduce

```bash
python3 experiments/ksr96/ksr96.py
```

Requires Python 3.10+ and the vendored dependency-free `stats.py`. Expected
wall time ~30 s on one CPU. The numerical payload is deterministic; only the
timestamp and wall-clock field change.

## What this is not

Not AGI. Not general RSI. Not Level E. Not independent reproduction. Not an
OMEGA-sealed result. A constructed, preregistered, offline-verifiable
demonstration of a four-rung discovery ladder and its exact failure boundary.

## Contents

| Path | Artifact |
|---|---|
| `REPORT.md` | full technical report |
| `PAPER.md` | paper-style write-up |
| `NEGATIVE_RESULTS.md` | nulls, negatives, failed controls |
| `LIMITATIONS.md` | explicit limits |
| `REPRODUCE.md` | reviewer instructions |
| `evidence/` | sealed-integrity bundle, verifier, manifest, Merkle root, raw records |
| `experiments/ksr96/` | preregistration, engine, results, inventions, verifier |

**Merkle root:** `d5d42012ca8c474fc32b5fdaada2e32c76c695fd2accc7f2f0f8fa79a99b5fab`

## Public surfaces

- GitHub: https://github.com/cainstudio/cain42-ksr96
- Discussion: https://github.com/cainstudio/cain42-ksr96/discussions/1
- Hugging Face dataset: https://huggingface.co/datasets/vicentenoriega/cain43-ksr96
- Hugging Face Space mirror: https://huggingface.co/spaces/vicentenoriega/CAIN-42
- Publication record: `PUBLICATION.md`

## Citation

Noriega, V. & Co-Founders (2026). *KSR-96: GAP-OP — diagnosis-conditioned
primitive synthesis, governed inheritance, and a preregistered test of
second-order compounding.* FIRME AI CORPORATION. CAIN-43 VISION.

## External audit scope (2026-12-08)

Signed external audit: **100 public cainstudio repositories**, **165 standalone offline verifiers PASSED**, 3 private-source scripts gated. Ed25519 signature verified in `cainstudio/cain-42-external-review-ledger`. **Reviewer independence: NOT ESTABLISHED** per the ledger's `REVIEW_STATUS.json`; external verification of this repository: open. This campaign is not in the signed scope list. The private source engine was not part of that audit.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.
