#!/usr/bin/env python3
"""Build the KSR-96 public evidence bundle.

Creates a self-contained directory under clawx-site/evidence/, computes the
manifest and Merkle root, runs the standalone verifier, and (if the pinned
evidence key is available) adds a detached Ed25519 publication-integrity
signature.  It does NOT allocate or claim an OMEGA seal.
"""
from __future__ import annotations

import base64
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TARGET = ROOT / "clawx-site" / "evidence" / "ksr96-gapop-diagnosis-conditioned-primitive-synthesis-2026-12-07"
KEY_REG = ROOT / "private" / "signing-keys" / "KEY_REGISTRY.private.json"
PAYLOAD_DOMAIN = "cain42.ksr96.evidence.bundle.v1"
SKIP = {"MANIFEST.sha256", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json",
        "SIGNATURES.json", "KSR96_INTEGRITY_SEAL.json"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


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


def load_key():
    if not KEY_REG.exists():
        return None
    reg = json.loads(KEY_REG.read_text())
    meta = next((m for m in reg["active"] if m["id"] == "cain42/evidence/2026-12"), None)
    if meta is None:
        return None
    p = ROOT / meta["private_path"]
    if not p.exists():
        return None
    raw = p.read_bytes()
    try:
        k = serialization.load_pem_private_key(raw, password=None)
    except Exception:
        k = ed25519.Ed25519PrivateKey.from_private_bytes(raw[:32])
    pub = k.public_key().public_bytes(serialization.Encoding.Raw,
                                      serialization.PublicFormat.Raw)
    if base64.b64encode(pub).decode() != meta["public_key_b64"]:
        raise SystemExit("private key does not match pinned public key")
    return meta, k


def main():
    results = json.loads((HERE / "RESULTS.json").read_text())
    TARGET.mkdir(parents=True, exist_ok=True)

    copies = {
        "KSR96_PREREGISTRATION.json": HERE / "PREREGISTRATION.json",
        "KSR96_RESULTS.json": HERE / "RESULTS.json",
        "KSR96_INVENTIONS.json": HERE / "INVENTIONS.json",
        "KSR96_REPORT.md": HERE / "KSR96_REPORT.md",
        "verify_ksr96_offline.py": HERE / "verify_ksr96_offline.py",
        "REPRODUCE.md": HERE / "REPRODUCE.md",
        "KSR96_NEGATIVE_RESULTS.md": HERE / "KSR96_NEGATIVE_RESULTS.md",
        "KSR96_LIMITATIONS.md": HERE / "KSR96_LIMITATIONS.md",
        "KSR96_ONE_PAGE.md": HERE / "KSR96_ONE_PAGE.md",
    }
    for dst, src in copies.items():
        shutil.copy2(src, TARGET / dst)
    (TARGET / "prereg_sha256.txt").write_text(sha(TARGET / "KSR96_PREREGISTRATION.json") + "\n")

    # cost ledger from the recorded run
    evals = sum(r["evals"] for arm in results["raw_runs"].values() for r in arm)
    ledger = {
        "schema": "cain43.ksr96.cost_ledger.v1",
        "campaign_id": "KSR-96",
        "model_calls": 0,
        "api_usd": 0.0,
        "cpu_seconds_reported": results["provenance"]["wall_seconds"],
        "host": results["provenance"]["host"],
        "python": results["provenance"]["python"],
        "seeds": len(results["provenance"]["seeds"]),
        "arms": len(results["raw_runs"]),
        "generations": results["provenance"]["generations"],
        "tasks_per_generation": results["provenance"]["tasks_per_generation"],
        "eval_budget_per_task": results["provenance"]["eval_budget_per_task"],
        "candidate_evaluations_total": evals,
        "heldout_tasks": 10 * 5 * len(results["provenance"]["seeds"]),
        "permutation_control_tasks": results["false_invention"]["n"],
        "note": "Deterministic CPU-only run; no model calls and no API spend.",
    }
    (TARGET / "KSR96_COST_LEDGER.json").write_text(json.dumps(ledger, indent=1) + "\n")

    index = {
        "schema": "cain43.ksr96.index.v1",
        "campaign_id": "KSR-96",
        "project": "CAIN-43 VISION",
        "title": "GAP-OP: diagnosis-conditioned primitive synthesis, governed inheritance, and a preregistered test of second-order compounding",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": results["status_line"],
        "external_reproduction": 0,
        "omega_seal": None,
        "omega_seal_note": "No OMEGA seal was requested or allocated. This bundle carries a local Ed25519 publication-integrity signature only.",
        "files": sorted([p.name for p in TARGET.iterdir() if p.is_file() and p.name not in SKIP]),
        "entry_points": {
            "report": "KSR96_REPORT.md",
            "results": "KSR96_RESULTS.json",
            "inventions": "KSR96_INVENTIONS.json",
            "verifier": "verify_ksr96_offline.py",
            "reproduce": "REPRODUCE.md",
        },
        "meaning": "Record integrity and arithmetic are verifiable. Scientific truth and independent reproduction are not established.",
    }
    (TARGET / "INDEX.json").write_text(json.dumps(index, indent=1) + "\n")

    # manifest over all non-skip files (including INDEX.json)
    names = sorted(p.name for p in TARGET.iterdir() if p.is_file() and p.name not in SKIP)
    entries = [(sha(TARGET / n), n) for n in names]
    (TARGET / "MANIFEST.sha256").write_text("".join(f"{h}  {n}\n" for h, n in entries))
    root = merkle([h for h, _ in sorted(entries, key=lambda x: x[1])])
    (TARGET / "MERKLE_ROOT.txt").write_text(root + "\n")

    # verify before signing
    proc = subprocess.run([sys.executable, "-I", str(TARGET / "verify_ksr96_offline.py"), str(TARGET)],
                          capture_output=True, text=True)
    print(proc.stdout[-800:])
    if proc.returncode != 0:
        raise SystemExit("bundle failed verification before signing")

    key = load_key()
    if key is None:
        seal = {
            "schema": "cain43.ksr96.integrity_seal.v1",
            "seal_type": "local-integrity",
            "omega_seal": None,
            "authorized_omega_seal": False,
            "merkle_root": root,
            "signed": False,
            "note": "No signing key available. Integrity is the manifest and Merkle root only.",
        }
        (TARGET / "KSR96_INTEGRITY_SEAL.json").write_text(json.dumps(seal, indent=1) + "\n")
    else:
        meta, k = key
        payload = {
            "domain": PAYLOAD_DOMAIN,
            "experiment_id": "KSR-96",
            "merkle_root": root,
            "index_sha256": sha(TARGET / "INDEX.json"),
        }
        sig = k.sign(canonical(payload))
        sigdoc = {
            "schema": "cain43.ksr96.signatures.v1",
            "algorithm": "Ed25519",
            "key_id": meta["id"],
            "signer": "FIRME AI CORPORATION (key holder)",
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "payload": payload,
            "signature_b64": base64.b64encode(sig).decode(),
            "means": "Publication integrity by the pinned evidence key. Not scientific truth. Not an independent signature. Not an OMEGA seal.",
        }
        (TARGET / "SIGNATURES.json").write_text(json.dumps(sigdoc, indent=1) + "\n")
        seal = {
            "schema": "cain43.ksr96.integrity_seal.v1",
            "seal_type": "local-integrity",
            "omega_seal": None,
            "authorized_omega_seal": False,
            "merkle_root": root,
            "index_sha256": payload["index_sha256"],
            "signed": True,
            "signature_file": "SIGNATURES.json",
            "key_id": meta["id"],
            "verdict": "INTEGRITY_ONLY",
            "note": "This is not an OMEGA seal. It records publication integrity at sealing time and nothing about scientific truth.",
            "created_at": sigdoc["created_at"],
        }
        (TARGET / "KSR96_INTEGRITY_SEAL.json").write_text(json.dumps(seal, indent=1) + "\n")

    # re-verify after adding skipped attestation files
    proc = subprocess.run([sys.executable, "-I", str(TARGET / "verify_ksr96_offline.py"), str(TARGET)],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit("bundle failed verification after signing")
    print(json.dumps({"bundle": str(TARGET.relative_to(ROOT)),
                      "merkle_root": root,
                      "files": len(entries),
                      "signed": key is not None,
                      "omega_seal": None}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
