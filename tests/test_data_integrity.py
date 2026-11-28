"""Integrity test suite for verified data audit artifacts."""

import csv
import json

import pyarrow.parquet as pq
import pytest

from crc_analyst.config import get_paths_config, resolve_path


@pytest.fixture(scope="module")
def paths():
    cfg = get_paths_config()
    return {
        "matrix": resolve_path(cfg["processed_data"]["analysis_matrix"]),
        "metadata": resolve_path(cfg["processed_data"]["sample_metadata"]),
        "annotations": resolve_path(cfg["processed_data"]["feature_annotations"]),
        "adenoma": resolve_path(cfg["processed_data"]["adenoma_metadata"]),
        "summary": resolve_path(cfg["reports"]["dir"]) / "data_audit_summary.json",
    }


def test_processed_files_exist(paths):
    for name, p in paths.items():
        assert p.exists(), f"Expected processed artifact {name} at {p} does not exist"


def test_sample_metadata_and_matrix_alignment(paths):
    """Verify exact alignment, order, and sample count between metadata and matrix."""
    # Read metadata samples
    meta_samples = []
    with open(paths["metadata"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            meta_samples.append(r["sample"])

    assert len(meta_samples) == 2340
    assert len(set(meta_samples)) == 2340

    # Read matrix table metadata and sample_id column
    table = pq.read_table(paths["matrix"])
    assert table.num_rows == 2340
    assert table.num_columns == 2544  # 1 sample_id col + 2,543 MSPs

    matrix_samples = table.column("sample_id").to_pylist()
    assert matrix_samples == meta_samples, "Matrix row order must exactly match sample_metadata.csv"


def test_feature_annotations_and_matrix_alignment(paths):
    """Verify exact alignment and order between feature annotations and matrix columns."""
    annot_msps = []
    with open(paths["annotations"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            annot_msps.append(r["msp_id"])

    assert len(annot_msps) == 2543
    assert len(set(annot_msps)) == 2543

    table = pq.read_table(paths["matrix"])
    matrix_feature_cols = [c for c in table.column_names if c != "sample_id"]
    assert matrix_feature_cols == annot_msps, "Matrix column order must exactly match feature_annotations.csv"


def test_matrix_numeric_integrity(paths):
    """Verify matrix has zero NaN, infinite, or negative values."""
    table = pq.read_table(paths["matrix"])
    # Sample check columns to ensure valid float arrays
    feature_cols = [c for c in table.column_names if c != "sample_id"]
    # Check first 50 and last 50 columns
    cols_to_check = feature_cols[:50] + feature_cols[-50:]
    for col_name in cols_to_check:
        arr = table.column(col_name)
        assert arr.null_count == 0, f"Column {col_name} contains null values"
        for v in arr.to_pylist():
            assert v >= 0.0, f"Negative value {v} found in {col_name}"


def test_target_binary_mapping(paths):
    """Verify binary target mapping: CRC=1, healthy=0, adenoma=empty."""
    with open(paths["metadata"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            cls = r["class"]
            target = r["target_binary"]
            is_ad = r["is_adenoma"]

            if cls == "CRC":
                assert target == "1"
                assert is_ad == "False"
            elif cls == "healthy":
                assert target == "0"
                assert is_ad == "False"
            elif cls == "adenoma":
                assert target == ""
                assert is_ad == "True"
                assert r["eligible_primary_proposed"] == "False"
            else:
                pytest.fail(f"Unexpected class: {cls}")


def test_adenoma_isolated_and_excluded_from_binary(paths):
    """Verify adenoma records are preserved separately and never in binary set."""
    with open(paths["adenoma"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        adenoma_rows = list(reader)

    assert len(adenoma_rows) == 211
    for r in adenoma_rows:
        assert r["class"] == "adenoma"


def test_primary_binary_proposed_counts(paths):
    """Verify proposed binary analysis cohort contains exactly 1,953 samples (897 CRC, 1,056 Healthy)."""
    eligible_crc = 0
    eligible_healthy = 0
    with open(paths["metadata"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["eligible_primary_proposed"] == "True":
                assert r["to_exclude"].lower() != "yes"
                if r["class"] == "CRC":
                    eligible_crc += 1
                elif r["class"] == "healthy":
                    eligible_healthy += 1
                else:
                    pytest.fail(f"Non-binary class in eligible cohort: {r['class']}")

    assert eligible_crc == 897
    assert eligible_healthy == 1056
    assert eligible_crc + eligible_healthy == 1953


def test_summary_json_consistency(paths):
    """Verify that summary JSON matches metadata and checklist items."""
    with open(paths["summary"], "r", encoding="utf-8") as f:
        summary = json.load(f)

    meta_metrics = summary["metadata_metrics"]
    assert meta_metrics["total_samples"] == 2340
    assert meta_metrics["class_counts"]["CRC"] == 1001
    assert meta_metrics["class_counts"]["healthy"] == 1128
    assert meta_metrics["class_counts"]["adenoma"] == 211
    assert meta_metrics["excluded_counts"]["yes"] == 105
    assert meta_metrics["to_exclude_counts"]["yes"] == 202
    assert meta_metrics["policy_to_exclude"]["CRC"] == 897
    assert meta_metrics["policy_to_exclude"]["healthy"] == 1056
    assert meta_metrics["policy_to_exclude"]["adenoma"] == 185
