"""Near-duplicate profile detection for CRC Analyst.

Computes pairwise cosine similarity between high-dimensional MSP abundance
vectors to detect potential sample duplicates across or within cohorts.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq


def compute_pairwise_cosine_similarity(
    matrix: np.ndarray,
) -> np.ndarray:
    """Compute pairwise cosine similarity matrix for 2D numpy array (samples x features).
    
    Zero-norm rows are safe-guarded to avoid division by zero.
    """
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    # Avoid zero division
    norms[norms == 0] = 1.0
    normalized = matrix / norms
    sim = np.dot(normalized, normalized.T)
    # Zero out diagonal
    np.fill_diagonal(sim, 0.0)
    return sim


def scan_near_duplicate_profiles(
    features_parquet_path: str | Path,
    metadata_csv_path: str | Path,
    output_csv_path: str | Path,
    similarity_threshold: float = 0.999,
) -> list[dict[str, Any]]:
    """Scan feature matrix for pairwise near-duplicate profiles.
    
    Args:
        features_parquet_path: Path to features_relative_abundance.parquet.
        metadata_csv_path: Path to sample_metadata.csv.
        output_csv_path: Output CSV destination for near duplicate report.
        similarity_threshold: Cosine similarity cutoff (default: 0.999).
        
    Returns:
        List of detected duplicate pair records.
    """
    features_parquet_path = Path(features_parquet_path)
    metadata_csv_path = Path(metadata_csv_path)
    output_csv_path = Path(output_csv_path)

    # Read metadata for annotations
    meta_df = pd.read_csv(metadata_csv_path)
    meta_by_sample = meta_df.set_index("sample").to_dict(orient="index")

    # Read features table
    table = pq.read_table(features_parquet_path)
    sample_col = "sample_id" if "sample_id" in table.column_names else "sample"
    sample_ids = table.column(sample_col).to_pylist()
    feature_cols = [c for c in table.column_names if c not in ("sample", "sample_id")]

    # Convert to numpy array efficiently
    # Using pyarrow to pandas block or direct numpy conversion
    df_features = table.select(feature_cols).to_pandas()
    mat = df_features.to_numpy(dtype=np.float32)

    sim_matrix = compute_pairwise_cosine_similarity(mat)
    
    pairs_i, pairs_j = np.where(sim_matrix >= similarity_threshold)

    results: list[dict[str, Any]] = []
    seen = set()

    for i, j in zip(pairs_i, pairs_j):
        if i >= j:
            continue
        pair_key = (min(i, j), max(i, j))
        if pair_key in seen:
            continue
        seen.add(pair_key)

        s_i = sample_ids[i]
        s_j = sample_ids[j]
        m_i = meta_by_sample.get(s_i, {})
        m_j = meta_by_sample.get(s_j, {})

        study_i = m_i.get("study_accession", "unknown")
        study_j = m_j.get("study_accession", "unknown")
        ind_i = str(m_i.get("individual_id", "unknown"))
        ind_j = str(m_j.get("individual_id", "unknown"))
        class_i = m_i.get("class", "unknown")
        class_j = m_j.get("class", "unknown")

        same_study = (study_i == study_j)
        same_participant = (ind_i == ind_j and same_study)

        results.append({
            "sample_1": s_i,
            "sample_2": s_j,
            "cosine_similarity": round(float(sim_matrix[i, j]), 6),
            "study_1": study_i,
            "study_2": study_j,
            "same_study": same_study,
            "participant_1": ind_i,
            "participant_2": ind_j,
            "same_participant": same_participant,
            "class_1": class_i,
            "class_2": class_j,
            "recommendation": "MERGE" if same_participant else "FLAG_REVIEW",
        })

    # Sort descending by similarity
    results.sort(key=lambda x: x["cosine_similarity"], reverse=True)

    # Write output CSV
    output_csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_1", "sample_2", "cosine_similarity",
        "study_1", "study_2", "same_study",
        "participant_1", "participant_2", "same_participant",
        "class_1", "class_2", "recommendation"
    ]
    with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    return results
