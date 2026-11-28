"""Kaggle Packaging Utility for CRC Analyst.

Creates strictly verified, reproducible zip packages and SHA-256 manifests
for remote execution on Kaggle while strictly preventing data leakage, test-set
peeking, or secret inclusion.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

# Ensure src is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pyarrow.parquet as pq

from crc_analyst.config import REPO_ROOT, get_paths_config, resolve_path

FORBIDDEN_PATTERNS = [
    ".env",
    "data/raw",
    "kaggle.json",
    ".pem",
    ".key",
    ".cert",
]

IGNORED_PATTERNS = [
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".ipynb_checkpoints",
]


def get_git_commit() -> str | None:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except (subprocess.SubprocessError, OSError):
        pass
    return None


def compute_sha256(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()


def check_forbidden(rel_path: str) -> None:
    path_lower = rel_path.lower().replace("\\", "/")
    for pat in FORBIDDEN_PATTERNS:
        if pat in path_lower:
            raise ValueError(f"Security Violation: Forbidden path pattern '{pat}' detected in '{rel_path}'")


def is_ignored(rel_path: str) -> bool:
    path_lower = rel_path.lower().replace("\\", "/")
    return any(pat in path_lower for pat in IGNORED_PATTERNS)


def package_code(output_dir: Path) -> tuple[Path, Path]:
    pkg_name = "crc_analyst_code"
    zip_path = output_dir / f"{pkg_name}.zip"
    manifest_path = output_dir / f"{pkg_name}_manifest.json"

    included_roots = ["src", "configs", "scripts", "tests"]
    single_files = [
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "reports/split_manifest.csv",
        "reports/test_lock.json",
        "reports/near_duplicate_profiles.csv",
    ]

    files_to_pack: list[tuple[Path, str]] = []

    for root_name in included_roots:
        root_dir = REPO_ROOT / root_name
        if root_dir.exists():
            for p in root_dir.rglob("*"):
                if p.is_file():
                    rel = p.relative_to(REPO_ROOT).as_posix()
                    if is_ignored(rel):
                        continue
                    check_forbidden(rel)
                    files_to_pack.append((p, rel))

    for fname in single_files:
        fpath = REPO_ROOT / fname
        if fpath.exists() and fpath.is_file():
            rel = fname
            if is_ignored(rel):
                continue
            check_forbidden(rel)
            files_to_pack.append((fpath, rel))

    manifest_records: dict[str, Any] = {}
    git_commit = get_git_commit()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fpath, arcname in files_to_pack:
            content = fpath.read_bytes()
            zf.writestr(arcname, content)
            manifest_records[arcname] = {
                "size_bytes": len(content),
                "sha256": compute_sha256(content),
            }

    manifest_data = {
        "package_type": "code",
        "created_at_utc": timestamp,
        "git_commit": git_commit,
        "zip_sha256": compute_sha256(zip_path.read_bytes()),
        "file_count": len(files_to_pack),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return zip_path, manifest_path


def package_full_processed(output_dir: Path) -> tuple[Path, Path]:
    pkg_name = "crc_analyst_data_full"
    zip_path = output_dir / f"{pkg_name}.zip"
    manifest_path = output_dir / f"{pkg_name}_manifest.json"

    cfg = get_paths_config()
    proc_dir = resolve_path(cfg["processed_data"]["dir"])

    target_files = [
        (proc_dir / "analysis_matrix.parquet", "analysis_matrix.parquet"),
        (proc_dir / "sample_metadata.csv", "sample_metadata.csv"),
        (proc_dir / "feature_annotations.csv", "feature_annotations.csv"),
        (REPO_ROOT / "data" / "raw_manifest" / "checksums.json", "raw_checksums.json"),
    ]

    manifest_records: dict[str, Any] = {}
    git_commit = get_git_commit()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fpath, arcname in target_files:
            if not fpath.exists():
                raise FileNotFoundError(f"Missing required processed file: {fpath}")
            check_forbidden(arcname)
            content = fpath.read_bytes()
            zf.writestr(arcname, content)
            manifest_records[arcname] = {
                "size_bytes": len(content),
                "sha256": compute_sha256(content),
            }

    manifest_data = {
        "package_type": "full-processed",
        "intended_use": "Prompt 03-K split generation ONLY",
        "created_at_utc": timestamp,
        "git_commit": git_commit,
        "zip_sha256": compute_sha256(zip_path.read_bytes()),
        "file_count": len(target_files),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return zip_path, manifest_path


def package_dev_data(output_dir: Path, split_manifest_path: Path | None = None) -> tuple[Path, Path]:
    pkg_name = "crc_analyst_data_dev"
    zip_path = output_dir / f"{pkg_name}.zip"
    manifest_path = output_dir / f"{pkg_name}_manifest.json"

    if split_manifest_path is None:
        cand1 = REPO_ROOT / "reports" / "split_manifest.csv"
        cand2 = REPO_ROOT / "reports" / "splits" / "split_manifest.csv"
        if cand1.exists():
            split_manifest_path = cand1
        elif cand2.exists():
            split_manifest_path = cand2
        else:
            raise FileNotFoundError(
                "Cannot build 'dev-data' package: split manifest not found. "
                "Prompt 03-K must generate reports/split_manifest.csv first."
            )

    # 1. Read split manifest to find test sample IDs
    with open(split_manifest_path, "r", encoding="utf-8") as f:
        split_rows = list(csv.DictReader(f))

    test_ids: set[str] = set()
    dev_ids: set[str] = set()
    dev_split_rows: list[dict[str, str]] = []

    for r in split_rows:
        sample_id = r.get("sample_id") or r.get("sample") or ""
        split_name = (r.get("partition") or r.get("split") or "").lower()
        if split_name == "test":
            test_ids.add(sample_id)
            # Blank out class/target for test rows in split manifest
            blanked = dict(r)
            for k in ["class", "target", "target_binary", "study_condition"]:
                if k in blanked:
                    blanked[k] = ""
            dev_split_rows.append(blanked)
        else:
            dev_ids.add(sample_id)
            dev_split_rows.append(r)

    if not test_ids:
        raise ValueError("Split manifest contains 0 test rows. Refusing to build dev-data without valid partition.")

    cfg = get_paths_config()
    proc_dir = resolve_path(cfg["processed_data"]["dir"])

    # 2. Filter metadata
    meta_path = proc_dir / "sample_metadata.csv"
    with open(meta_path, "r", encoding="utf-8") as f:
        all_meta = list(csv.DictReader(f))

    dev_meta = [r for r in all_meta if (r.get("sample") or r.get("sample_id")) not in test_ids]

    # Verify no test ID in dev_meta
    for r in dev_meta:
        sid = r.get("sample") or r.get("sample_id")
        assert sid not in test_ids, f"Leakage detected: test ID {sid} in dev_meta"

    # Serialize dev metadata to memory
    import io

    meta_buf = io.StringIO()
    writer = csv.DictWriter(meta_buf, fieldnames=list(all_meta[0].keys()))
    writer.writeheader()
    writer.writerows(dev_meta)
    dev_meta_bytes = meta_buf.getvalue().encode("utf-8")

    # Serialize dev split manifest to memory
    split_buf = io.StringIO()
    writer_split = csv.DictWriter(split_buf, fieldnames=list(split_rows[0].keys()))
    writer_split.writeheader()
    writer_split.writerows(dev_split_rows)
    dev_split_bytes = split_buf.getvalue().encode("utf-8")

    # 3. Filter Parquet matrix
    matrix_path = proc_dir / "analysis_matrix.parquet"
    table = pq.read_table(matrix_path)
    sample_col = table.column("sample_id").to_pylist()
    dev_mask = [s not in test_ids for s in sample_col]
    dev_table = table.filter(dev_mask)

    # Verify 0 test IDs in dev_table
    filtered_samples = set(dev_table.column("sample_id").to_pylist())
    leaked = filtered_samples.intersection(test_ids)
    if leaked:
        raise ValueError(f"Critical Leakage: {len(leaked)} test samples leaked into dev matrix!")

    table_buf = io.BytesIO()
    pq.write_table(dev_table, table_buf, compression="snappy")
    dev_matrix_bytes = table_buf.getvalue()

    # 4. Feature annotations & raw checksums
    annot_bytes = (proc_dir / "feature_annotations.csv").read_bytes()
    raw_chk_bytes = (REPO_ROOT / "data" / "raw_manifest" / "checksums.json").read_bytes()

    target_contents = [
        ("analysis_matrix.parquet", dev_matrix_bytes),
        ("sample_metadata.csv", dev_meta_bytes),
        ("feature_annotations.csv", annot_bytes),
        ("split_manifest.csv", dev_split_bytes),
        ("raw_checksums.json", raw_chk_bytes),
    ]

    manifest_records: dict[str, Any] = {}
    git_commit = get_git_commit()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arcname, content in target_contents:
            zf.writestr(arcname, content)
            manifest_records[arcname] = {
                "size_bytes": len(content),
                "sha256": compute_sha256(content),
            }

    manifest_data = {
        "package_type": "dev-data",
        "intended_use": "Phases 04–06 Stage A development (Zero Test Rows)",
        "test_samples_purged_count": len(test_ids),
        "dev_samples_retained_count": len(dev_meta),
        "created_at_utc": timestamp,
        "git_commit": git_commit,
        "zip_sha256": compute_sha256(zip_path.read_bytes()),
        "file_count": len(target_contents),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    # 5. Immediate Post-Build Verification of zip contents
    with zipfile.ZipFile(zip_path, "r") as zf:
        verified_meta_csv = zf.read("sample_metadata.csv").decode("utf-8")
        reader = csv.DictReader(io.StringIO(verified_meta_csv))
        for row in reader:
            sid = row.get("sample") or row.get("sample_id")
            if sid in test_ids:
                raise RuntimeError(f"Post-build assertion failed: test ID '{sid}' found in {zip_path.name}")

        verified_table = pq.read_table(io.BytesIO(zf.read("analysis_matrix.parquet")))
        v_samples = set(verified_table.column("sample_id").to_pylist())
        if v_samples.intersection(test_ids):
            raise RuntimeError(f"Post-build assertion failed: test IDs found in {zip_path.name} parquet matrix")

    return zip_path, manifest_path


def package_test_only(output_dir: Path, confirm_flag: bool = False) -> tuple[Path, Path]:
    if not confirm_flag:
        raise PermissionError(
            "REFUSAL: package_test_only requires explicit '--i-confirm-final-test' flag. "
            "Prompt 06 Stage B authorization required."
        )

    lock_summary = REPO_ROOT / "reports" / "final_lock_summary.md"
    lock_yaml = REPO_ROOT / "configs" / "final_model_lock.yaml"
    if not lock_summary.exists() or not lock_yaml.exists():
        raise FileNotFoundError(
            "REFUSAL: Cannot build 'test-only' package. Stage A lock artifacts are missing: "
            f"Expected {lock_summary} and {lock_yaml}."
        )

    pkg_name = "crc_analyst_data_test_only"
    zip_path = output_dir / f"{pkg_name}.zip"
    manifest_path = output_dir / f"{pkg_name}_manifest.json"

    cand1 = REPO_ROOT / "reports" / "split_manifest.csv"
    cand2 = REPO_ROOT / "reports" / "splits" / "split_manifest.csv"
    split_manifest_path = cand1 if cand1.exists() else cand2
    if not split_manifest_path.exists():
        raise FileNotFoundError("Split manifest missing.")

    with open(split_manifest_path, "r", encoding="utf-8") as f:
        split_rows = list(csv.DictReader(f))

    test_ids = {
        (r.get("sample_id") or r.get("sample"))
        for r in split_rows
        if (r.get("partition") or r.get("split") or "").lower() == "test"
    }
    if not test_ids:
        raise ValueError("Zero test rows in split manifest.")

    cfg = get_paths_config()
    proc_dir = resolve_path(cfg["processed_data"]["dir"])

    meta_path = proc_dir / "sample_metadata.csv"
    with open(meta_path, "r", encoding="utf-8") as f:
        all_meta = list(csv.DictReader(f))
    test_meta = [r for r in all_meta if (r.get("sample") or r.get("sample_id")) in test_ids]

    import io

    meta_buf = io.StringIO()
    writer = csv.DictWriter(meta_buf, fieldnames=list(all_meta[0].keys()))
    writer.writeheader()
    writer.writerows(test_meta)

    matrix_path = proc_dir / "analysis_matrix.parquet"
    table = pq.read_table(matrix_path)
    sample_col = table.column("sample_id").to_pylist()
    test_mask = [s in test_ids for s in sample_col]
    test_table = table.filter(test_mask)

    table_buf = io.BytesIO()
    pq.write_table(test_table, table_buf, compression="snappy")

    target_contents = [
        ("test_analysis_matrix.parquet", table_buf.getvalue()),
        ("test_sample_metadata.csv", meta_buf.getvalue().encode("utf-8")),
        ("split_manifest.csv", split_manifest_path.read_bytes()),
    ]

    manifest_records: dict[str, Any] = {}
    git_commit = get_git_commit()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arcname, content in target_contents:
            zf.writestr(arcname, content)
            manifest_records[arcname] = {
                "size_bytes": len(content),
                "sha256": compute_sha256(content),
            }

    manifest_data = {
        "package_type": "test-only",
        "intended_use": "Prompt 06 Stage B Final Evaluation ONLY",
        "test_sample_count": len(test_ids),
        "created_at_utc": timestamp,
        "git_commit": git_commit,
        "zip_sha256": compute_sha256(zip_path.read_bytes()),
        "file_count": len(target_contents),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return zip_path, manifest_path


def package_artifacts(output_dir: Path, file_paths: list[str]) -> tuple[Path, Path]:
    pkg_name = "crc_analyst_artifacts"
    zip_path = output_dir / f"{pkg_name}.zip"
    manifest_path = output_dir / f"{pkg_name}_manifest.json"

    manifest_records: dict[str, Any] = {}
    git_commit = get_git_commit()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p_str in file_paths:
            p = REPO_ROOT / p_str if not Path(p_str).is_absolute() else Path(p_str)
            if not p.exists() or not p.is_file():
                raise FileNotFoundError(f"Artifact file not found: {p_str}")
            arcname = p.name
            check_forbidden(arcname)
            content = p.read_bytes()
            zf.writestr(arcname, content)
            manifest_records[arcname] = {
                "size_bytes": len(content),
                "sha256": compute_sha256(content),
            }

    manifest_data = {
        "package_type": "artifacts",
        "created_at_utc": timestamp,
        "git_commit": git_commit,
        "zip_sha256": compute_sha256(zip_path.read_bytes()),
        "file_count": len(file_paths),
        "files": manifest_records,
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return zip_path, manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Create reproducible packages for Kaggle execution.")
    parser.add_argument(
        "--mode",
        choices=["code", "full-processed", "dev-data", "test-only", "artifacts"],
        required=True,
        help="Packaging mode.",
    )
    parser.add_argument(
        "--outdir",
        default=str(REPO_ROOT / "kaggle" / "packages"),
        help="Output directory for zip packages.",
    )
    parser.add_argument(
        "--i-confirm-final-test",
        action="store_true",
        dest="confirm_final_test",
        help="Required confirmation for 'test-only' mode (Prompt 06 Stage B only).",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        default=[],
        help="Explicit file paths for 'artifacts' mode.",
    )
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"Creating Kaggle package: mode='{args.mode}' -> {outdir}")

    if args.mode == "code":
        zpath, mpath = package_code(outdir)
    elif args.mode == "full-processed":
        zpath, mpath = package_full_processed(outdir)
    elif args.mode == "dev-data":
        zpath, mpath = package_dev_data(outdir)
    elif args.mode == "test-only":
        zpath, mpath = package_test_only(outdir, confirm_flag=args.confirm_final_test)
    elif args.mode == "artifacts":
        if not args.files:
            print("ERROR: --files argument required for 'artifacts' mode.")
            sys.exit(1)
        zpath, mpath = package_artifacts(outdir, args.files)

    print(f"Package created: {zpath} ({zpath.stat().st_size:,} bytes)")
    print(f"Manifest written: {mpath}")
    with open(mpath, "r", encoding="utf-8") as f:
        meta = json.load(f)
    print(f"SHA-256: {meta.get('zip_sha256')}")


if __name__ == "__main__":
    main()
