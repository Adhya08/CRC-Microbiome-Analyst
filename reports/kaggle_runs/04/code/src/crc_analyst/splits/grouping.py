"""Participant grouping and primary eligible cohort filtering for CRC Analyst.

Implements study-aware participant composite grouping and filtering of the
primary binary classification cohort (CRC vs Healthy) under DECISIONS.md D-005.
"""

from __future__ import annotations

import pandas as pd


def build_group_id(study_accession: str, individual_id: str | int | float) -> str:
    """Construct study-aware participant group identifier.
    
    Format: {study_accession}_{clean_individual_id}
    Ensures that identical participant strings across different cohorts
    do not accidentally collide, while tracking unique individuals within studies.
    """
    clean_study = str(study_accession).strip()
    clean_ind = str(individual_id).strip()
    # Strip trailing '.0' if float converted to string
    if clean_ind.endswith(".0"):
        clean_ind = clean_ind[:-2]
    return f"{clean_study}_{clean_ind}"


def assign_participant_groups(metadata_df: pd.DataFrame) -> pd.DataFrame:
    """Assign group_id to all samples in metadata DataFrame.
    
    Raises:
        ValueError: If study_accession or individual_id columns are missing or null.
    """
    df = metadata_df.copy()
    if "study_accession" not in df.columns or "individual_id" not in df.columns:
        raise ValueError("metadata_df must contain 'study_accession' and 'individual_id' columns.")

    if df["study_accession"].isna().any() or df["individual_id"].isna().any():
        raise ValueError("study_accession and individual_id must not contain NaN/null values.")

    df["group_id"] = [
        build_group_id(study, ind)
        for study, ind in zip(df["study_accession"], df["individual_id"])
    ]
    return df


def get_primary_eligible_cohort(metadata_df: pd.DataFrame) -> pd.DataFrame:
    """Filter to the primary binary classification cohort under D-005.
    
    Criteria:
      - Class is CRC (1) or Healthy/control (0). Adenoma is excluded.
      - Longitudinal repeat timepoints (timepoint == 't2') are excluded.
      - Samples marked to_exclude (low read, low map) are excluded.
      - Corresponds to eligible_primary_proposed == True (1,953 samples).
      
    Returns:
        Filtered DataFrame with group_id, target_binary (0 or 1 integer),
        and clean categorical columns.
    """
    df = assign_participant_groups(metadata_df)
    
    # Check if eligible_primary_proposed is already computed
    if "eligible_primary_proposed" in df.columns:
        eligible = df[df["eligible_primary_proposed"] == True].copy()
    else:
        # Re-derive per D-005 rules
        is_crc = df["class"].astype(str).str.upper() == "CRC"
        is_healthy = df["class"].astype(str).str.lower().isin(["healthy", "control"])
        is_binary = is_crc | is_healthy
        not_adenoma = ~df["class"].astype(str).str.lower().isin(["adenoma"])
        not_t2 = df["timepoint"].astype(str) != "t2"
        not_excluded = df.get("to_exclude", False) == False
        eligible = df[is_binary & not_adenoma & not_t2 & not_excluded].copy()

    # Standardize target_binary: 1 for CRC, 0 for healthy
    if "target_binary" in eligible.columns:
        eligible["target_binary"] = eligible["target_binary"].astype(int)
    else:
        eligible["target_binary"] = (eligible["class"].astype(str).str.upper() == "CRC").astype(int)

    return eligible
