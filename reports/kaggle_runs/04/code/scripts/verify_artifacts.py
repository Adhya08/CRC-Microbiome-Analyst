"""Verify SHA-256 cryptographic hashes of downloaded model artifacts against manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from crc_analyst.config import REPO_ROOT, get_paths_config, resolve_path


def verify_artifacts(manifest_path: Path | None = None) -> bool:
    cfg = get_paths_config()
    models_dir = resolve_path(cfg["models"]["dev_dir"])
    evidence_dir = resolve_path(cfg["reports"]["evidence_dir"])

    if manifest_path is None:
        # Check possible locations
        candidates = [
            evidence_dir / "training_manifest.json",
            models_dir / "training_manifest.json",
            REPO_ROOT / "kaggle" / "downloaded_output" / "training_manifest.json",
            REPO_ROOT / "kaggle" / "downloaded_output" / "artifacts" / "training_manifest.json",
        ]
        for c in candidates:
            if c.exists():
                manifest_path = c
                break

    if manifest_path is None or not manifest_path.exists():
        print("ERROR: training_manifest.json not found in local artifact paths.")
        return False

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    print("==================================================")
    print("CRC Analyst — Artifact Cryptographic Verification")
    print(f"Manifest: {manifest_path}")
    print("==================================================")

    all_valid = True
    manifest_dir = manifest_path.parent

    for filename, info in manifest.items():
        expected_sha = info["sha256"]
        expected_size = info["size_bytes"]

        # Search for file in evidence_dir, models_dir, or manifest_dir
        file_path = None
        for d in [evidence_dir, models_dir, manifest_dir]:
            if (d / filename).exists():
                file_path = d / filename
                break

        if file_path is None:
            print(f"FAIL: {filename} missing from local directories.")
            all_valid = False
            continue

        actual_size = file_path.stat().st_size
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        actual_sha = h.hexdigest()

        if actual_sha == expected_sha and actual_size == expected_size:
            print(f"PASS: {filename} (SHA-256 matched: {actual_sha[:12]}...)")
        else:
            print(f"FAIL: {filename} checksum mismatch!")
            print(f"  Expected: {expected_sha} ({expected_size} bytes)")
            print(f"  Actual:   {actual_sha} ({actual_size} bytes)")
            all_valid = False

    print("==================================================")
    if all_valid:
        print("OVERALL RESULT: ALL ARTIFACT CHECKSUMS VERIFIED SUCCESSFULLY!")
    else:
        print("OVERALL RESULT: ONE OR MORE ARTIFACT CHECKSUMS FAILED!")
    print("==================================================")

    return all_valid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify downloaded artifact hashes.")
    parser.add_argument("--manifest", type=str, default=None, help="Path to training_manifest.json")
    args = parser.parse_args()
    m_p = Path(args.manifest) if args.manifest else None
    valid = verify_artifacts(m_p)
    sys.exit(0 if valid else 1)
