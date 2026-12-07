# KSR-96 — publication record

**Generated:** 2026-12-07T23:40:00Z
**Campaign:** KSR-96 / CAIN-43 VISION

## Live public surfaces

| Surface | URL | Status |
|---|---|---|
| GitHub campaign repository | https://github.com/cainstudio/cain42-ksr96 | **PUBLISHED** |
| GitHub Discussion #1 | https://github.com/cainstudio/cain42-ksr96/discussions/1 | **PUBLISHED** |
| Hugging Face dataset | https://huggingface.co/datasets/vicentenoriega/cain43-ksr96 | **PUBLISHED** |
| Hugging Face Space mirror | https://huggingface.co/spaces/vicentenoriega/CAIN-42 | **PUBLISHED** (paper, catalog, feed, snapshots, bundle) |
| Canonical evidence bundle | https://clawx.click/evidence/ksr96-gapop-diagnosis-conditioned-primitive-synthesis-2026-12-07/ | **PREPARED LOCALLY** |

## Local site trees prepared

- `clawx-site/ksr96.html` and `clawx-site/ksr96-snapshot.json`
- `cainstudio-homepage/ksr96.html` and `cainstudio-homepage/ksr96-snapshot.json`
- `platform-gateway/frontend/ksr96.html` and `platform-gateway/frontend/ksr96-snapshot.json`
- `clawx-site/evidence/ksr96-…/` (the full bundle)
- Feed and catalog updates in all three trees and the Hugging Face mirror

These are **prepared files**, not a claim of live deployment. The production
sites must be deployed by their normal pipeline before the local HTML is live.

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
