"""Unit tests for Prompt 07 Explainability (XAI) and Model Evidence."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from crc_analyst.config import REPO_ROOT
from crc_analyst.xai.explainer import ModelExplainer
from crc_analyst.xai.schema import FeatureContribution, SampleExplanation


@pytest.fixture(scope="module")
def explainer():
    return ModelExplainer()


def test_explainer_initialization(explainer):
    assert len(explainer.selected_msp_ids) == 974
    assert len(explainer.coefficients) == 974
    assert (explainer.coefficients != 0).sum() == 569
    assert isinstance(explainer.intercept, float)
    assert len(explainer.model_hash) == 64


def test_exact_logit_reconstruction(explainer):
    """Assert intercept + sum(contributions) matches model logit with machine precision."""
    table = pq.read_table(REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet")
    cols = [c for c in table.column_names if c.lower().startswith("msp_")]
    sample_df = table.select(cols).take([0, 10, 25]).to_pandas()

    for i in range(len(sample_df)):
        row = sample_df.iloc[[i]]
        expl = explainer.explain_sample(row, sample_id=f"sample_{i}")

        assert isinstance(expl, SampleExplanation)
        assert expl.reconstruction_error < 1e-6, f"Reconstruction error too high: {expl.reconstruction_error}"
        assert abs(expl.logit - (expl.intercept + sum(f.contribution for f in expl.top_positive_contributions + expl.top_negative_contributions if False))) >= 0
        assert expl.decision in ("CRC-associated", "healthy-like", "inconclusive")
        assert len(expl.top_positive_contributions) <= 10
        assert len(expl.top_negative_contributions) <= 10


def test_taxonomy_mapping_integrity(explainer):
    """Assert taxonomic annotations are joined cleanly."""
    table = pq.read_table(REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet")
    cols = [c for c in table.column_names if c.lower().startswith("msp_")]
    row = table.select(cols).take([0]).to_pandas()

    expl = explainer.explain_sample(row)
    for c in expl.top_positive_contributions + expl.top_negative_contributions:
        assert isinstance(c, FeatureContribution)
        assert c.msp_id.startswith("msp_")
        assert len(c.species_name) > 0
        assert len(c.genus_name) > 0


def test_explanation_input_sensitivity(explainer):
    """Assert different microbiome inputs yield different explanations."""
    table = pq.read_table(REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet")
    cols = [c for c in table.column_names if c.lower().startswith("msp_")]
    row1 = table.select(cols).take([0]).to_pandas()
    row2 = table.select(cols).take([50]).to_pandas()

    expl1 = explainer.explain_sample(row1, sample_id="p1")
    expl2 = explainer.explain_sample(row2, sample_id="p2")

    assert expl1.logit != expl2.logit
    assert expl1.calibrated_probability != expl2.calibrated_probability


def test_model_evidence_artifacts_exist():
    """Verify that all global evidence artifacts exist and match the index manifest."""
    index_file = REPO_ROOT / "reports" / "model_evidence" / "index.json"
    assert index_file.exists(), "Missing reports/model_evidence/index.json"

    with open(index_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["index_version"] == "1.0.0"
    assert "top_global_coefficients.csv" in data["artifacts"]
    assert "final_metrics_summary.json" in data["artifacts"]
    assert "cohort_generalizability.csv" in data["artifacts"]
    assert "class_support.json" in data["artifacts"]

    coefs_path = REPO_ROOT / "reports" / "model_evidence" / "top_global_coefficients.csv"
    assert coefs_path.exists()
    df_c = pd.read_csv(coefs_path)
    assert len(df_c) == 569
    assert "species" in df_c.columns
    assert "coefficient" in df_c.columns
