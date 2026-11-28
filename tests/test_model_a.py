"""Unit tests for Model A pipeline, data loader, and evaluation metrics."""

import numpy as np
import pandas as pd
import pytest

from crc_analyst.config import REPO_ROOT
from crc_analyst.models.data import load_development_dataset
from crc_analyst.models.model_a import Log10Pseudocount, PrevalenceFilter, build_model_a_pipeline
from crc_analyst.models.train_model_a import compute_metrics


def test_prevalence_filter():
    """Verify that prevalence filter keeps only taxa meeting prevalence threshold."""
    # 10 samples, 3 features
    # feat 0: present in 8/10 (80%) -> keep
    # feat 1: present in 0/10 (0%) -> drop
    # feat 2: present in 1/10 (10%) -> keep (min_prevalence=0.05)
    data = {
        "msp_1": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.0, 0.0],
        "msp_2": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        "msp_3": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05],
    }
    df = pd.DataFrame(data)
    filt = PrevalenceFilter(min_prevalence=0.05)
    out = filt.fit_transform(df)
    
    assert "msp_1" in filt.selected_features_
    assert "msp_3" in filt.selected_features_
    assert "msp_2" not in filt.selected_features_
    assert list(out.columns) == ["msp_1", "msp_3"]


def test_log10_transform():
    """Verify log10 transformation with defined pseudocount."""
    x = pd.DataFrame({"feat": [0.0, 1e-4, 1.0]})
    tf = Log10Pseudocount(pseudocount=1e-6)
    out = tf.transform(x)
    
    # 0.0 + 1e-6 -> log10(1e-6) = -6.0
    assert np.isclose(out.iloc[0, 0], -6.0, atol=1e-5)
    # 1.0 + 1e-6 -> log10(1.000001) ~ 4.34e-7
    assert np.isclose(out.iloc[2, 0], np.log10(1.000001), atol=1e-5)


def test_data_loader_anti_leakage_checks(tmp_path):
    """Verify that development data loader strictly rejects test rows or metadata columns."""
    manifest_path = tmp_path / "test_manifest.csv"
    
    # Create invalid manifest containing a test row in development partition
    leaked_manifest = pd.DataFrame({
        "sample_id": ["s1", "s2"],
        "group_id": ["g1", "g2"],
        "study_accession": ["study1", "study1"],
        "country": ["USA", "USA"],
        "class_label": ["CRC", "healthy"],
        "target_binary": [1, 0],
        "partition": ["test", "test"],  # All test!
        "cv_fold": [-1, -1],
    })
    leaked_manifest.to_csv(manifest_path, index=False)
    
    # Attempting to load development dataset must fail or filter to empty
    with pytest.raises((PermissionError, ValueError)):
        load_development_dataset(manifest_path=manifest_path)


def test_compute_metrics():
    """Verify metric computation accuracy."""
    y_true = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.4, 0.8, 0.9])
    
    m = compute_metrics(y_true, y_prob, threshold=0.5)
    assert m["roc_auc"] == 1.0
    assert m["average_precision"] == 1.0
    assert m["sensitivity"] == 1.0
    assert m["specificity"] == 1.0
    assert m["brier_score"] < 0.1
