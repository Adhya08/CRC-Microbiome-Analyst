#!/usr/bin/env python
"""Environment and reproducibility check script for CRC Analyst.

Verifies:
1. Python version >= 3.10
2. Essential scientific and ML library imports
3. Config loading via crc_analyst.config
4. Raw data files existence and SHA-256 checksums matching manifest
Exits with code 0 on success, non-zero on failure.
"""

import hashlib
import json
import sys
from pathlib import Path


def main() -> int:
    print("=" * 60)
    print("CRC Analyst — Environment and Reproducibility Verification")
    print("=" * 60)

    # 1. Python Version Check
    py_ver = sys.version_info
    print(f"Python Runtime: {sys.version.split()[0]} ({sys.executable})")
    if py_ver.major < 3 or (py_ver.major == 3 and py_ver.minor < 10):
        print("FAIL: Python version must be >= 3.10")
        return 1
    print("PASS: Python version >= 3.10")

    # 2. Package Imports and Version Checks
    packages = [
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("scipy", "scipy"),
        ("scikit-learn", "sklearn"),
        ("matplotlib", "matplotlib"),
        ("openpyxl", "openpyxl"),
        ("pyarrow", "pyarrow"),
        ("streamlit", "streamlit"),
        ("pyyaml", "yaml"),
        ("pytest", "pytest"),
        ("ruff", "ruff"),
    ]

    print("\n--- Package Verification ---")
    all_packages_ok = True
    for display_name, mod_name in packages:
        try:
            mod = __import__(mod_name)
            ver = getattr(mod, "__version__", "installed")
            print(f"PASS: {display_name} == {ver}")
        except (ImportError, OSError) as e:
            print(f"FAIL: Could not import {display_name} ({e})")
            all_packages_ok = False

    if not all_packages_ok:
        print("\nFAIL: One or more required packages are missing.")
        return 2

    # 3. Config Loading Check
    print("\n--- Configuration & Path Verification ---")
    repo_root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(repo_root / "src"))

    try:
        from crc_analyst.config import GLOBAL_SEED, get_paths_config
        get_paths_config()
        print(f"PASS: Config loaded successfully from configs/paths.yaml (SEED={GLOBAL_SEED})")
    except (FileNotFoundError, OSError, ValueError) as e:
        print(f"FAIL: Could not load configuration via crc_analyst.config: {e}")
        return 3

    # 4. Raw Data Files & Checksums Verification
    print("\n--- Raw Data Files & SHA-256 Checksum Verification ---")
    manifest_path = repo_root / "data" / "raw_manifest" / "checksums.json"
    if not manifest_path.exists():
        print(f"FAIL: Checksum manifest not found at {manifest_path}")
        return 4

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    files_ok = True
    for item in manifest.get("files", []):
        rel_path = item["relative_path"]
        expected_hash = item["sha256"]
        expected_size = item["size_bytes"]
        full_path = repo_root / rel_path

        if not full_path.exists():
            print(f"FAIL: Missing raw file: {rel_path}")
            files_ok = False
            continue

        actual_size = full_path.stat().st_size
        if actual_size != expected_size:
            print(f"FAIL: Size mismatch for {rel_path}: expected {expected_size}, got {actual_size}")
            files_ok = False
            continue

        # Compute SHA-256
        hasher = hashlib.sha256()
        with open(full_path, "rb") as fp:
            for chunk in iter(lambda: fp.read(65536), b""):
                hasher.update(chunk)
        actual_hash = hasher.hexdigest().lower()

        if actual_hash != expected_hash.lower():
            print(f"FAIL: Checksum mismatch for {rel_path}!")
            print(f"  Expected: {expected_hash}")
            print(f"  Got:      {actual_hash}")
            files_ok = False
        else:
            print(f"PASS: {item['filename']} verified ({actual_size:,} bytes, SHA-256: {actual_hash[:12]}...)")

    if not files_ok:
        print("\nFAIL: One or more raw data files failed checksum verification.")
        return 5

    print("\n============================================================")
    print("ALL ENVIRONMENT AND REPRODUCIBILITY CHECKS PASSED (EXIT 0)")
    print("============================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
