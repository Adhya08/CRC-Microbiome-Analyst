"""Kaggle Run Ingest Utility for CRC Analyst.

Verifies SHA-256 hashes of returned Kaggle artifacts, extracts environments,
records provenance, and populates destination folders.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from crc_analyst.config import REPO_ROOT


def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def ingest_phase_outputs(phase_name: str, zip_path: Path | None = None) -> dict[str, Any]:
    print(f"=== Ingesting Kaggle Run Outputs for Phase: {phase_name} ===")
    run_dir = REPO_ROOT / "reports" / "kaggle_runs" / phase_name
    run_dir.mkdir(parents=True, exist_ok=True)

    if zip_path is None:
        cand_zip = run_dir / f"{phase_name}_outputs.zip"
        if cand_zip.exists():
            zip_path = cand_zip
        else:
            # Check if files already extracted
            cand_manifest = run_dir / "outputs_manifest.json"
            if not cand_manifest.exists():
                raise FileNotFoundError(
                    f"No output zip or manifest found for phase {phase_name} in {run_dir}. "
                    f"Please place {phase_name}_outputs.zip in {run_dir}"
                )

    if zip_path and zip_path.exists():
        print(f"Extracting output archive: {zip_path}")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(run_dir)

    manifest_path = run_dir / "outputs_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing outputs_manifest.json in {run_dir}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    files_meta = manifest.get("files", {})
    verified_files = []

    print("\n--- Verifying Cryptographic Hashes (SHA-256) ---")
    for rel_path, meta in files_meta.items():
        actual_path = run_dir / rel_path
        if not actual_path.exists():
            raise FileNotFoundError(f"Verification Failed: Missing artifact '{rel_path}'")
        actual_hash = compute_sha256(actual_path)
        expected_hash = meta["sha256"]
        if actual_hash != expected_hash:
            raise ValueError(
                f"SECURITY ABORT: Hash mismatch for '{rel_path}'!\n"
                f"Expected: {expected_hash}\n"
                f"Actual:   {actual_hash}"
            )
        verified_files.append(rel_path)
        print(f"  PASS: {rel_path} ({actual_hash[:16]}...)")

    # Ingest environment info
    env_path = run_dir / "kaggle_env.json"
    env_info = {}
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            env_info = json.load(f)
        print("\n--- Kaggle Environment Recorded ---")
        print(f"  Platform: {env_info.get('platform')}")
        libs = env_info.get("library_versions", {})
        print(f"  scikit-learn : {libs.get('sklearn')}")
        print(f"  numpy        : {libs.get('numpy')}")
        print(f"  pandas       : {libs.get('pandas')}")

        # Update candidate requirements-inference.txt
        if libs.get("sklearn") and libs.get("numpy") and libs.get("pandas"):
            inf_req = REPO_ROOT / "requirements-inference.txt"
            with open(inf_req, "w", encoding="utf-8") as f:
                f.write("# Pinned runtime inference dependencies recorded from Kaggle training run\n")
                f.write(f"numpy=={libs.get('numpy')}\n")
                f.write(f"pandas=={libs.get('pandas')}\n")
                f.write(f"scikit-learn=={libs.get('sklearn')}\n")
                if libs.get("pyarrow"):
                    f.write(f"pyarrow=={libs.get('pyarrow')}\n")
            print(f"  Updated: {inf_req}")

    # Phase-specific repository synchronization
    if phase_name in ("03", "03-K"):
        import shutil
        reports_dir = REPO_ROOT / "reports"
        configs_dir = REPO_ROOT / "configs"
        reports_dir.mkdir(parents=True, exist_ok=True)
        configs_dir.mkdir(parents=True, exist_ok=True)

        sync_map = {
            "split_manifest.csv": reports_dir / "split_manifest.csv",
            "split_diagnostics.csv": reports_dir / "split_diagnostics.csv",
            "split_diagnostics.md": reports_dir / "split_diagnostics.md",
            "near_duplicate_profiles.csv": reports_dir / "near_duplicate_profiles.csv",
            "test_lock.json": reports_dir / "test_lock.json",
            "evaluation.yaml": configs_dir / "evaluation.yaml",
            "evaluation_protocol.md": reports_dir / "evaluation_protocol.md",
            "preprocessing_design.md": reports_dir / "preprocessing_design.md",
        }
        print("\n--- Synchronizing Verified Phase 03 Artifacts into Repository ---")
        for src_name, dest_p in sync_map.items():
            src_p = run_dir / src_name
            if src_p.exists():
                shutil.copy2(src_p, dest_p)
                print(f"  Synced: {src_name} -> {dest_p.relative_to(REPO_ROOT)}")

    elif phase_name in ("04", "04-K"):
        import shutil
        dev_reports_dir = REPO_ROOT / "reports" / "dev"
        dev_models_dir = REPO_ROOT / "models" / "dev"
        dev_reports_dir.mkdir(parents=True, exist_ok=True)
        dev_models_dir.mkdir(parents=True, exist_ok=True)

        sync_map_04 = {
            "model_a_dev.joblib": dev_models_dir / "model_a_dev.joblib",
            "model_a_cv_metrics.csv": dev_reports_dir / "model_a_cv_metrics.csv",
            "model_a_config.json": dev_reports_dir / "model_a_config.json",
            "determinism_proof.json": dev_reports_dir / "model_a_determinism_proof.json",
            "test_model_a.log": dev_reports_dir / "test_model_a.log",
        }
        print("\n--- Synchronizing Verified Phase 04 Artifacts into Repository ---")
        for fname, dest_p in sync_map_04.items():
            # Check recursive locations in run_dir
            found_src = None
            for cand in run_dir.rglob(fname):
                if cand.is_file():
                    found_src = cand
                    break
            if found_src and found_src.exists():
                shutil.copy2(found_src, dest_p)
                print(f"  Synced: {fname} -> {dest_p.relative_to(REPO_ROOT)}")

    elif phase_name in ("06A", "06-K-A", "06a"):
        import shutil
        configs_dir = REPO_ROOT / "configs"
        reports_dir = REPO_ROOT / "reports"
        dev_models_dir = REPO_ROOT / "models" / "dev"
        dev_reports_dir = REPO_ROOT / "reports" / "dev"
        configs_dir.mkdir(parents=True, exist_ok=True)
        reports_dir.mkdir(parents=True, exist_ok=True)
        dev_models_dir.mkdir(parents=True, exist_ok=True)
        dev_reports_dir.mkdir(parents=True, exist_ok=True)

        sync_map_06a = {
            "final_model_lock.yaml": configs_dir / "final_model_lock.yaml",
            "final_lock_summary.md": reports_dir / "final_lock_summary.md",
            "final_model_pipeline.joblib": dev_models_dir / "final_model_pipeline.joblib",
            "determinism_proof.json": dev_reports_dir / "stage_a_determinism_proof.json",
            "test_calibration.log": dev_reports_dir / "test_calibration.log",
        }
        print("\n--- Synchronizing Verified Phase 06A Artifacts into Repository ---")
        for fname, dest_p in sync_map_06a.items():
            found_src = None
            for cand in run_dir.rglob(fname):
                if cand.is_file():
                    found_src = cand
                    break
            if found_src and found_src.exists():
                shutil.copy2(found_src, dest_p)
                print(f"  Synced: {fname} -> {dest_p.relative_to(REPO_ROOT)}")

    print(f"\nSUCCESS: Phase {phase_name} outputs verified ({len(verified_files)} files).")
    return {
        "phase": phase_name,
        "verified_files": verified_files,
        "env_info": env_info,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest and verify Kaggle run outputs.")
    parser.add_argument("--phase", required=True, help="Phase identifier (e.g. K00, 03, 04, 05, 06A, 06B).")
    parser.add_argument("--zip", default=None, help="Path to outputs zip archive.")
    args = parser.parse_args()

    zip_p = Path(args.zip) if args.zip else None
    try:
        ingest_phase_outputs(args.phase, zip_p)
    except (ValueError, FileNotFoundError, OSError) as e:
        print(f"ERROR: Ingestion failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
