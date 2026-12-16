# External review and replication status

**Standing scientific status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

## 1. External Reviewer Attestations Verified: 1

**Amanda** (`1amanda-ctrl`) · Ed25519 public key
`yzmWfO1apIrOSmr3wGD/Xr7OGYw/6TtCX0ysUmUu3lQ=` · signature
`eJtdev9VxF3skSe5BL1hJyi5TXIVWAX3jj8t3DJTVuMZaab1QvHtqoX3Wy7OzxWlvMy+2k2alrTlXbW2KiEmAw==`
· reviewed `2026-12-07T18:21:15Z` · result **PASS** ·
`cain42.external-review.v1` signature verified in
`cainstudio/cain-42-external-review-ledger`.

## 2. Independent Offline Artifact & Statistical Replications: 1

Amanda did not merely read files. She independently executed **47 deterministic
verification and statistical recomputation checks from scratch** on an
independent `aarch64` environment (Termux, Python 3.14, cryptography 51.0.0,
NumPy 2.5.5):

| Repository | Checks |
|---|---|
| `cainstudio/cain-42-algorithmic-rsi-evidence` | `3/3` packaging and license unit tests; `34/34` standalone offline bundle verifiers recomputing SHA-256 manifests, Merkle roots, Ed25519 seals and raw row statistics (`H4`/`H8`/`H9`); `10/12` active 1-byte tamper-rejection test (`REPORT.md` edit caught) |
| `cainstudio/cain42-ksr81r-engine-replay` | `10/10` offline seal and statistical verification checks across seeds `1000–1007`; `15/16` deterministic arms bit-identical; `inventions={19}`, `solve={0.7667}` |

That is 47 deterministic checks (3 + 34 + 10), plus the 10/12 tamper test.

## 3. Withheld-source live engine: not rerun externally

`cain.ksr81r.engine` remains withheld under the black-box verification scope.
Live source re-execution (`replay_ksr81r.py`) remains gated. External review of
`KSR-96`/`KSR-100` remains open. Broad real-world benchmark generalisation
remains open. **No OMEGA seal is implied by this review.**

## 4. Reproduce the attestation check

```bash
git clone https://github.com/cainstudio/cain-42-external-review-ledger
cd cain-42-external-review-ledger
python3 verify_attestation.py ATTESTATION_1AMANDA_2026-12-07.json
python3 verify_ledger.py
```

Expected: `PASS` for the signature, then `attestations recorded: 1 / CONSISTENT`.

**Ledger:** https://github.com/cainstudio/cain-42-external-review-ledger
**Signed document:** https://github.com/cainstudio/cain-42-external-review-ledger/blob/main/ATTESTATION_1AMANDA_2026-12-07.json
