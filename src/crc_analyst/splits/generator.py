"""Split manifest generation and validation for CRC Analyst.

Implements reproducible, group-aware, stratified partitioning into:
  - Dedicated untouched Test partition (20%)
  - Development partition (80%) subdivided into 5 group-stratified CV folds.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT
from crc_analyst.splits.grouping import get_primary_eligible_cohort


def _deterministic_stratified_group_split(
    df: pd.DataFrame,
    group_col: str,
    stratify_col: str,
    n_splits: int,
    seed: int,
) -> np.ndarray:
    """Deterministic stratified group splitting algorithm.
    
    Uses sklearn StratifiedGroupKFold if available, otherwise deterministic
    balanced greedy group bin packing.
    """
    try:
        from sklearn.model_selection import StratifiedGroupKFold
        sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        fold_assignments = np.zeros(len(df), dtype=int)
        for fold_idx, (_, test_indices) in enumerate(sgkf.split(df, df[stratify_col], df[group_col])):
            fold_assignments[test_indices] = fold_idx
        return fold_assignments
    except (ImportError, Exception):
        # Fallback deterministic grouping by hash and class
        rng = np.random.RandomState(seed)
        unique_groups = df[[group_col, stratify_col]].drop_duplicates()
        
        # Shuffle deterministically
        indices = np.arange(len(unique_groups))
        rng.shuffle(indices)
        shuffled = unique_groups.iloc[indices]
        
        # Separate by class
        folds = [[] for _ in range(n_splits)]
        for label, group_subset in shuffled.groupby(stratify_col):
            groups_list = group_subset[group_col].tolist()
            for i, grp in enumerate(groups_list):
                folds[i % n_splits].append(grp)
                
        group_to_fold = {}
        for fold_idx, grps in enumerate(folds):
            for grp in grps:
                group_to_fold[grp] = fold_idx
                
        return np.array([group_to_fold[g] for g in df[group_col]], dtype=int)


def generate_split_manifest(
    metadata_path: Path | str,
    output_manifest_path: Path | str,
    output_diagnostics_path: Path | str | None = None,
    test_fraction: float = 0.20,
    n_cv_folds: int = 5,
    seed: int = GLOBAL_SEED,
) -> dict[str, Any]:
    """Generate reproducible split manifest and diagnostics.
    
    Args:
        metadata_path: Path to sample_metadata.csv.
        output_manifest_path: Destination path for split_manifest.csv.
        output_diagnostics_path: Destination path for split_diagnostics.csv.
        test_fraction: Fraction allocated to untouched test partition (e.g. 0.20).
        n_cv_folds: Number of inner cross-validation folds on development data.
        seed: Random seed for reproducibility.
        
    Returns:
        Dictionary containing manifest metadata, counts, and SHA-256 hash.
    """
    metadata_path = Path(metadata_path)
    output_manifest_path = Path(output_manifest_path)
    
    raw_df = pd.read_csv(metadata_path)
    eligible_df = get_primary_eligible_cohort(raw_df)
    
    # Sort deterministically by sample ID before splitting
    eligible_df = eligible_df.sort_values(by="sample").reset_index(drop=True)
    
    # 1. Outer Split: 5 outer partitions; 1 is designated as locked test (test_fraction=0.20)
    outer_splits = int(round(1.0 / test_fraction)) if test_fraction > 0 else 5
    outer_assignments = _deterministic_stratified_group_split(
        df=eligible_df,
        group_col="group_id",
        stratify_col="target_binary",
        n_splits=outer_splits,
        seed=seed,
    )
    
    # Partition 0 is designated as locked Test partition
    is_test = (outer_assignments == 0)
    eligible_df["partition"] = np.where(is_test, "test", "development")
    
    # 2. Inner Split on Development samples: 5 folds (0 to 4)
    dev_mask = (eligible_df["partition"] == "development")
    dev_df = eligible_df[dev_mask].reset_index(drop=True)
    
    inner_assignments = _deterministic_stratified_group_split(
        df=dev_df,
        group_col="group_id",
        stratify_col="target_binary",
        n_splits=n_cv_folds,
        seed=seed,
    )
    
    dev_fold_map = dict(zip(dev_df["sample"], inner_assignments))
    eligible_df["cv_fold"] = eligible_df["sample"].map(dev_fold_map).fillna(-1).astype(int)
    
    # Build clean output manifest
    manifest_df = pd.DataFrame({
        "sample_id": eligible_df["sample"],
        "group_id": eligible_df["group_id"],
        "study_accession": eligible_df["study_accession"],
        "country": eligible_df["country"],
        "class_label": eligible_df["class"],
        "target_binary": eligible_df["target_binary"],
        "partition": eligible_df["partition"],
        "cv_fold": eligible_df["cv_fold"],
    })
    
    # Ensure directory exists and write CSV
    output_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_df.to_csv(output_manifest_path, index=False)
    
    # Compute SHA-256 hash of manifest file
    with open(output_manifest_path, "rb") as f:
        manifest_sha256 = hashlib.sha256(f.read()).hexdigest()
        
    # Generate diagnostics
    diagnostics = compute_split_diagnostics(manifest_df)
    
    if output_diagnostics_path:
        out_diag = Path(output_diagnostics_path)
        out_diag.parent.mkdir(parents=True, exist_ok=True)
        diagnostics["cohort_breakdown"].to_csv(out_diag, index=False)
        
        # Write markdown summary
        md_path = out_diag.with_suffix(".md")
        write_split_diagnostics_md(diagnostics, md_path)
        
    return {
        "manifest_path": str(output_manifest_path),
        "manifest_sha256": manifest_sha256,
        "n_total": len(manifest_df),
        "n_development": int((manifest_df["partition"] == "development").sum()),
        "n_test": int((manifest_df["partition"] == "test").sum()),
        "crc_total": int((manifest_df["target_binary"] == 1).sum()),
        "healthy_total": int((manifest_df["target_binary"] == 0).sum()),
        "n_cv_folds": n_cv_folds,
        "seed": seed,
    }


def compute_split_diagnostics(manifest_df: pd.DataFrame) -> dict[str, Any]:
    """Compute detailed class and cohort balance diagnostics across partitions and folds."""
    # Summary by partition
    partition_summary = manifest_df.groupby(["partition", "class_label"]).size().unstack(fill_value=0)
    
    # Summary by CV fold in development
    dev_df = manifest_df[manifest_df["partition"] == "development"]
    fold_summary = dev_df.groupby(["cv_fold", "class_label"]).size().unstack(fill_value=0)
    
    # Breakdown by study accession, country, partition, class
    cohort_breakdown = manifest_df.groupby(
        ["study_accession", "country", "partition", "class_label"]
    ).size().reset_index(name="sample_count")
    
    return {
        "partition_summary": partition_summary,
        "fold_summary": fold_summary,
        "cohort_breakdown": cohort_breakdown,
    }


def df_to_markdown(df: pd.DataFrame, index: bool = True) -> str:
    try:
        return df.to_markdown(index=index)
    except (ImportError, ModuleNotFoundError):
        cols = list(df.columns)
        if index:
            cols = [df.index.name or "index"] + cols
        lines = ["| " + " | ".join(str(c) for c in cols) + " |"]
        lines.append("| " + " | ".join("---" for _ in cols) + " |")
        for idx, row in df.iterrows():
            vals = [str(idx)] + [str(v) for v in row.values] if index else [str(v) for v in row.values]
            lines.append("| " + " | ".join(vals) + " |")
        return "\n".join(lines)


def write_split_diagnostics_md(diagnostics: dict[str, Any], output_path: Path) -> None:
    """Write human-readable split diagnostics markdown report."""
    cb = diagnostics["cohort_breakdown"]
    ps = diagnostics["partition_summary"]
    fs = diagnostics["fold_summary"]
    
    lines = [
        "# CRC Analyst — Split Diagnostics Report",
        "",
        "## 1. Partition Level Summary",
        "",
        df_to_markdown(ps),
        "",
        "## 2. Development 5-Fold Cross-Validation Support",
        "",
        df_to_markdown(fs),
        "",
        "## 3. Cohort and Country Level Distribution",
        "",
        df_to_markdown(cb, index=False),
        "",
    ]
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
