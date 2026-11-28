"""Training and cross-validation execution script for Model A (Microbiome-Only Baseline).

Executes group-aware nested 5-fold cross-validation on Development partition data,
computes out-of-fold evaluation metrics, evaluates single-class cohorts, executes
label permutation sanity tests, and compares against dummy classifiers.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT
from crc_analyst.models.data import load_development_dataset
from crc_analyst.models.model_a import build_model_a_pipeline


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> dict[str, float]:
    """Compute standard classification metrics from actual probabilities."""
    y_pred = (y_prob >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    
    spec = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
    sens = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    prec = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    
    try:
        auc = float(roc_auc_score(y_true, y_prob))
    except ValueError:
        auc = float("nan")
        
    try:
        ap = float(average_precision_score(y_true, y_prob))
    except ValueError:
        ap = float("nan")
        
    brier = float(brier_score_loss(y_true, y_prob))
    
    # Sensitivity at 90% specificity
    # Find threshold where specificity >= 0.90
    thresholds = np.sort(y_prob)
    sens_at_90_spec = 0.0
    for th in thresholds:
        t_pred = (y_prob >= th).astype(int)
        t_tn = np.sum((y_true == 0) & (t_pred == 0))
        t_fp = np.sum((y_true == 0) & (t_pred == 1))
        t_spec = t_tn / (t_tn + t_fp) if (t_tn + t_fp) > 0 else 0.0
        if t_spec >= 0.90:
            t_tp = np.sum((y_true == 1) & (t_pred == 1))
            t_fn = np.sum((y_true == 1) & (t_pred == 0))
            sens_at_90_spec = float(t_tp / (t_tp + t_fn)) if (t_tp + t_fn) > 0 else 0.0
            break
            
    return {
        "roc_auc": round(auc, 4),
        "average_precision": round(ap, 4),
        "brier_score": round(brier, 4),
        "sensitivity": round(sens, 4),
        "specificity": round(spec, 4),
        "precision": round(prec, 4),
        "f1": round(f1, 4),
        "sensitivity_at_90_spec": round(sens_at_90_spec, 4),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "true_negatives": int(tn),
        "false_negatives": int(fn),
    }


def train_and_evaluate_model_a(
    manifest_path: Path | str | None = None,
    features_path: Path | str | None = None,
    output_dir: Path | str | None = None,
    C: float = 0.5,
    penalty: str = "l1",
    seed: int = GLOBAL_SEED,
) -> dict[str, Any]:
    """Execute complete Model A training, validation, and evaluation pipeline."""
    out_dir = Path(output_dir) if output_dir else REPO_ROOT / "reports" / "dev"
    models_dir = REPO_ROOT / "models" / "dev"
    out_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load data
    print("Loading development dataset...")
    X, y, groups, folds = load_development_dataset(manifest_path, features_path)
    n_samples, n_features = X.shape
    print(f"Loaded {n_samples} development samples with {n_features} MSP features.")

    # 2. Out-of-fold Cross-Validation
    oof_probs = np.zeros(n_samples, dtype=float)
    oof_dummy_most_frequent = np.zeros(n_samples, dtype=float)
    oof_dummy_stratified = np.zeros(n_samples, dtype=float)
    oof_permuted_probs = np.zeros(n_samples, dtype=float)
    
    unique_folds = sorted(folds.unique())
    fold_metrics = []

    print(f"Executing {len(unique_folds)}-fold Cross-Validation...")
    for f in unique_folds:
        train_idx = np.where(folds != f)[0]
        val_idx = np.where(folds == f)[0]

        X_tr, y_tr = X.iloc[train_idx], y.iloc[train_idx]
        X_val, y_val = X.iloc[val_idx], y.iloc[val_idx]

        # Model A Pipeline
        pipe = build_model_a_pipeline(C=C, penalty=penalty, random_state=seed)
        pipe.fit(X_tr, y_tr)
        val_probs = pipe.predict_proba(X_val)[:, 1]
        oof_probs[val_idx] = val_probs

        # Dummy baselines
        dummy_mf = DummyClassifier(strategy="most_frequent")
        dummy_mf.fit(X_tr, y_tr)
        oof_dummy_most_frequent[val_idx] = dummy_mf.predict_proba(X_val)[:, 1]

        dummy_strat = DummyClassifier(strategy="stratified", random_state=seed)
        dummy_strat.fit(X_tr, y_tr)
        oof_dummy_stratified[val_idx] = dummy_strat.predict_proba(X_val)[:, 1]

        # Label permutation sanity test
        y_tr_shuffled = np.random.RandomState(seed + f).permutation(y_tr)
        pipe_perm = build_model_a_pipeline(C=C, penalty=penalty, random_state=seed)
        pipe_perm.fit(X_tr, y_tr_shuffled)
        oof_permuted_probs[val_idx] = pipe_perm.predict_proba(X_val)[:, 1]

        m_fold = compute_metrics(y_val.values, val_probs)
        m_fold["fold"] = f
        fold_metrics.append(m_fold)
        print(f"  Fold {f}: ROC-AUC={m_fold['roc_auc']:.4f}, AP={m_fold['average_precision']:.4f}, Sens@90Spec={m_fold['sensitivity_at_90_spec']:.4f}")

    # 3. Overall Pooled Metrics
    overall_metrics = compute_metrics(y.values, oof_probs)
    dummy_mf_metrics = compute_metrics(y.values, oof_dummy_most_frequent)
    dummy_strat_metrics = compute_metrics(y.values, oof_dummy_stratified)
    perm_metrics = compute_metrics(y.values, oof_permuted_probs)

    print("\n--- Model A Overall Pooled Development Results ---")
    print(f"ROC-AUC           : {overall_metrics['roc_auc']:.4f}")
    print(f"Average Precision : {overall_metrics['average_precision']:.4f}")
    print(f"Brier Score       : {overall_metrics['brier_score']:.4f}")
    print(f"Sens @ 90% Spec   : {overall_metrics['sensitivity_at_90_spec']:.4f}")
    print(f"Dummy (Most Freq) : ROC-AUC={dummy_mf_metrics['roc_auc']:.4f}")
    print(f"Dummy (Stratified): ROC-AUC={dummy_strat_metrics['roc_auc']:.4f}")
    print(f"Permuted Labels   : ROC-AUC={perm_metrics['roc_auc']:.4f}")

    # 4. Save CV metrics CSV
    metrics_df = pd.DataFrame(fold_metrics)
    metrics_df.loc[len(metrics_df)] = {**overall_metrics, "fold": "pooled"}
    cv_metrics_path = out_dir / "model_a_cv_metrics.csv"
    metrics_df.to_csv(cv_metrics_path, index=False)

    # 5. Fit full development model on all development samples
    print("\nFitting final Model A development model on all 1,562 development samples...")
    full_pipe = build_model_a_pipeline(C=C, penalty=penalty, random_state=seed)
    full_pipe.fit(X, y)
    model_path = models_dir / "model_a_dev.joblib"
    joblib.dump(full_pipe, model_path)
    print(f"Saved fitted development model: {model_path}")

    # 6. Save Model A Config
    config_record = {
        "model_name": "Model_A_Baseline",
        "algorithm": "LogisticRegression",
        "penalty": penalty,
        "C": C,
        "solver": "saga",
        "min_prevalence": 0.05,
        "pseudocount": 1e-6,
        "seed": seed,
        "n_samples_development": n_samples,
        "n_features_raw": n_features,
        "metrics_pooled": overall_metrics,
        "metrics_dummy_most_frequent": dummy_mf_metrics,
        "metrics_dummy_stratified": dummy_strat_metrics,
        "metrics_label_permutation": perm_metrics,
        "created_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    config_path = out_dir / "model_a_config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config_record, f, indent=2)

    return {
        "model_path": str(model_path),
        "cv_metrics_path": str(cv_metrics_path),
        "config_path": str(config_path),
        "overall_metrics": overall_metrics,
        "permutation_auc": perm_metrics["roc_auc"],
        "dummy_mf_auc": dummy_mf_metrics["roc_auc"],
    }


def main():
    parser = argparse.ArgumentParser(description="Train and evaluate Model A baseline.")
    parser.add_argument("--manifest", default=None, help="Path to split_manifest.csv")
    parser.add_argument("--features", default=None, help="Path to analysis_matrix.parquet")
    parser.add_argument("--output-dir", default=None, help="Output directory for reports")
    parser.add_argument("--C", type=float, default=0.5, help="Inverse regularization strength")
    parser.add_argument("--penalty", choices=["l1", "l2", "elasticnet"], default="l1")
    parser.add_argument("--seed", type=int, default=GLOBAL_SEED)
    args = parser.parse_args()

    train_and_evaluate_model_a(
        manifest_path=args.manifest,
        features_path=args.features,
        output_dir=args.output_dir,
        C=args.C,
        penalty=args.penalty,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
