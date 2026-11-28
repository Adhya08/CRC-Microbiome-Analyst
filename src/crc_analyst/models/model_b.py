"""Model B Pipeline: Microbiome + Audited Demographics and Tree Ensemble Comparators.

Implements:
1. Model B Pipeline combining MSP abundance signals and audited demographic features
   (age, gender, BMI) via Scikit-Learn ColumnTransformer and Logistic Regression.
2. Demographics-Only Baseline Pipeline to expose confounding.
3. Tree-based Comparator Pipeline (Random Forest) for non-linear benchmark.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from crc_analyst.models.model_a import Log10Pseudocount, PrevalenceFilter

DEMOGRAPHIC_COLUMNS = ["age", "gender_num", "bmi"]


def build_model_b_pipeline(
    msp_columns: list[str],
    demo_columns: list[str] | None = None,
    C: float = 0.5,
    penalty: str = "l1",
    min_prevalence: float = 0.05,
    pseudocount: float = 1e-6,
    solver: str = "saga",
    max_iter: int = 1500,
    random_state: int = 42,
    class_weight: str | None = "balanced",
) -> Pipeline:
    """Build Scikit-Learn Pipeline for Model B (Microbiome + Demographics)."""
    if demo_columns is None:
        demo_columns = DEMOGRAPHIC_COLUMNS

    msp_pipe = Pipeline([
        ("prevalence_filter", PrevalenceFilter(min_prevalence=min_prevalence)),
        ("log_transform", Log10Pseudocount(pseudocount=pseudocount)),
        ("scaler", StandardScaler()),
    ])

    demo_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("msp", msp_pipe, msp_columns),
            ("demo", demo_pipe, demo_columns),
        ],
        remainder="drop",
    )

    clf_kwargs: dict[str, Any] = {
        "penalty": penalty,
        "C": C,
        "solver": solver,
        "max_iter": max_iter,
        "random_state": random_state,
        "class_weight": class_weight,
    }

    full_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(**clf_kwargs)),
    ])
    return full_pipeline


def build_demographics_only_pipeline(
    demo_columns: list[str] | None = None,
    C: float = 0.5,
    penalty: str = "l1",
    solver: str = "saga",
    max_iter: int = 1500,
    random_state: int = 42,
    class_weight: str | None = "balanced",
) -> Pipeline:
    """Build Demographics-Only Baseline Pipeline to expose confounding."""
    if demo_columns is None:
        demo_columns = DEMOGRAPHIC_COLUMNS

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            penalty=penalty,
            C=C,
            solver=solver,
            max_iter=max_iter,
            random_state=random_state,
            class_weight=class_weight,
        )),
    ])
    return pipeline


def build_random_forest_pipeline(
    msp_columns: list[str],
    n_estimators: int = 100,
    max_depth: int = 10,
    min_prevalence: float = 0.05,
    pseudocount: float = 1e-6,
    random_state: int = 42,
    n_jobs: int = 2,
    class_weight: str | None = "balanced",
) -> Pipeline:
    """Build Random Forest Comparator Pipeline on MSP signals."""
    msp_pipe = Pipeline([
        ("prevalence_filter", PrevalenceFilter(min_prevalence=min_prevalence)),
        ("log_transform", Log10Pseudocount(pseudocount=pseudocount)),
        ("scaler", StandardScaler()),
    ])

    preprocessor = ColumnTransformer(
        transformers=[("msp", msp_pipe, msp_columns)],
        remainder="drop",
    )

    rf_pipe = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=n_jobs,
            class_weight=class_weight,
        )),
    ])
    return rf_pipe
