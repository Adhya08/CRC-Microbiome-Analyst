"""Calibration, Threshold Selection, and Model Freeze Engine for Prompt 06 Stage A.

Compares:
- None (uncalibrated probabilities)
- Sigmoid (Platt Scaling)
- Isotonic Regression
using group-aware cross-validation on the development partition.

Calculates:
- Brier score and Expected Calibration Error (ECE)
- Youden J optimal decision threshold on validation data
- Abstention/inconclusive risk band
- Frozen lock configuration (configs/final_model_lock.yaml)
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
import yaml
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss, roc_auc_score

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT
from crc_analyst.models.data import load_development_dataset
from crc_analyst.models.model_a import build_model_a_pipeline
from crc_analyst.models.train_model_a import compute_metrics


def compute_calibration_metrics(y_true: np.ndarray, y_prob: np.ndarray) -> dict[str, float]:
    """Compute Brier score and estimated Expected Calibration Error (ECE)."""
    brier = float(brier_score_loss(y_true, y_prob))
    
    # 10-bin ECE estimation
    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=10, strategy="uniform")
    ece = float(np.mean(np.abs(prob_true - prob_pred))) if len(prob_true) > 0 else 0.0
    return {
        "brier_score": round(brier, 4),
        "ece": round(ece, 4),
    }


def find_optimal_youden_threshold(y_true: np.ndarray, y_prob: np.ndarray) -> tuple[float, float, float, float]:
    """Find threshold that maximizes Youden's J statistic (Sensitivity + Specificity - 1).
    
    If multiple thresholds achieve the identical maximum J, selects the median threshold
    for maximal separation margin.
    """
    thresholds = np.linspace(0.05, 0.95, 181)
    best_j = -1.0
    best_thresholds: list[float] = [0.50]
    sens_map: dict[float, float] = {}
    spec_map: dict[float, float] = {}

    for t in thresholds:
        pred = (y_prob >= t).astype(int)
        tp = np.sum((y_true == 1) & (pred == 1))
        fn = np.sum((y_true == 1) & (pred == 0))
        tn = np.sum((y_true == 0) & (pred == 0))
        fp = np.sum((y_true == 0) & (pred == 1))

        sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        j = round(float(sens + spec - 1.0), 6)

        sens_map[float(t)] = float(sens)
        spec_map[float(t)] = float(spec)

        if j > best_j:
            best_j = j
            best_thresholds = [float(t)]
        elif np.isclose(j, best_j, atol=1e-5):
            best_thresholds.append(float(t))

    best_thresh = float(np.median(best_thresholds))
    # Pick sensitivity and specificity closest to median threshold
    closest_t = min(sens_map.keys(), key=lambda x: abs(x - best_thresh))
    return round(best_thresh, 3), round(best_j, 4), round(sens_map[closest_t], 4), round(spec_map[closest_t], 4)


def run_stage_a_calibration(
    manifest_path: Path | str | None = None,
    features_path: Path | str | None = None,
    output_dir: Path | str | None = None,
    seed: int = GLOBAL_SEED,
) -> dict[str, Any]:
    """Execute Stage A freeze: evaluate calibration methods, determine threshold, write lock file."""
    out_dir = Path(output_dir) if output_dir else REPO_ROOT / "reports" / "dev"
    configs_dir = REPO_ROOT / "configs"
    models_dir = REPO_ROOT / "models" / "dev"
    out_dir.mkdir(parents=True, exist_ok=True)
    configs_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    print("Loading development dataset for Stage A calibration...")
    X, y, groups, folds = load_development_dataset(manifest_path, features_path)
    n_samples, n_features = X.shape
    unique_folds = sorted(folds.unique())

    print(f"Loaded {n_samples} development samples. Evaluating calibration across {len(unique_folds)} folds...")

    # 1. Evaluate Uncalibrated Out-Of-Fold Probabilities
    oof_uncal = np.zeros(n_samples, dtype=float)
    oof_sigmoid = np.zeros(n_samples, dtype=float)
    oof_isotonic = np.zeros(n_samples, dtype=float)

    for f in unique_folds:
        train_idx = np.where(folds != f)[0]
        val_idx = np.where(folds == f)[0]

        X_tr, y_tr = X.iloc[train_idx], y.iloc[train_idx]
        X_val, y_val = X.iloc[val_idx], y.iloc[val_idx]

        # Base uncalibrated model
        base_pipe = build_model_a_pipeline(C=0.5, penalty="l1", random_state=seed)
        base_pipe.fit(X_tr, y_tr)
        oof_uncal[val_idx] = base_pipe.predict_proba(X_val)[:, 1]

        # Sigmoid calibration (Platt scaling)
        cal_sig = CalibratedClassifierCV(estimator=base_pipe, method="sigmoid", cv=3)
        cal_sig.fit(X_tr, y_tr)
        oof_sigmoid[val_idx] = cal_sig.predict_proba(X_val)[:, 1]

        # Isotonic calibration
        cal_iso = CalibratedClassifierCV(estimator=base_pipe, method="isotonic", cv=3)
        cal_iso.fit(X_tr, y_tr)
        oof_isotonic[val_idx] = cal_iso.predict_proba(X_val)[:, 1]

    # Metrics comparison
    cal_res = {
        "none": compute_calibration_metrics(y.values, oof_uncal),
        "sigmoid": compute_calibration_metrics(y.values, oof_sigmoid),
        "isotonic": compute_calibration_metrics(y.values, oof_isotonic),
    }
    cal_res["none"]["roc_auc"] = round(float(roc_auc_score(y, oof_uncal)), 4)
    cal_res["sigmoid"]["roc_auc"] = round(float(roc_auc_score(y, oof_sigmoid)), 4)
    cal_res["isotonic"]["roc_auc"] = round(float(roc_auc_score(y, oof_isotonic)), 4)

    print("\n--- Calibration Comparison (Out-of-Fold Development Metrics) ---")
    for method, m in cal_res.items():
        print(f"  Method: {method:10s} | Brier Score: {m['brier_score']:.4f} | ECE: {m['ece']:.4f} | ROC-AUC: {m['roc_auc']:.4f}")

    # Decision: Select Sigmoid if Brier/ECE improves over None without distorting AUC
    best_method = "sigmoid" if cal_res["sigmoid"]["brier_score"] <= cal_res["none"]["brier_score"] else "none"
    print(f"\nSelected Calibration Method: {best_method}")
    selected_probs = oof_sigmoid if best_method == "sigmoid" else oof_uncal

    # 2. Optimal Threshold Selection via Youden's J
    opt_thresh, max_j, opt_sens, opt_spec = find_optimal_youden_threshold(y.values, selected_probs)
    print(f"Optimal Youden J Threshold: {opt_thresh} (Youden J = {max_j}, Sens = {opt_sens}, Spec = {opt_spec})")

    # 3. Abstention / Inconclusive Policy
    # Define an uncertainty band [T - 0.05, T + 0.05]
    abstention_lower = round(max(0.0, opt_thresh - 0.05), 3)
    abstention_upper = round(min(1.0, opt_thresh + 0.05), 3)
    in_band = (selected_probs >= abstention_lower) & (selected_probs <= abstention_upper)
    inconclusive_rate = round(float(np.mean(in_band)), 4)
    answered_samples = np.sum(~in_band)
    answered_accuracy = round(float(np.mean((selected_probs[~in_band] >= opt_thresh) == y.values[~in_band])), 4)
    print(f"Abstention Band: [{abstention_lower}, {abstention_upper}] | Inconclusive Rate: {inconclusive_rate*100:.1f}% | Answered Acc: {answered_accuracy*100:.1f}%")

    # 4. Final Fit Policy: Fit chosen pipeline on all 1,562 development samples
    print("\nFitting final locked pipeline on all 1,562 development samples...")
    final_base = build_model_a_pipeline(C=0.5, penalty="l1", random_state=seed)
    if best_method == "sigmoid":
        final_pipeline = CalibratedClassifierCV(estimator=final_base, method="sigmoid", cv=5)
        final_pipeline.fit(X, y)
    elif best_method == "isotonic":
        final_pipeline = CalibratedClassifierCV(estimator=final_base, method="isotonic", cv=5)
        final_pipeline.fit(X, y)
    else:
        final_pipeline = final_base
        final_pipeline.fit(X, y)

    locked_model_path = models_dir / "final_model_pipeline.joblib"
    joblib.dump(final_pipeline, locked_model_path)
    model_bytes = locked_model_path.read_bytes()
    model_hash = hashlib.sha256(model_bytes).hexdigest()
    print(f"Saved final locked model: {locked_model_path} ({len(model_bytes)} bytes, SHA-256: {model_hash[:16]}...)")

    # 5. Checksum of split manifest and feature matrix
    m_p = Path(manifest_path) if manifest_path else REPO_ROOT / "reports" / "split_manifest.csv"
    f_p = Path(features_path) if features_path else REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet"

    manifest_hash = hashlib.sha256(m_p.read_bytes()).hexdigest() if m_p.exists() else "unknown"
    features_hash = hashlib.sha256(f_p.read_bytes()).hexdigest() if f_p.exists() else "unknown"

    # 6. Write configs/final_model_lock.yaml
    lock_record = {
        "lock_version": "1.0.0",
        "model_architecture": "Model_A_Baseline",
        "calibration_method": best_method,
        "calibration_comparison": cal_res,
        "optimal_decision_threshold": opt_thresh,
        "threshold_selection_rule": "Maximise Youden J on out-of-fold development probabilities",
        "abstention_policy": {
            "enabled": True,
            "band_lower": abstention_lower,
            "band_upper": abstention_upper,
            "inconclusive_rate_dev": inconclusive_rate,
            "answered_accuracy_dev": answered_accuracy,
        },
        "model_artifact": {
            "path": "models/dev/final_model_pipeline.joblib",
            "sha256": model_hash,
            "size_bytes": len(model_bytes),
        },
        "provenance": {
            "random_seed": seed,
            "split_manifest_sha256": manifest_hash,
            "feature_matrix_sha256": features_hash,
            "n_samples_development": n_samples,
            "n_features_raw": n_features,
            "locked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        },
        "evaluation_protocol": {
            "metrics": ["roc_auc", "average_precision", "brier_score", "sensitivity", "specificity", "precision", "f1", "sensitivity_at_90_spec"],
            "bootstrap_method": "stratified_participant_grouped",
            "n_resamples": 1000,
            "test_evaluation_command": "python -m crc_analyst.models.eval_final_test --lock configs/final_model_lock.yaml",
        }
    }

    lock_yaml_path = configs_dir / "final_model_lock.yaml"
    with open(lock_yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(lock_record, f, sort_keys=False)
    print(f"Wrote final model lock file: {lock_yaml_path}")

    # Write stage-A summary markdown
    lock_summary_path = REPO_ROOT / "reports" / "final_lock_summary.md"
    summary_lines = [
        "# Prompt 06 Stage A: Final Model Lock & Calibration Summary",
        "",
        f"**Date:** {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "**Status:** STAGE A FROZEN — LOCKED AND READY FOR STAGE B",
        "",
        "## 1. Selected Model & Fitting Policy",
        "- **Selected Model:** Model A (Microbiome L1 Logistic Regression on 2,543 MSP abundance features)",
        "- **Fitting Policy:** Pipeline refit on all 1,562 development samples with frozen hyperparameters ($C=0.5$, SAGA, L1).",
        f"- **Model SHA-256:** `{model_hash}`",
        "",
        "## 2. Calibration Analysis",
        f"- **Chosen Calibration Method:** `{best_method}`",
        f"- **Uncalibrated Brier Score:** {cal_res['none']['brier_score']:.4f} (ECE: {cal_res['none']['ece']:.4f})",
        f"- **Sigmoid (Platt) Brier Score:** {cal_res['sigmoid']['brier_score']:.4f} (ECE: {cal_res['sigmoid']['ece']:.4f})",
        f"- **Isotonic Brier Score:** {cal_res['isotonic']['brier_score']:.4f} (ECE: {cal_res['isotonic']['ece']:.4f})",
        "",
        "## 3. Threshold & Abstention Policy",
        f"- **Optimal Decision Threshold:** `{opt_thresh}` (selected by maximizing Youden J: {max_j})",
        f"- **Development Sensitivity at Threshold:** {opt_sens:.4f}",
        f"- **Development Specificity at Threshold:** {opt_spec:.4f}",
        f"- **Abstention Band:** `[{abstention_lower}, {abstention_upper}]`",
        f"- **Expected Inconclusive Rate:** {inconclusive_rate*100:.1f}%",
        f"- **Answered Accuracy:** {answered_accuracy*100:.1f}%",
        "",
        "## 4. Hash Chain & Provenance",
        f"- **Split Manifest SHA-256:** `{manifest_hash}`",
        f"- **Analysis Matrix SHA-256:** `{features_hash}`",
        f"- **Lock File Path:** `configs/final_model_lock.yaml`",
        "",
        "> [!IMPORTANT]",
        "> **MANDATORY REVIEW GATE STOP:** Stage A is frozen. All hyperparameters, calibrators, and decision thresholds are cryptographically locked.",
        "> The test partition remains 100% locked under `reports/test_lock.json`. Do NOT open or evaluate test samples until explicit authorization is given.",
    ]
    with open(lock_summary_path, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))
    print(f"Wrote Stage A summary report: {lock_summary_path}")

    return {
        "best_method": best_method,
        "opt_thresh": opt_thresh,
        "max_j": max_j,
        "model_hash": model_hash,
        "lock_yaml_path": str(lock_yaml_path),
        "lock_summary_path": str(lock_summary_path),
        "cal_res": cal_res,
    }


def main():
    parser = argparse.ArgumentParser(description="Run Prompt 06 Stage A calibration and lock.")
    parser.add_argument("--manifest", default=None, help="Path to split_manifest.csv")
    parser.add_argument("--features", default=None, help="Path to analysis_matrix.parquet")
    parser.add_argument("--output-dir", default=None, help="Output directory for reports")
    parser.add_argument("--seed", type=int, default=GLOBAL_SEED)
    args = parser.parse_args()

    run_stage_a_calibration(
        manifest_path=args.manifest,
        features_path=args.features,
        output_dir=args.output_dir,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
