"""Unit tests for participant grouping, split generation, and software test lock."""

import csv
import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd
import pytest

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT
from crc_analyst.splits.generator import generate_split_manifest
from crc_analyst.splits.grouping import assign_participant_groups, build_group_id, get_primary_eligible_cohort
from crc_analyst.splits.loader import load_development_data, load_split_manifest, load_test_data
from crc_analyst.splits.test_lock import (
    TestPartitionLockedError,
    assert_test_unlocked,
    get_lock_status,
    is_test_locked,
    relock_test_partition,
    unlock_test_partition,
)


@pytest.fixture
def sample_metadata():
    p = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    assert p.exists(), f"sample_metadata.csv missing at {p}"
    return pd.read_csv(p)


@pytest.fixture
def temp_output_dir(tmp_path):
    out = tmp_path / "splits_test"
    out.mkdir(parents=True, exist_ok=True)
    return out


def test_build_group_id():
    """Verify group_id formatting and numeric string stripping."""
    assert build_group_id("PRJDB4176", "subj101") == "PRJDB4176_subj101"
    assert build_group_id("PRJDB4176", "101.0") == "PRJDB4176_101"
    assert build_group_id(" PRJEB6070 ", " ind_5 ") == "PRJEB6070_ind_5"


def test_grouping_uniqueness_on_eligible(sample_metadata):
    """Verify every sample in primary eligible cohort receives a unique group_id."""
    eligible = get_primary_eligible_cohort(sample_metadata)
    assert len(eligible) == 1953, f"Expected 1953 eligible samples, got {len(eligible)}"
    assert "group_id" in eligible.columns
    assert eligible["group_id"].nunique() == 1953, "Expected 1953 unique participant groups in eligible set"
    assert (eligible["target_binary"] == 1).sum() == 897, "Expected 897 CRC samples"
    assert (eligible["target_binary"] == 0).sum() == 1056, "Expected 1056 Healthy samples"


def test_test_lock_mechanism(tmp_path):
    """Verify test lock lifecycle: default locked, unlock requires reason, relock."""
    lock_file = tmp_path / "test_lock.json"
    
    # 1. Default state: locked
    assert is_test_locked(lock_file) is True
    with pytest.raises(TestPartitionLockedError):
        assert_test_unlocked(lock_file)
        
    # 2. Unlock requires reason >= 10 chars
    with pytest.raises(ValueError):
        unlock_test_partition(reason="short", authorized_by="tester", lock_path=lock_file)
        
    # 3. Valid unlock
    unlock_test_partition(
        reason="Formal evaluation approved for Prompt 06 Stage B",
        authorized_by="LeadScientist",
        lock_path=lock_file,
    )
    assert is_test_locked(lock_file) is False
    assert_test_unlocked(lock_file)  # Should not raise
    
    status = get_lock_status(lock_file)
    assert status["locked"] is False
    assert len(status["unlock_history"]) == 1
    assert status["unlock_history"][0]["authorized_by"] == "LeadScientist"
    
    # 4. Re-lock
    relock_test_partition(reason="Resetting lock after test", lock_path=lock_file)
    assert is_test_locked(lock_file) is True


def test_deterministic_split_manifest_generation(sample_metadata, temp_output_dir):
    """Verify split generation is 100% deterministic with identical SHA-256 hashes."""
    meta_path = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    manifest1_path = temp_output_dir / "manifest_1.csv"
    manifest2_path = temp_output_dir / "manifest_2.csv"
    diag1_path = temp_output_dir / "diag_1.csv"
    diag2_path = temp_output_dir / "diag_2.csv"
    
    res1 = generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest1_path,
        output_diagnostics_path=diag1_path,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=GLOBAL_SEED,
    )
    
    res2 = generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest2_path,
        output_diagnostics_path=diag2_path,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=GLOBAL_SEED,
    )
    
    assert res1["manifest_sha256"] == res2["manifest_sha256"], "Manifest SHA-256 hash must be identical across runs"
    assert res1["n_total"] == 1953
    assert res1["n_test"] == 391
    assert res1["n_development"] == 1562


def test_zero_group_and_sample_overlap(temp_output_dir):
    """Assert zero sample and zero participant group overlap between train, val, and test partitions."""
    meta_path = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    manifest_path = temp_output_dir / "manifest.csv"
    
    generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest_path,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=GLOBAL_SEED,
    )
    
    df = pd.read_csv(manifest_path)
    test_groups = set(df[df["partition"] == "test"]["group_id"])
    dev_groups = set(df[df["partition"] == "development"]["group_id"])
    
    # Zero group overlap between test and dev
    overlap = test_groups.intersection(dev_groups)
    assert len(overlap) == 0, f"Found {len(overlap)} overlapping groups between test and development!"
    
    # Zero sample overlap between test and dev
    test_samples = set(df[df["partition"] == "test"]["sample_id"])
    dev_samples = set(df[df["partition"] == "development"]["sample_id"])
    assert len(test_samples.intersection(dev_samples)) == 0
    
    # Zero group overlap across CV folds in development
    dev_df = df[df["partition"] == "development"]
    fold_groups = {}
    for fold in range(5):
        f_grps = set(dev_df[dev_df["cv_fold"] == fold]["group_id"])
        for prev_fold, prev_grps in fold_groups.items():
            f_overlap = f_grps.intersection(prev_grps)
            assert len(f_overlap) == 0, f"Found {len(f_overlap)} overlapping groups between fold {fold} and fold {prev_fold}!"
        fold_groups[fold] = f_grps


def test_class_support_across_cv_folds(temp_output_dir):
    """Verify that every CV fold in development maintains adequate CRC and Healthy sample support."""
    meta_path = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    manifest_path = temp_output_dir / "manifest.csv"
    
    generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest_path,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=GLOBAL_SEED,
    )
    
    df = pd.read_csv(manifest_path)
    dev_df = df[df["partition"] == "development"]
    
    for fold in range(5):
        fold_subset = dev_df[dev_df["cv_fold"] == fold]
        crc_count = (fold_subset["target_binary"] == 1).sum()
        healthy_count = (fold_subset["target_binary"] == 0).sum()
        
        # Each fold should have > 100 CRC and > 100 Healthy
        assert crc_count >= 100, f"Fold {fold} has insufficient CRC cases: {crc_count}"
        assert healthy_count >= 100, f"Fold {fold} has insufficient Healthy controls: {healthy_count}"


def test_loader_strictly_excludes_test_partition(temp_output_dir):
    """Verify load_development_data returns only development samples and sanitized feature matrix."""
    meta_path = REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    manifest_path = temp_output_dir / "manifest.csv"
    feat_path = REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet"
    
    generate_split_manifest(
        metadata_path=meta_path,
        output_manifest_path=manifest_path,
        test_fraction=0.20,
        n_cv_folds=5,
        seed=GLOBAL_SEED,
    )
    
    X, y, groups, folds = load_development_data(
        manifest_path=manifest_path,
        features_parquet_path=feat_path,
    )
    
    assert len(X) == 1562, f"Expected 1562 development samples, got {len(X)}"
    assert len(y) == 1562
    assert len(groups) == 1562
    assert len(folds) == 1562
    assert set(folds.unique()) == {0, 1, 2, 3, 4}
    
    # Feature matrix sanitization check
    forbidden = ["sample", "study", "country", "individual", "target", "class", "group"]
    for col in X.columns:
        assert not any(f in col.lower() for f in forbidden), f"Illegal column in feature matrix: {col}"
        
    # Check that test samples are NOT present in X index
    manifest_df = pd.read_csv(manifest_path)
    test_samples = set(manifest_df[manifest_df["partition"] == "test"]["sample_id"])
    assert len(test_samples.intersection(set(X.index))) == 0, "Test samples found in development feature matrix index!"
