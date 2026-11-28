"""Kaggle Runtime Environment & Execution Runner for CRC Analyst.

Provides environment capture (kaggle_env.json), input discovery and hash verification,
code package extraction to sys.path, and output manifest creation with SHA-256 verification.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any


def capture_environment(output_path: Path | None = None) -> dict[str, Any]:
    """Capture comprehensive system, library, CPU, and GPU environment telemetry."""
    # 1. Basic platform & python
    env_info: dict[str, Any] = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "system": platform.system(),
        "architecture": platform.architecture(),
        "cpu_count": os.cpu_count(),
        "working_directory": str(Path.cwd()),
    }

    # 2. Memory info if psutil is available
    try:
        import psutil

        mem = psutil.virtual_memory()
        env_info["memory_total_gb"] = round(mem.total / (1024**3), 2)
        env_info["memory_available_gb"] = round(mem.available / (1024**3), 2)
    except (ImportError, OSError):
        env_info["memory_total_gb"] = "unknown"

    # 3. GPU availability via nvidia-smi
    gpu_available = False
    gpu_name = None
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            gpu_available = True
            gpu_name = res.stdout.strip().replace("\n", "; ")
    except (subprocess.SubprocessError, OSError):
        pass

    env_info["gpu_available"] = gpu_available
    env_info["gpu_info"] = gpu_name

    # 4. Critical scientific library versions
    lib_versions: dict[str, str | None] = {}
    for lib in ["numpy", "scipy", "pandas", "sklearn", "pyarrow", "joblib", "xgboost", "lightgbm"]:
        try:
            mod = __import__(lib)
            lib_versions[lib] = getattr(mod, "__version__", "installed_unknown_version")
        except ImportError:
            lib_versions[lib] = None
        except (AttributeError, OSError, TypeError) as e:
            lib_versions[lib] = f"import_error: {e}"

    env_info["library_versions"] = lib_versions

    # 5. Pip freeze
    try:
        pip_res = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=False,
        )
        if pip_res.returncode == 0:
            env_info["pip_freeze"] = [line for line in pip_res.stdout.splitlines() if line.strip()]
    except (subprocess.SubprocessError, OSError):
        env_info["pip_freeze"] = []

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(env_info, f, indent=2)

    return env_info


def compute_file_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def discover_input_dataset(dataset_hint: str = "") -> Path:
    """Discover dataset directory under /kaggle/input or local fallback."""
    kaggle_input = Path("/kaggle/input")
    if kaggle_input.exists():
        if dataset_hint:
            direct = kaggle_input / dataset_hint
            if direct.exists():
                return direct
            # Search case-insensitively
            for child in kaggle_input.iterdir():
                if dataset_hint.lower() in child.name.lower():
                    return child

        # Return first child directory if available
        children = [c for c in kaggle_input.iterdir() if c.is_dir()]
        if children:
            return children[0]

    # Fallback to local project paths
    local_staging = Path("kaggle/dataset/staging")
    if local_staging.exists():
        return local_staging.resolve()

    return Path.cwd()


def verify_input_manifest(dataset_dir: Path) -> dict[str, bool]:
    """Verify all files against staging_manifest.json or *_manifest.json if present."""
    manifest_files = list(dataset_dir.glob("*manifest.json"))
    if not manifest_files:
        print(f"Notice: No manifest.json found in {dataset_dir}. Skipping input hash check.")
        return {}

    manifest_path = manifest_files[0]
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    file_dict = data.get("files", data)
    results = {}

    print(f"Verifying input files against manifest: {manifest_path.name}")
    for fname, meta in file_dict.items():
        if not isinstance(meta, dict) or "sha256" not in meta:
            continue
        expected_hash = meta["sha256"]
        target_file = dataset_dir / fname
        if not target_file.exists():
            raise FileNotFoundError(f"Input verification failed: missing file '{fname}' in {dataset_dir}")
        actual_hash = compute_file_sha256(target_file)
        if actual_hash != expected_hash:
            raise ValueError(
                f"Security Abort: Hash mismatch on '{fname}'! Expected: {expected_hash}, Actual: {actual_hash}"
            )
        results[fname] = True
        print(f"  PASS: {fname} (SHA-256 match)")

    return results


def setup_code_package(code_zip_or_dir: Path) -> Path:
    """Unzip code package if zip and add to sys.path."""
    if code_zip_or_dir.is_file() and code_zip_or_dir.suffix == ".zip":
        extract_dir = Path("/kaggle/working/code") if Path("/kaggle/working").exists() else Path("kaggle/working/code")
        extract_dir.mkdir(parents=True, exist_ok=True)
        print(f"Extracting code package {code_zip_or_dir} -> {extract_dir}")
        with zipfile.ZipFile(code_zip_or_dir, "r") as zf:
            zf.extractall(extract_dir)
        code_root = extract_dir
    else:
        code_root = code_zip_or_dir

    src_path = code_root / "src"
    target_path = str(src_path if src_path.exists() else code_root)
    if target_path not in sys.path:
        sys.path.insert(0, target_path)
        print(f"Added to sys.path: {target_path}")

    return code_root


def build_output_package(output_dir: Path, phase_name: str) -> tuple[Path, Path]:
    """Create outputs_manifest.json with SHA-256 for all outputs and package as zip."""
    manifest_records: dict[str, Any] = {}
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    files_to_pack: list[Path] = []
    for p in output_dir.rglob("*"):
        if p.is_file() and not p.name.endswith("_manifest.json") and not p.name.endswith(".zip"):
            files_to_pack.append(p)

    for p in files_to_pack:
        rel = p.relative_to(output_dir).as_posix()
        manifest_records[rel] = {
            "size_bytes": p.stat().st_size,
            "sha256": compute_file_sha256(p),
        }

    manifest_path = output_dir / "outputs_manifest.json"
    manifest_data = {
        "phase": phase_name,
        "created_at_utc": timestamp,
        "file_count": len(files_to_pack),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    zip_path = output_dir.parent / f"{phase_name}_outputs.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files_to_pack:
            zf.write(p, p.relative_to(output_dir).as_posix())
        zf.write(manifest_path, "outputs_manifest.json")

    print(f"Outputs packaged: {zip_path} ({zip_path.stat().st_size:,} bytes)")
    print(f"Manifest created: {manifest_path}")

    return zip_path, manifest_path


def run_smoke_test() -> None:
    """Execute Prompt K00 smoke test: verify environment, imports, StratifiedGroupKFold, and emit zip."""
    print("==================================================")
    print("CRC Analyst — Prompt K00 Kaggle Runtime Smoke Test")
    print("==================================================")

    # Base output dir
    base_out = (
        Path("/kaggle/working/outputs/K00") if Path("/kaggle/working").exists() else Path("reports/kaggle_runs/K00")
    )
    base_out.mkdir(parents=True, exist_ok=True)

    # 1. Capture environment
    env_json = base_out / "kaggle_env.json"
    env_info = capture_environment(env_json)
    print(f"Environment captured: Python {sys.version.split()[0]} on {platform.system()}")
    print(f"CPU count: {env_info.get('cpu_count')}, GPU: {env_info.get('gpu_info') or 'None'}")

    # 2. Critical scientific imports
    print("\nChecking scientific imports:")
    import numpy as np
    import pandas as pd
    import pyarrow as pa
    import scipy as sp

    print(f"  numpy   : {np.__version__}")
    print(f"  scipy   : {sp.__version__}")
    print(f"  pandas  : {pd.__version__}")
    print(f"  pyarrow : {pa.__version__}")

    import sklearn
    from sklearn.model_selection import StratifiedGroupKFold

    print(f"  sklearn : {sklearn.__version__}")
    sgkf = StratifiedGroupKFold(n_splits=5)
    assert sgkf is not None
    print("  StratifiedGroupKFold: Verified successfully!")

    # 3. Create a smoke test evidence file
    smoke_record = base_out / "smoke_test_result.json"
    with open(smoke_record, "w", encoding="utf-8") as f:
        json.dump(
            {
                "status": "SUCCESS",
                "phase": "K00",
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "sklearn_version": sklearn.__version__,
                "numpy_version": np.__version__,
                "scipy_version": sp.__version__,
                "stratified_group_kfold_verified": True,
            },
            f,
            indent=2,
        )

    # 4. Package smoke outputs
    zip_path, _m_path = build_output_package(base_out, "K00")
    print(f"\nSmoke test complete! Output archive: {zip_path}")
    print("==================================================")


def main() -> None:
    parser = argparse.ArgumentParser(description="Kaggle Runtime Runner for CRC Analyst.")
    parser.add_argument("command", choices=["smoke", "env", "verify-inputs"], help="Runtime command to execute.")
    parser.add_argument("--dataset-hint", default="", help="Hint string for finding dataset.")
    parser.add_argument("--out", default=None, help="Output file path for env dump.")
    args = parser.parse_args()

    if args.command == "smoke":
        run_smoke_test()
    elif args.command == "env":
        out_p = Path(args.out) if args.out else Path("kaggle_env.json")
        info = capture_environment(out_p)
        print(f"Environment written to {out_p}")
        print(json.dumps(info.get("library_versions"), indent=2))
    elif args.command == "verify-inputs":
        ds = discover_input_dataset(args.dataset_hint)
        verify_input_manifest(ds)


if __name__ == "__main__":
    main()
