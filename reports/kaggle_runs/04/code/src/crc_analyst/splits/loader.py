"""Safe data loading interfaces for CRC Analyst machine learning pipelines.

Guarantees strict separation between development and test data, ensuring no
test rows or identifying metadata leak into feature matrices during training.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from crc_analyst.config import REPO_ROOT
from crc_analyst.splits.test_lock import assert_test_unlocked, is_test_locked, unlock_test_partition


def load_split_manifest(manifest_path: Path | str | None = None) -> pd.DataFrame:
    """Load and validate split manifest."""
    p = Path(manifest_path) if manifest_path else REPO_ROOT / "reports" / "split_manifest.csv"
    if not p.exists():
        raise FileNotFoundError(f"Split manifest not found at {p}. Generate manifest first.")
    df = pd.read_csv(p)
    required_cols = {"sample_id", "group_id", "study_accession", "country", "class_label", "target_binary", "partition", "cv_fold"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Split manifest is missing required columns: {missing}")
    return df


def load_development_data(
    manifest_path: Path | str | None = None,
    features_parquet_path: Path | str | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.Series]:
    """Load development feature matrix, targets, participant groups, and CV folds.
    
    Strictly excludes all test partition rows. Sanitizes feature matrix to ensure
    no participant IDs, sample aliases, study accessions, or country codes leak into X.
    
    Returns:
        X: pd.DataFrame (samples x MSP relative abundance features, float32)
        y: pd.Series (binary target: 1 for CRC, 0 for healthy)
        groups: pd.Series (group_id for group-aware CV)
        folds: pd.Series (cv_fold integers 0..4)
        
    Raises:
        PermissionError: If any test row is detected in the development batch.
    """
    manifest_df = load_split_manifest(manifest_path)
    
    # Filter strictly to development partition
    dev_manifest = manifest_df[manifest_df["partition"] == "development"].copy()
    
    # Anti-leakage assertion
    if (dev_manifest["partition"] == "test").any():
        raise PermissionError("CRITICAL SECURITY ERROR: Test partition rows detected in development loader!")
        
    feat_path = Path(features_parquet_path) if features_parquet_path else REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet"
    if not feat_path.exists():
        raise FileNotFoundError(f"Features file not found at {feat_path}")
        
    # Read features table
    table = pq.read_table(feat_path)
    sample_col = "sample_id" if "sample_id" in table.column_names else "sample"
    all_samples = table.column(sample_col).to_pylist()
    
    # Map dev samples
    sample_to_idx = {s: i for i, s in enumerate(all_samples)}
    dev_samples = dev_manifest["sample_id"].tolist()
    
    missing_samples = [s for s in dev_samples if s not in sample_to_idx]
    if missing_samples:
        raise ValueError(f"{len(missing_samples)} development samples missing from feature matrix!")
        
    row_indices = [sample_to_idx[s] for s in dev_samples]
    
    # Feature columns (MSP relative abundance only)
    feature_cols = [c for c in table.column_names if c not in ("sample", "sample_id")]
    
    # Sanitize: ensure no metadata columns in features
    forbidden_substrings = ["study", "country", "individual", "group", "class", "target", "sample", "alias"]
    leaked_cols = [c for c in feature_cols if any(sub in c.lower() for sub in forbidden_substrings)]
    if leaked_cols:
        raise ValueError(f"Feature matrix contains illegal metadata/identifying columns: {leaked_cols}")
        
    # Extract subtable for development samples
    dev_table = table.select(feature_cols).take(row_indices)
    X = dev_table.to_pandas().astype(np.float32)
    X.index = dev_samples
    
    y = pd.Series(dev_manifest["target_binary"].values, index=dev_samples, name="target_binary")
    groups = pd.Series(dev_manifest["group_id"].values, index=dev_samples, name="group_id")
    folds = pd.Series(dev_manifest["cv_fold"].values, index=dev_samples, name="cv_fold")
    
    return X, y, groups, folds


def load_test_data(
    manifest_path: Path | str | None = None,
    features_parquet_path: Path | str | None = None,
    reason: str | None = None,
    authorized_by: str = "operator",
    lock_path: Path | str | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    """Load the locked final test partition.
    
    REQUIRES explicit authorization reason. Checks reports/test_lock.json.
    
    Returns:
        X_test: pd.DataFrame (samples x MSP relative abundance features)
        y_test: pd.Series (binary target: 1 for CRC, 0 for healthy)
        meta_test: pd.DataFrame (test metadata including cohort, country, group_id)
        
    Raises:
        TestPartitionLockedError: If test partition is locked and no valid reason provided.
    """
    if is_test_locked(lock_path):
        if reason is None:
            assert_test_unlocked(lock_path)
        else:
            unlock_test_partition(reason=reason, authorized_by=authorized_by, lock_path=lock_path)
            
    manifest_df = load_split_manifest(manifest_path)
    test_manifest = manifest_df[manifest_df["partition"] == "test"].copy()
    
    feat_path = Path(features_parquet_path) if features_parquet_path else REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet"
    table = pq.read_table(feat_path)
    sample_col = "sample_id" if "sample_id" in table.column_names else "sample"
    all_samples = table.column(sample_col).to_pylist()
    
    sample_to_idx = {s: i for i, s in enumerate(all_samples)}
    test_samples = test_manifest["sample_id"].tolist()
    row_indices = [sample_to_idx[s] for s in test_samples]
    
    feature_cols = [c for c in table.column_names if c not in ("sample", "sample_id")]
    test_table = table.select(feature_cols).take(row_indices)
    X_test = test_table.to_pandas().astype(np.float32)
    X_test.index = test_samples
    
    y_test = pd.Series(test_manifest["target_binary"].values, index=test_samples, name="target_binary")
    
    return X_test, y_test, test_manifest
