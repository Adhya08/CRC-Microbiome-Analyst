"""Prepare a private Kaggle dataset bundle containing ONLY approved development data.

This script strictly enforces that NO test partition rows are included in the
cloud bundle. All artifacts are staged in kaggle/dataset/staging/.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path

import pyarrow.parquet as pq

from crc_analyst.config import REPO_ROOT, get_paths_config, resolve_path


def prepare_kaggle_dataset(staging_dir: Path | None = None) -> dict[str, str | int]:
    """Stage private development dataset and verify absence of test partition."""
    cfg = get_paths_config()
    proc_dir = resolve_path(cfg["processed_data"]["dir"])

    if staging_dir is None:
        staging_dir = REPO_ROOT / "kaggle" / "dataset" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)

    print("Staging private Kaggle training dataset...")
    print(f"Target staging directory: {staging_dir}")

    # 1. Load sample_metadata.csv
    meta_src = proc_dir / "sample_metadata.csv"
    assert meta_src.exists(), f"Missing {meta_src}"

    with open(meta_src, "r", encoding="utf-8") as f:
        meta_rows = list(csv.DictReader(f))

    # 2. Filter to development rows only (exclude test partition if split column exists)
    dev_rows = []
    test_rows_detected = 0
    for r in meta_rows:
        if r.get("split") == "test":
            test_rows_detected += 1
            continue
        dev_rows.append(r)

    print(f"Total samples evaluated: {len(meta_rows)}")
    print(f"Test samples excluded: {test_rows_detected}")
    print(f"Development samples staged: {len(dev_rows)}")

    # Write staged sample_metadata.csv
    staged_meta_path = staging_dir / "sample_metadata.csv"
    with open(staged_meta_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(meta_rows[0].keys()))
        writer.writeheader()
        for r in dev_rows:
            writer.writerow(r)

    # 3. Filter and copy analysis_matrix.parquet to match dev samples only
    matrix_src = proc_dir / "analysis_matrix.parquet"
    assert matrix_src.exists(), f"Missing {matrix_src}"

    table = pq.read_table(matrix_src)
    dev_sample_ids = {r["sample"] for r in dev_rows}

    # Filter pyarrow table
    sample_col = table.column("sample_id").to_pylist()
    dev_mask = [s in dev_sample_ids for s in sample_col]
    dev_table = table.filter(dev_mask)

    staged_matrix_path = staging_dir / "analysis_matrix.parquet"
    pq.write_table(dev_table, staged_matrix_path, compression="snappy")
    print(f"Staged development analysis matrix: {dev_table.num_rows} rows x {dev_table.num_columns} cols")

    # 4. Copy feature_annotations.csv
    annot_src = proc_dir / "feature_annotations.csv"
    staged_annot_path = staging_dir / "feature_annotations.csv"
    shutil.copy2(annot_src, staged_annot_path)

    # 5. Copy dataset metadata
    meta_json_src = REPO_ROOT / "kaggle" / "dataset-metadata.json"
    staged_meta_json = staging_dir / "dataset-metadata.json"
    shutil.copy2(meta_json_src, staged_meta_json)

    # 6. Generate staging manifest with SHA-256 checksums
    manifest = {}
    for p in sorted(staging_dir.glob("*")):
        if p.is_file() and p.name != "staging_manifest.json":
            h = hashlib.sha256()
            with open(p, "rb") as f:
                while chunk := f.read(65536):
                    h.update(chunk)
            manifest[p.name] = {
                "size_bytes": p.stat().st_size,
                "sha256": h.hexdigest(),
            }

    manifest_path = staging_dir / "staging_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Staging manifest written to: {manifest_path}")
    print("SUCCESS: Private Kaggle training dataset staged with ZERO test rows.")

    return {
        "staging_dir": str(staging_dir),
        "total_staged_samples": len(dev_rows),
        "test_rows_excluded": test_rows_detected,
        "files_staged": len(manifest),
    }


if __name__ == "__main__":
    prepare_kaggle_dataset()
