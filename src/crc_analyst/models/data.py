"""Data loading utilities for Model A development pipelines.

Enforces strict anti-leakage invariants:
- Asserts that no test partition rows are present.
- Sanitizes feature matrices so that only MSP abundance features are exposed.
- Excludes demographic, geographical, and identifier columns from X.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from crc_analyst.config import REPO_ROOT
from crc_analyst.splits.test_lock import is_test_locked


def load_development_dataset(
    manifest_path: Path | str | None = None,
    features_path: Path | str | None = None,
    metadata_path: Path | str | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.Series]:
    """Load development feature matrix, targets, participant groups, and CV folds.
    
    Returns:
        X: pd.DataFrame (samples x MSP features only, float32)
        y: pd.Series (binary target: 1 for CRC, 0 for Healthy)
        groups: pd.Series (group_id string)
        folds: pd.Series (cv_fold integers 0..4)
        
    Raises:
        PermissionError: If test partition rows are detected.
        ValueError: If illegal non-MSP columns leak into X.
    """
    m_path = Path(manifest_path) if manifest_path else REPO_ROOT / "reports" / "split_manifest.csv"
    if not m_path.exists():
        raise FileNotFoundError(f"Split manifest not found at {m_path}")
        
    manifest = pd.read_csv(m_path)
    
    # 1. Belt-and-braces test partition check
    is_test_in_manifest = (manifest["partition"].astype(str).str.lower() == "test")
    if is_test_in_manifest.any():
        # Manifest has both test and dev; ensure we strictly take development partition
        dev_manifest = manifest[manifest["partition"] == "development"].copy()
    else:
        # Working with physical dev-data package where test rows were purged
        dev_manifest = manifest.copy()
        
    if (dev_manifest["partition"].astype(str).str.lower() == "test").any():
        raise PermissionError("SECURITY VIOLATION: Test partition rows detected in development loader!")

    if len(dev_manifest) == 0:
        raise ValueError("No development partition samples found in manifest!")

    # 2. Locate and load features table
    f_path = Path(features_path) if features_path else REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet"
    if not f_path.exists():
        raise FileNotFoundError(f"Feature matrix not found at {f_path}")
        
    table = pq.read_table(f_path)
    sample_col = "sample_id" if "sample_id" in table.column_names else "sample"
    all_samples = table.column(sample_col).to_pylist()
    sample_to_idx = {s: i for i, s in enumerate(all_samples)}
    
    dev_samples = dev_manifest["sample_id"].tolist()
    missing = [s for s in dev_samples if s not in sample_to_idx]
    if missing:
        raise ValueError(f"{len(missing)} development samples missing from feature matrix!")
        
    row_indices = [sample_to_idx[s] for s in dev_samples]
    
    # 3. Restrict columns strictly to MSP abundance signals
    feature_cols = [c for c in table.column_names if c not in ("sample", "sample_id")]
    
    # Assert every feature column is an MSP identifier
    non_msp = [c for c in feature_cols if not c.startswith("msp_")]
    if non_msp:
        raise ValueError(f"Illegal non-MSP columns detected in feature matrix: {non_msp[:5]}")
        
    # Anti-leakage: verify no metadata / identifier substrings in column names
    forbidden_terms = ["study", "country", "individual", "group", "class", "target", "sample", "age", "bmi", "gender"]
    leaked = [c for c in feature_cols if any(term in c.lower() for term in forbidden_terms)]
    if leaked:
        raise ValueError(f"Metadata columns detected in feature matrix: {leaked}")
        
    subtable = table.select(feature_cols).take(row_indices)
    X = subtable.to_pandas().astype(np.float32)
    X.index = dev_samples
    
    y = pd.Series(dev_manifest["target_binary"].values, index=dev_samples, name="target_binary", dtype=int)
    groups = pd.Series(dev_manifest["group_id"].values, index=dev_samples, name="group_id")
    folds = pd.Series(dev_manifest["cv_fold"].values, index=dev_samples, name="cv_fold", dtype=int)
    
    return X, y, groups, folds


def load_development_dataset_with_demographics(
    manifest_path: Path | str | None = None,
    features_path: Path | str | None = None,
    metadata_path: Path | str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.Series, pd.DataFrame]:
    """Load development MSP features and audited demographic variables.
    
    Returns:
        X_msp: pd.DataFrame (samples x MSP features, float32)
        X_demo: pd.DataFrame (samples x ['age', 'gender_num', 'bmi'], float32)
        y: pd.Series (binary target)
        groups: pd.Series (group_id)
        folds: pd.Series (cv_fold)
        meta_df: pd.DataFrame (sample_id, study_accession, country, class_label)
    """
    X_msp, y, groups, folds = load_development_dataset(manifest_path, features_path)
    dev_samples = list(X_msp.index)
    
    meta_p = Path(metadata_path) if metadata_path else REPO_ROOT / "data" / "processed" / "sample_metadata.csv"
    if not meta_p.exists():
        raise FileNotFoundError(f"Metadata file not found at {meta_p}")
        
    meta = pd.read_csv(meta_p)
    meta_sample_col = "sample_id" if "sample_id" in meta.columns else "sample"
    meta = meta.set_index(meta_sample_col)
    
    # Reindex to dev_samples strictly
    dev_meta = meta.loc[dev_samples].copy()
    
    # Extract audited demographics: age, gender, bmi
    age = pd.to_numeric(dev_meta["age"], errors="coerce").astype(np.float32)
    bmi = pd.to_numeric(dev_meta["bmi"], errors="coerce").astype(np.float32)
    
    # Encode gender: male -> 1.0, female -> 0.0, else NaN
    gender_raw = dev_meta["gender"].astype(str).str.lower().str.strip()
    gender_num = pd.Series(np.nan, index=dev_samples, dtype=np.float32)
    gender_num[gender_raw == "male"] = 1.0
    gender_num[gender_raw == "female"] = 0.0
    
    X_demo = pd.DataFrame(
        {"age": age, "gender_num": gender_num, "bmi": bmi},
        index=dev_samples,
    )
    
    meta_df = pd.DataFrame({
        "sample_id": dev_samples,
        "study_accession": dev_meta["study_accession"].values,
        "country": dev_meta["country"].values,
        "class_label": dev_meta["study_condition"].values if "study_condition" in dev_meta else dev_meta.get("class", ""),
    }, index=dev_samples)
    
    return X_msp, X_demo, y, groups, folds, meta_df

