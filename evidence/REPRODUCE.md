# KSR-96 — reproduction instructions

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**External reproductions:** 0

## What a reviewer can do without trusting us

1. **Verify the record.**
   ```bash
   python3 -I verify_ksr96_offline.py .
   python3 -I verify_ksr96_offline.py --tamper .
   ```
   Expected: `380 checks, 0 failures, PASS`; `3/3` tamper mutations rejected.
   The verifier imports no CAIN engine code. It recomputes every mean, paired
   difference, 95% CI, sign-flip/t p-value, Holm adjustment and decision from
   the published raw per-seed records. It also re-executes every invented
   operator from its published specification on the published probe inputs and
   recomputes its SHA-256 fingerprint.

2. **Re-run the engine.**
   ```bash
   python3 experiments/ksr96/ksr96.py
   ```
   Requires Python 3.10+ and the repository's dependency-free
   `cain-42-independent-review/tools/stats.py`. Expected wall time: ~30 s on one
   CPU. The numerical payload is deterministic; only the timestamp and
   wall-clock field change between runs.

3. **Re-implement one arm independently.** The smallest useful independent
   check is `FULL_G2` on `p4` and `mobius`:
   - Generate `f(x) = x^4 + a·x + b mod 257` and
     `f(x) = (a·x+b)/(c·x+1) mod 257` with random parameters.
   - Give the solver 10 `(x,y)` pairs and 5 held-out query pairs.
   - The frozen base is affine only.
   - `FULL_G2` estimates the polynomial degree and the Möbius consistency from
     the training pairs, then fits the selected constructor over Z/257.
   - It should solve `p4` and fail `mobius`; the G3 spread rule should solve both.
   Publish your own task generator and scorer, not ours.

4. **Re-run on fresh seeds.** Change `SEEDS` in `ksr96.py` or pass a new list in
   your own copy. The preregistered seeds are `9601…9624`. A fresh-salt
   replication is a new experiment; report it separately.

## What is not reproducible by construction

- There is no OMEGA seal to verify. The bundle has a local Ed25519
  publication-integrity signature only.
- An OMEGA seal, if granted later, would prove integrity at sealing time, not
  scientific truth.
- A vendor clean-copy run is **not** an independent reproduction. Only an
  unaffiliated researcher who re-runs the study and signs an attestation counts.
