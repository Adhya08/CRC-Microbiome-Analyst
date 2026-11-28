"""Tests for Kaggle packaging tool to guarantee anti-leakage and reproducibility."""

import json
import zipfile
from pathlib import Path

import pytest

from crc_analyst.config import REPO_ROOT
from scripts.package_for_kaggle import (
    package_code,
    package_dev_data,
    package_full_processed,
    package_test_only,
)


def test_package_code_no_forbidden_files(tmp_path: Path):
    """Verify code package excludes .env, secrets, raw data, and git directories."""
    zip_path, manifest_path = package_code(tmp_path)
    assert zip_path.exists()
    assert manifest_path.exists()

    with zipfile.ZipFile(zip_path, "r") as zf:
        namelist = zf.namelist()
        for name in namelist:
            name_lower = name.lower()
            assert not name_lower.startswith(".git/"), f"Git file leaked: {name}"
            assert "__pycache__" not in name_lower, f"Pycache leaked: {name}"
            assert ".venv" not in name_lower, f"Venv leaked: {name}"
            assert "data/raw" not in name_lower, f"Raw data leaked: {name}"
            assert not name_lower.endswith(".env"), f"Env file leaked: {name}"
            assert not name_lower.endswith(".pem"), f"Key leaked: {name}"
            assert not name_lower.endswith(".key"), f"Key leaked: {name}"

    with open(manifest_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["package_type"] == "code"
    assert meta["file_count"] == len(namelist)
    assert "zip_sha256" in meta


def test_package_full_processed(tmp_path: Path):
    """Verify full-processed package contains exact processed files and manifest."""
    zip_path, manifest_path = package_full_processed(tmp_path)
    assert zip_path.exists()
    assert manifest_path.exists()

    with zipfile.ZipFile(zip_path, "r") as zf:
        namelist = set(zf.namelist())
        expected = {
            "analysis_matrix.parquet",
            "sample_metadata.csv",
            "feature_annotations.csv",
            "raw_checksums.json",
        }
        assert expected.issubset(namelist)

    with open(manifest_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["package_type"] == "full-processed"
    assert meta["file_count"] == 4


def test_package_test_only_refusal_without_flag(tmp_path: Path):
    """Verify test-only packaging strictly refuses without confirmation flag."""
    with pytest.raises(PermissionError, match="REFUSAL: package_test_only requires explicit '--i-confirm-final-test'"):
        package_test_only(tmp_path, confirm_flag=False)


def test_package_test_only_refusal_without_lock_files(tmp_path: Path, monkeypatch):
    """Verify test-only packaging refuses without Stage A lock files even with flag."""
    import scripts.package_for_kaggle as pfk
    monkeypatch.setattr(pfk, "REPO_ROOT", tmp_path)
    with pytest.raises(FileNotFoundError, match="Stage A lock artifacts are missing"):
        package_test_only(tmp_path, confirm_flag=True)


def test_package_dev_data_fails_without_split_manifest(tmp_path: Path):
    """Verify dev-data packaging fails cleanly if no split manifest exists yet."""
    # When no manifest exists at standard locations
    cand1 = REPO_ROOT / "reports" / "split_manifest.csv"
    cand2 = REPO_ROOT / "reports" / "splits" / "split_manifest.csv"
    if not cand1.exists() and not cand2.exists():
        with pytest.raises(FileNotFoundError, match="Cannot build 'dev-data' package: split manifest not found"):
            package_dev_data(tmp_path)


def test_package_dev_data_zero_test_leakage(tmp_path: Path):
    """Create a synthetic split manifest and assert dev-data strictly purges all test rows."""
    proc_meta_path = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    if not proc_meta_path.exists():
        pytest.skip("Processed metadata not present")

    import csv

    with open(proc_meta_path, "r", encoding="utf-8") as f:
        meta_rows = list(csv.DictReader(f))

    # Designate first 50 samples as test, rest as train
    synthetic_manifest = tmp_path / "mock_split_manifest.csv"
    test_sids = {r["sample"] for r in meta_rows[:50]}
    with open(synthetic_manifest, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["sample_id", "split", "target_binary"])
        writer.writeheader()
        for r in meta_rows:
            sid = r["sample"]
            split = "test" if sid in test_sids else "train"
            writer.writerow({"sample_id": sid, "split": split, "target_binary": r.get("target_binary", "0")})

    zip_path, manifest_path = package_dev_data(tmp_path, split_manifest_path=synthetic_manifest)
    assert zip_path.exists()
    assert manifest_path.exists()

    with zipfile.ZipFile(zip_path, "r") as zf:
        # Check metadata
        dev_meta_csv = zf.read("sample_metadata.csv").decode("utf-8")
        reader = csv.DictReader(dev_meta_csv.splitlines())
        for r in reader:
            assert r["sample"] not in test_sids, f"Leakage: test sample {r['sample']} found in dev-data package!"

        # Check split manifest inside zip
        dev_split_csv = zf.read("split_manifest.csv").decode("utf-8")
        split_reader = csv.DictReader(dev_split_csv.splitlines())
        for r in split_reader:
            if r["sample_id"] in test_sids:
                assert r["target_binary"] == "", "Test target was not blanked in split manifest!"
