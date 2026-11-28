"""Model A: Baseline regularized logistic regression on microbiome features.

Implements all learned transformations inside a Scikit-Learn Pipeline:
1. PrevalenceFilter: selects MSP taxa present in >= 5% of training samples.
2. Log10Pseudocount: applies log10(x + 1e-6) transformation.
3. StandardScaler: zero-mean unit-variance scaling fitted on training fold.
4. LogisticRegression: L1/ElasticNet/L2 penalized generalized linear model.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


class PrevalenceFilter:
    """Selects features present above a minimum prevalence threshold in training data.
    
    Compatible with Scikit-Learn Transformer API.
    """
    def __init__(self, min_prevalence: float = 0.05):
        self.min_prevalence = min_prevalence
        self.selected_features_: list[str] = []

    def fit(self, X: pd.DataFrame | np.ndarray, y: Any = None) -> PrevalenceFilter:
        if isinstance(X, pd.DataFrame):
            prevalence = (X > 0).mean(axis=0)
            self.selected_features_ = prevalence[prevalence >= self.min_prevalence].index.tolist()
            if not self.selected_features_:
                # Fallback: keep top 10 most prevalent taxa
                self.selected_features_ = prevalence.nlargest(10).index.tolist()
        else:
            prev = (X > 0).mean(axis=0)
            indices = np.where(prev >= self.min_prevalence)[0]
            if len(indices) == 0:
                indices = np.argsort(prev)[-10:]
            self.selected_features_ = [str(i) for i in indices]
        return self

    def transform(self, X: pd.DataFrame | np.ndarray) -> pd.DataFrame | np.ndarray:
        if isinstance(X, pd.DataFrame):
            return X[self.selected_features_]
        indices = [int(i) for i in self.selected_features_]
        return X[:, indices]

    def fit_transform(self, X: pd.DataFrame | np.ndarray, y: Any = None) -> pd.DataFrame | np.ndarray:
        return self.fit(X, y).transform(X)

    def get_params(self, deep: bool = True) -> dict[str, Any]:
        return {"min_prevalence": self.min_prevalence}

    def set_params(self, **params: Any) -> PrevalenceFilter:
        for k, v in params.items():
            setattr(self, k, v)
        return self


class Log10Pseudocount:
    """Applies log10(x + epsilon) transformation.
    
    Default epsilon = 1e-6 (justified by minimum observed non-zero relative abundance).
    """
    def __init__(self, pseudocount: float = 1e-6):
        self.pseudocount = pseudocount

    def fit(self, X: Any, y: Any = None) -> Log10Pseudocount:
        return self

    def transform(self, X: pd.DataFrame | np.ndarray) -> pd.DataFrame | np.ndarray:
        if isinstance(X, pd.DataFrame):
            return np.log10(X + self.pseudocount)
        return np.log10(np.asarray(X, dtype=np.float32) + self.pseudocount)

    def fit_transform(self, X: Any, y: Any = None) -> Any:
        return self.fit(X, y).transform(X)

    def get_params(self, deep: bool = True) -> dict[str, Any]:
        return {"pseudocount": self.pseudocount}

    def set_params(self, **params: Any) -> Log10Pseudocount:
        for k, v in params.items():
            setattr(self, k, v)
        return self


def build_model_a_pipeline(
    penalty: str = "l1",
    C: float = 1.0,
    l1_ratio: float | None = None,
    min_prevalence: float = 0.05,
    pseudocount: float = 1e-6,
    solver: str = "saga",
    max_iter: int = 1500,
    random_state: int = 42,
    class_weight: str | None = "balanced",
) -> Any:
    """Build Scikit-Learn Pipeline for Model A."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    clf_kwargs: dict[str, Any] = {
        "penalty": penalty,
        "C": C,
        "solver": solver,
        "max_iter": max_iter,
        "random_state": random_state,
        "class_weight": class_weight,
    }
    if penalty == "elasticnet":
        clf_kwargs["l1_ratio"] = 0.5 if l1_ratio is None else l1_ratio

    pipeline = Pipeline([
        ("prevalence_filter", PrevalenceFilter(min_prevalence=min_prevalence)),
        ("log_transform", Log10Pseudocount(pseudocount=pseudocount)),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(**clf_kwargs)),
    ])
    return pipeline
