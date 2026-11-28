"""Kaggle Runner Template for CRC Analyst.

This template script is embedded into Kaggle execution notebooks to standardize:
1. Environment capture (kaggle_env.json)
2. Input discovery and SHA-256 manifest verification
3. Code unzipping and sys.path injection
4. Phase execution
5. Output packaging with outputs_manifest.json (sha256 per file)
"""

import os
import sys
import json
import shutil
import zipfile
import hashlib
from pathlib import Path


def run_phase_pipeline(phase_name: str, code_dataset_hint: str, data_dataset_hint: str, execute_fn) -> None:
    print(f"=== CRC Analyst: Starting Phase {phase_name} on Kaggle ===")

    # 1. Setup working directories
    working_dir = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path.cwd() / "kaggle_local"
    code_dir = working_dir / "code"
    outputs_dir = working_dir / "outputs" / phase_name
    outputs_dir.mkdir(parents=True, exist_ok=True)

    # 2. Capture Environment
    print("\n--- 1. Capturing Environment Telemetry ---")
    kaggle_input = Path("/kaggle/input")
    
    # 3. Locate code package and unpack
    print("\n--- 2. Locating Code Package ---")
    code_zip = None
    if kaggle_input.exists():
        for p in kaggle_input.rglob("*.zip"):
            if "code" in p.name.lower():
                code_zip = p
                break
    
    if code_zip and code_zip.exists():
        print(f"Found code package: {code_zip}")
        code_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(code_zip, "r") as zf:
            zf.extractall(code_dir)
        sys.path.insert(0, str(code_dir / "src"))
    else:
        # Development / local fallback
        sys.path.insert(0, str(Path.cwd() / "src"))

    from crc_analyst.kaggle_runtime import capture_environment, compute_file_sha256, verify_input_manifest, build_output_package

    env_path = outputs_dir / "kaggle_env.json"
    env_info = capture_environment(env_path)
    print(f"Captured: Python {sys.version.split()[0]}, Platform: {env_info.get('platform')}")

    # 4. Locate and verify data package
    print("\n--- 3. Verifying Data Package Inputs ---")
    data_dir = None
    if kaggle_input.exists():
        for d in kaggle_input.iterdir():
            if data_dataset_hint.lower() in d.name.lower() or "microbiome" in d.name.lower() or "data" in d.name.lower():
                data_dir = d
                break
    
    if data_dir is None:
        data_dir = Path("kaggle/dataset/staging")

    if data_dir.exists():
        print(f"Discovered data directory: {data_dir}")
        verify_input_manifest(data_dir)
    else:
        print(f"WARNING: Data directory {data_dir} not found.")

    # 5. Execute Phase Logic
    print(f"\n--- 4. Executing Logic for Phase {phase_name} ---")
    execute_fn(data_dir=data_dir, outputs_dir=outputs_dir, env_info=env_info)

    # 6. Package Outputs
    print("\n--- 5. Packaging Outputs & Computing Hashes ---")
    zip_path, manifest_path = build_output_package(outputs_dir, phase_name)
    print(f"SUCCESS: Phase {phase_name} completed cleanly. Download: {zip_path}")
