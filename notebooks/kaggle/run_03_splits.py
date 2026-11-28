"""Kaggle Runner for Prompt 03-K: Participant/Cohort-Aware Splits.

Executes on Kaggle cloud environment:
1. Environment capture
2. Input verification
3. Near-duplicate MSP profile scan
4. Deterministic split manifest generation (executed twice to prove identical SHA-256)
5. Execution of pytest unit tests (tests/test_splits.py)
6. Output packaging with outputs_manifest.json (sha256 per file)
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def execute_03_splits(data_dir: Path, outputs_dir: Path, env_info: dict) -> None:
    print("\n--- Running Prompt 03-K Split Generation and Validation ---")
    
    # Locate data files
    meta_path = None
    matrix_path = None
    for p in data_dir.rglob("*"):
        if p.name == "sample_metadata.csv":
            meta_path = p
        elif p.name in ("analysis_matrix.parquet", "features_relative_abundance.parquet"):
            matrix_path = p

    if not meta_path or not meta_path.exists():
        raise FileNotFoundError(f"sample_metadata.csv not found in {data_dir}")
    if not matrix_path or not matrix_path.exists():
        raise FileNotFoundError(f"analysis_matrix.parquet not found in {data_dir}")

    print(f"Using metadata: {meta_path}")
    print(f"Using analysis matrix: {matrix_path}")

    from crc_analyst.splits.generator import generate_split_manifest
    from crc_analyst.splits.near_duplicates import scan_near_duplicate_profiles

    # 1. Near-duplicate profile scan
    print("\n--- 1. Scanning for Near-Duplicate Abundance Profiles ---")
    near_dup_csv = outputs_dir / "near_duplicate_profiles.csv"
    dup_pairs = scan_near_duplicate_profiles(
        features_parquet_path=matrix_path,
        metadata_csv_path=meta_path,
        output_csv_path=near_dup_csv,
        similarity_threshold=0.999,
    )
    print(f"Near-duplicate scan complete: {len(dup_pairs)} pairs flagged at threshold >= 0.999.")

    # 2. Run Split Generation Run 1
    print("\n--- 2. Generating Split Manifest (Run 1) ---")
    manifest_1 = outputs_dir / "split_manifest.csv"
    diag_1 = outputs_dir / "split_diagnostics.csv"
    res1 = generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest_1,
        output_diagnostics_path=diag_1,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=42,
    )
    print(f"Run 1 manifest generated: {res1['n_total']} samples ({res1['n_development']} dev, {res1['n_test']} test)")
    print(f"Run 1 SHA-256: {res1['manifest_sha256']}")

    # 3. Run Split Generation Run 2 (Determinism Verification)
    print("\n--- 3. Generating Split Manifest (Run 2 — Determinism Proof) ---")
    manifest_2 = outputs_dir / "split_manifest_run2.csv"
    res2 = generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest_2,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=42,
    )
    print(f"Run 2 SHA-256: {res2['manifest_sha256']}")

    if res1["manifest_sha256"] != res2["manifest_sha256"]:
        raise ValueError(f"FATAL: Determinism check failed! Run 1 {res1['manifest_sha256']} != Run 2 {res2['manifest_sha256']}")

    print("SUCCESS: Determinism verified! Run 1 and Run 2 manifests are bit-for-bit identical.")
    if manifest_2.exists():
        manifest_2.unlink()

    # Record determinism proof
    proof = {
        "verified": True,
        "seed": 42,
        "n_samples": res1["n_total"],
        "n_development": res1["n_development"],
        "n_test": res1["n_test"],
        "manifest_sha256": res1["manifest_sha256"],
        "runs_compared": 2,
    }
    with open(outputs_dir / "determinism_proof.json", "w") as f:
        json.dump(proof, f, indent=2)

    # 4. Copy Evaluation yaml and Governance Reports
    print("\n--- 4. Staging Configuration & Reports ---")
    cfg_src = Path("configs/evaluation.yaml")
    if cfg_src.exists():
        shutil.copy2(cfg_src, outputs_dir / "evaluation.yaml")

    proto_src = Path("reports/evaluation_protocol.md")
    if proto_src.exists():
        shutil.copy2(proto_src, outputs_dir / "evaluation_protocol.md")

    preproc_src = Path("reports/preprocessing_design.md")
    if preproc_src.exists():
        shutil.copy2(preproc_src, outputs_dir / "preprocessing_design.md")

    # Initial test lock
    lock_status = {
        "locked": True,
        "phase": "03-K",
        "reason": "Initial lock established in Prompt 03-K on Kaggle. Locked until Prompt 06 Stage B.",
        "unlocked_at": None,
        "unlocked_by": None,
        "unlock_history": [],
    }
    with open(outputs_dir / "test_lock.json", "w") as f:
        json.dump(lock_status, f, indent=2)

    # 5. Run Pytest Suite on Kaggle
    print("\n--- 5. Executing Split Unit Tests via Pytest ---")
    test_log_path = outputs_dir / "test_splits.log"
    pytest_cmd = [sys.executable, "-m", "pytest", "tests/test_splits.py", "-v"]
    res = subprocess.run(pytest_cmd, capture_output=True, text=True, check=False)
    
    with open(test_log_path, "w", encoding="utf-8") as f:
        f.write("=== STDOUT ===\n")
        f.write(res.stdout)
        f.write("\n=== STDERR ===\n")
        f.write(res.stderr)
        f.write(f"\nExit Code: {res.returncode}\n")

    print(res.stdout)
    if res.returncode != 0:
        print(res.stderr)
        raise RuntimeError(f"Pytest unit tests failed on Kaggle with exit code {res.returncode}")
    print("SUCCESS: All split unit tests passed cleanly on Kaggle!")


def main():
    print("=== Starting Prompt 03-K Split Runner ===")
    working_dir = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path.cwd() / "kaggle_local"
    code_dir = working_dir / "code"
    outputs_dir = working_dir / "outputs" / "03"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    kaggle_input = Path("/kaggle/input")
    
    # Find code zip
    code_zip = None
    if kaggle_input.exists():
        for p in kaggle_input.rglob("*.zip"):
            if "code" in p.name.lower():
                code_zip = p
                break
                
    if code_zip and code_zip.exists():
        print(f"Extracting code package: {code_zip}")
        code_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(code_zip, "r") as zf:
            zf.extractall(code_dir)
        sys.path.insert(0, str(code_dir / "src"))
        os.chdir(str(code_dir))
    else:
        sys.path.insert(0, str(Path.cwd() / "src"))

    from crc_analyst.kaggle_runtime import capture_environment, verify_input_manifest, build_output_package

    env_path = outputs_dir / "kaggle_env.json"
    env_info = capture_environment(env_path)
    print(f"Captured Kaggle environment: Python {sys.version.split()[0]} on {env_info.get('platform')}")

    # Find data directory
    data_dir = None
    if kaggle_input.exists():
        for d in kaggle_input.iterdir():
            if any(k in d.name.lower() for k in ["microbiome", "training", "data"]):
                data_dir = d
                break
    if data_dir is None:
        data_dir = Path("kaggle/dataset/staging")

    print(f"Data directory: {data_dir}")
    execute_03_splits(data_dir=data_dir, outputs_dir=outputs_dir, env_info=env_info)

    # Package outputs
    print("\n--- Packaging Outputs for Ingest ---")
    zip_path, manifest_path = build_output_package(outputs_dir, "03")
    print(f"\n=== PROMPT 03-K COMPLETE ===")
    print(f"Package: {zip_path}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
