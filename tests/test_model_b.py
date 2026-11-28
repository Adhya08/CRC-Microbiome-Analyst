"""Unit tests for Model B pipeline, demographic loading, and comparator architectures."""

import numpy as np
import pandas as pd
import pytest

from crc_analyst.models.model_b import (
    DEMOGRAPHIC_COLUMNS,
    build_demographics_only_pipeline,
    build_model_b_pipeline,
    build_random_forest_pipeline,
)


def test_model_b_pipeline_structure():
    """Verify that Model B ColumnTransformer properly fits and transforms mixed inputs."""
    # 10 samples, 4 MSPs, 3 demographics
    n = 10
    msp_cols = [f"msp_{i:04d}" for i in range(1, 5)]
    demo_cols = ["age", "gender_num", "bmi"]

    X_msp = pd.DataFrame(np.random.uniform(0, 0.1, size=(n, 4)), columns=msp_cols)
    X_demo = pd.DataFrame({
        "age": [50.0, 60.0, np.nan, 70.0, 45.0, 65.0, 55.0, 58.0, 62.0, 51.0],
        "gender_num": [1.0, 0.0, 1.0, np.nan, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0],
        "bmi": [24.0, 26.5, 22.0, 28.0, np.nan, 25.0, 23.5, 27.0, 24.5, 26.0],
    })
    X = pd.concat([X_msp, X_demo], axis=1)
    y = pd.Series([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])

    pipe = build_model_b_pipeline(
        msp_columns=msp_cols,
        demo_columns=demo_cols,
        C=0.5,
        penalty="l1",
        random_state=42,
    )
    pipe.fit(X, y)
    probs = pipe.predict_proba(X)

    assert probs.shape == (n, 2)
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0)
    assert np.allclose(probs.sum(axis=1), 1.0)


def test_demographics_only_pipeline():
    """Verify that Demographics-Only baseline pipeline handles missingness and outputs valid probabilities."""
    n = 6
    X_demo = pd.DataFrame({
        "age": [50.0, np.nan, 70.0, 45.0, 65.0, 55.0],
        "gender_num": [1.0, 0.0, np.nan, 0.0, 1.0, 0.0],
        "bmi": [24.0, 26.5, 22.0, np.nan, 25.0, 23.5],
    })
    y = pd.Series([0, 1, 0, 1, 0, 1])

    pipe = build_demographics_only_pipeline(random_state=42)
    pipe.fit(X_demo, y)
    probs = pipe.predict_proba(X_demo)

    assert probs.shape == (n, 2)
    assert not np.isnan(probs).any()


def test_random_forest_pipeline():
    """Verify that Random Forest comparator pipeline trains cleanly and computes class probabilities."""
    n = 8
    msp_cols = [f"msp_{i:04d}" for i in range(1, 6)]
    X_msp = pd.DataFrame(np.random.uniform(0, 0.1, size=(n, 5)), columns=msp_cols)
    y = pd.Series([0, 1, 0, 1, 0, 1, 0, 1])

    rf_pipe = build_random_forest_pipeline(
        msp_columns=msp_cols,
        n_estimators=10,
        max_depth=4,
        random_state=42,
        n_jobs=1,
    )
    rf_pipe.fit(X_msp, y)
    probs = rf_pipe.predict_proba(X_msp)

    assert probs.shape == (n, 2)
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0)
