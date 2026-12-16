# KSR-96 — publication record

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


**Generated:** 2026-12-07T23:40:00Z
**Campaign:** KSR-96 / CAIN-43 VISION

## Live public surfaces

| Surface | URL | Status |
|---|---|---|
| GitHub campaign repository | https://github.com/cainstudio/cain42-ksr96 | **PUBLISHED** |
| GitHub Discussion #1 | https://github.com/cainstudio/cain42-ksr96/discussions/1 | **PUBLISHED** |
| Hugging Face dataset | https://huggingface.co/datasets/vicentenoriega/cain43-ksr96 | **PUBLISHED** |
| Hugging Face Space mirror | https://huggingface.co/spaces/vicentenoriega/CAIN-42 | **PUBLISHED** (paper, catalog, feed, snapshots, bundle) |
| Canonical evidence bundle | https://clawx.click/evidence/ksr96-gapop-diagnosis-conditioned-primitive-synthesis-2026-12-07/ | **LIVE (HTTP 200)** |

## Local site trees prepared

- `clawx-site/ksr96.html` and `clawx-site/ksr96-snapshot.json`
- `cainstudio-homepage/ksr96.html` and `cainstudio-homepage/ksr96-snapshot.json`
- `platform-gateway/frontend/ksr96.html` and `platform-gateway/frontend/ksr96-snapshot.json`
- `clawx-site/evidence/ksr96-…/` (the full bundle)
- Feed and catalog updates in all three trees and the Hugging Face mirror

The three production sites are served directly from these trees on this host. The new pages, bundle, feed and paper card were checked live: HTTP 200.

## Not claimed

- **No OMEGA seal.** None was requested or allocated. The bundle carries a local
  Ed25519 publication-integrity signature over its Merkle root.
- **No independent review.** Count: 0.
- **No independent reproduction.** Count: 0.
- **No live deployment of the three production sites** in this run.
- **No canonical private-repository push** of the scoped research files in this
  run (the dedicated public repository is the published campaign record).

## Integrity

- Merkle root: `d5d42012ca8c474fc32b5fdaada2e32c76c695fd2accc7f2f0f8fa79a99b5fab`
- Verifier: `python3 -I evidence/verify_ksr96_offline.py evidence` → 382 checks, 0 failures
- Tamper: `python3 -I evidence/verify_ksr96_offline.py --tamper evidence` → 3/3 rejected
- Clean-room clone: PASS
