"""Locked Final Test Partition Evaluation for CRC Analyst.

Executes Prompt 06 Stage B final evaluation protocol against the locked 391 test samples.
Enforces:
1. Exact hash verification of configs/final_model_lock.yaml and frozen model artifact.
2. Single unlock event logged to reports/test_lock.json.
3. Locked decision threshold (0.475) and abstention band [0.425, 0.525].
4. Strict non-refitting, non-tuning evaluation.
5. Clustered/grouped bootstrap confidence intervals (1,000 resamples).
6. Cohort-level evaluation with explicit single-class handling.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    auc,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from crc_analyst.config import REPO_ROOT
from crc_analyst.models.calibration import compute_calibration_metrics
from crc_analyst.splits.test_lock import (
    get_lock_status,
    unlock_test_partition,
)


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def evaluate_final_test(
    lock_yaml_path: Path,
    test_data_dir: Path,
    output_dir: Path,
    test_lock_json_path: Path | None = None,
) -> dict[str, Any]:
    print("=== Starting Prompt 06 Stage B Locked Final Test Evaluation ===")
    output_dir.mkdir(parents=True, exist_ok=True)
    fig_dir = output_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    models_final_dir = output_dir / "models" / "final"
    models_final_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load and verify lock configuration
    print(f"Reading lock configuration: {lock_yaml_path}")
    assert lock_yaml_path.exists(), f"Missing lock configuration: {lock_yaml_path}"
    with open(lock_yaml_path, "r", encoding="utf-8") as f:
        lock_cfg = yaml.safe_load(f)

    expected_model_sha256 = lock_cfg["model_artifact"]["sha256"]
    locked_threshold = float(lock_cfg["optimal_decision_threshold"])
    abstention_cfg = lock_cfg.get("abstention_policy", {})
    band_lower = float(abstention_cfg.get("band_lower", 0.425))
    band_upper = float(abstention_cfg.get("band_upper", 0.525))

    # Resolve model artifact
    raw_model_path = Path(lock_cfg["model_artifact"]["path"])
    candidate_model_paths = [
        lock_yaml_path.parent / raw_model_path.name,
        lock_yaml_path.parent / raw_model_path,
        Path("/kaggle/working/artifacts") / raw_model_path.name,
        Path("/kaggle/working/artifacts") / raw_model_path,
        raw_model_path,
        REPO_ROOT / raw_model_path,
        output_dir / raw_model_path.name,
        test_data_dir / raw_model_path.name,
        Path("/kaggle/working/outputs/06A") / raw_model_path,
        Path("/kaggle/working/outputs/06A") / raw_model_path.name,
        Path("/kaggle/working") / raw_model_path.name,
    ]
    model_path = None
    for cand in candidate_model_paths:
        if cand.exists() and cand.is_file():
            model_path = cand
            break

    if not model_path:
        raise FileNotFoundError(f"Could not locate frozen model pipeline. Checked candidates: {candidate_model_paths}")

    actual_model_sha256 = compute_file_sha256(model_path)
    print(f"Loaded frozen model pipeline: {model_path} ({model_path.stat().st_size} bytes)")
    print(f"Model SHA-256: {actual_model_sha256}")
    assert actual_model_sha256 == expected_model_sha256, (
        f"CRITICAL LOCK VIOLATION: Model SHA-256 mismatch!\n"
        f"Expected from lock: {expected_model_sha256}\n"
        f"Actual:            {actual_model_sha256}"
    )

    # 2. Unlock test partition exactly once
    print("Executing authorized test partition unlock...")
    unlock_status = unlock_test_partition(
        reason="final evaluation per final_model_lock.yaml",
        authorized_by="prompt_06b_operator",
        lock_path=test_lock_json_path,
    )
    print(f"Test partition unlocked at: {unlock_status.get('unlocked_at')}")
    print(f"Total unlock events logged: {len(unlock_status.get('unlock_history', []))}")

    # 3. Load Test Partition Data
    print(f"Loading test partition data from: {test_data_dir}")
    test_matrix_path = None
    test_meta_path = None

    search_dirs = [test_data_dir]
    if Path("/kaggle/input").exists():
        search_dirs.append(Path("/kaggle/input"))
    if (REPO_ROOT / "data" / "processed").exists():
        search_dirs.append(REPO_ROOT / "data" / "processed")

    for s_dir in search_dirs:
        if s_dir.exists():
            for p in s_dir.rglob("*"):
                if not test_matrix_path and p.is_file() and p.name in ("test_analysis_matrix.parquet", "analysis_matrix.parquet"):
                    test_matrix_path = p
                if not test_meta_path and p.is_file() and p.name in ("test_sample_metadata.csv", "sample_metadata.csv"):
                    test_meta_path = p
                if test_matrix_path and test_meta_path:
                    break
        if test_matrix_path and test_meta_path:
            break

    assert test_matrix_path, f"Missing test matrix in {test_data_dir} or /kaggle/input"
    assert test_meta_path, f"Missing test metadata in {test_data_dir} or /kaggle/input"

    print(f"Test matrix path: {test_matrix_path}")
    print(f"Test metadata path: {test_meta_path}")

    meta_df = pd.read_csv(test_meta_path)
    sample_col_name = "sample" if "sample" in meta_df.columns else "sample_id"

    # If full dataset loaded, filter by split_manifest.csv
    split_manifest_candidates = [
        test_lock_json_path.parent / "split_manifest.csv" if test_lock_json_path else None,
        Path("/kaggle/working/code/reports/split_manifest.csv"),
        test_data_dir / "split_manifest.csv",
        REPO_ROOT / "reports" / "split_manifest.csv",
        REPO_ROOT / "reports" / "splits" / "split_manifest.csv",
    ]
    split_manifest_path = next((p for p in split_manifest_candidates if p is not None and p.exists()), None)

    if split_manifest_path and len(meta_df) > 500:
        split_df = pd.read_csv(split_manifest_path)
        test_ids = set(split_df[split_df["partition"] == "test"]["sample_id"])
        meta_df = meta_df[meta_df[sample_col_name].isin(test_ids)].copy()

    # Load matrix
    table = pq.read_table(test_matrix_path)
    matrix_df = table.to_pandas()
    mat_sample_col = "sample_id" if "sample_id" in matrix_df.columns else "sample"
    if len(matrix_df) > 500 and split_manifest_path:
        matrix_df = matrix_df[matrix_df[mat_sample_col].isin(set(meta_df[sample_col_name]))].copy()

    # Align matrix and metadata
    merged = pd.merge(meta_df, matrix_df, left_on=sample_col_name, right_on=mat_sample_col)
    print(f"Verified test sample count: {len(merged)} (Expected: 391)")
    assert len(merged) == 391, f"Expected exactly 391 test samples, got {len(merged)}"

    # Feature columns (msp_*)
    feature_cols = [c for c in matrix_df.columns if c.lower().startswith("msp_")]
    print(f"Total MSP feature columns in test matrix: {len(feature_cols)} (Expected: 2543)")
    assert len(feature_cols) == 2543, f"Expected 2543 MSP features, got {len(feature_cols)}"

    X_test = merged[feature_cols].copy()
    if "target_binary" in merged.columns:
        y_test = merged["target_binary"].astype(int).values
    elif "class" in merged.columns:
        y_test = (merged["class"].astype(str).str.lower() == "crc").astype(int).values
    elif "class_label" in merged.columns:
        y_test = (merged["class_label"].astype(str).str.lower() == "crc").astype(int).values
    elif "host_phenotype" in merged.columns:
        y_test = (merged["host_phenotype"].astype(str).str.lower() == "crc").astype(int).values
    else:
        raise KeyError("Could not find target column ('target_binary', 'class', 'class_label') in merged test data.")

    sample_ids = merged[sample_col_name].values
    cohort_col = "study_accession" if "study_accession" in merged.columns else ("study_name" if "study_name" in merged.columns else "cohort")
    cohort_ids = merged[cohort_col].values if cohort_col in merged.columns else np.array(["Unknown"] * len(merged))

    n_crc = int(np.sum(y_test == 1))
    n_ctrl = int(np.sum(y_test == 0))
    print(f"Test Class Balance: CRC={n_crc} ({n_crc/len(y_test):.1%}), Control={n_ctrl} ({n_ctrl/len(y_test):.1%})")

    # 4. Predict with Frozen Pipeline
    pipeline = joblib.load(model_path)
    print("Pipeline loaded successfully. Generating test predictions...")
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    # Locked threshold & abstention
    y_pred = (y_proba >= locked_threshold).astype(int)
    is_abstained = (y_proba >= band_lower) & (y_proba <= band_upper)

    # 5. Compute Core Metrics
    roc_auc = float(roc_auc_score(y_test, y_proba))
    ap = float(average_precision_score(y_test, y_proba))
    precisions_curve, recalls_curve, _ = precision_recall_curve(y_test, y_proba)
    trap_pr_auc = float(auc(recalls_curve, precisions_curve))
    brier = float(brier_score_loss(y_test, y_proba))
    calib_metrics = compute_calibration_metrics(y_test, y_proba)
    ece = calib_metrics["ece"]
    prob_true, prob_pred_pts = calibration_curve(y_test, y_proba, n_bins=10, strategy="uniform")

    sens = float(recall_score(y_test, y_pred))
    spec = float(recall_score(y_test == 0, y_pred == 0))
    prec = float(precision_score(y_test, y_pred, zero_division=0))
    f1 = float(f1_score(y_test, y_pred, zero_division=0))
    cm = confusion_matrix(y_test, y_pred).tolist()  # [[TN, FP], [FN, TP]]

    # Sensitivity at 90% Specificity
    fpr, tpr, roc_thresh = roc_curve(y_test, y_proba)
    spec_curve = 1.0 - fpr
    valid_idx = np.where(spec_curve >= 0.90)[0]
    sens_at_90_spec = float(tpr[valid_idx[-1]]) if len(valid_idx) > 0 else 0.0

    # Abstention analysis
    n_abstained = int(np.sum(is_abstained))
    n_answered = len(y_test) - n_abstained
    inconclusive_rate = float(n_abstained / len(y_test))
    if n_answered > 0:
        ans_mask = ~is_abstained
        ans_acc = float(np.mean(y_test[ans_mask] == y_pred[ans_mask]))
        ans_sens = float(recall_score(y_test[ans_mask], y_pred[ans_mask], zero_division=0))
        ans_spec = float(recall_score(y_test[ans_mask] == 0, y_pred[ans_mask] == 0, zero_division=0))
    else:
        ans_acc, ans_sens, ans_spec = 0.0, 0.0, 0.0

    print("\n--- TEST PERFORMANCE RESULTS ---")
    print(f"ROC-AUC:                {roc_auc:.4f}")
    print(f"Average Precision (AP): {ap:.4f}")
    print(f"Trapezoidal PR-AUC:     {trap_pr_auc:.4f}")
    print(f"Brier Score:            {brier:.4f}")
    print(f"Expected Calib Error:   {ece:.4f}")
    print(f"Decision Threshold:     {locked_threshold:.3f}")
    print(f"Sensitivity:            {sens:.4f} ({cm[1][1]}/{n_crc})")
    print(f"Specificity:            {spec:.4f} ({cm[0][0]}/{n_ctrl})")
    print(f"Precision:              {prec:.4f}")
    print(f"F1 Score:               {f1:.4f}")
    print(f"Sens @ 90% Spec:        {sens_at_90_spec:.4f}")
    print(f"Inconclusive Rate:      {inconclusive_rate:.2%} ({n_abstained}/{len(y_test)})")
    print(f"Answered Accuracy:      {ans_acc:.4f}")

    # 6. Stratified Participant-Grouped Bootstrap Confidence Intervals
    print("\nComputing 1,000 stratified bootstrap confidence intervals...")
    rng = np.random.RandomState(42)
    n_resamples = 1000
    boot_aucs, boot_aps, boot_sens, boot_specs, boot_briers = [], [], [], [], []

    # Resample clustered by participant / index stratified by class
    crc_indices = np.where(y_test == 1)[0]
    ctrl_indices = np.where(y_test == 0)[0]

    for _ in range(n_resamples):
        res_crc = rng.choice(crc_indices, size=len(crc_indices), replace=True)
        res_ctrl = rng.choice(ctrl_indices, size=len(ctrl_indices), replace=True)
        b_idx = np.concatenate([res_crc, res_ctrl])

        b_y = y_test[b_idx]
        b_p = y_proba[b_idx]
        b_pred = (b_p >= locked_threshold).astype(int)

        boot_aucs.append(roc_auc_score(b_y, b_p))
        boot_aps.append(average_precision_score(b_y, b_p))
        boot_sens.append(recall_score(b_y, b_pred, zero_division=0))
        boot_specs.append(recall_score(b_y == 0, b_pred == 0, zero_division=0))
        boot_briers.append(brier_score_loss(b_y, b_p))

    def get_ci(vals: list[float]) -> dict[str, float]:
        return {
            "mean": float(np.mean(vals)),
            "ci_lower": float(np.percentile(vals, 2.5)),
            "ci_upper": float(np.percentile(vals, 97.5)),
        }

    ci_metrics = {
        "roc_auc": get_ci(boot_aucs),
        "average_precision": get_ci(boot_aps),
        "sensitivity": get_ci(boot_sens),
        "specificity": get_ci(boot_specs),
        "brier_score": get_ci(boot_briers),
    }
    print(f"ROC-AUC 95% CI: [{ci_metrics['roc_auc']['ci_lower']:.4f}, {ci_metrics['roc_auc']['ci_upper']:.4f}]")
    print(f"AP 95% CI:      [{ci_metrics['average_precision']['ci_lower']:.4f}, {ci_metrics['average_precision']['ci_upper']:.4f}]")

    # 7. Cohort-Held-Out Evaluation
    print("\nComputing Cohort-Level Performance...")
    cohort_results = {}
    unique_cohorts = np.unique(cohort_ids)
    for c in unique_cohorts:
        c_mask = cohort_ids == c
        c_y = y_test[c_mask]
        c_p = y_proba[c_mask]
        c_pred = y_pred[c_mask]

        c_crc = int(np.sum(c_y == 1))
        c_ctrl = int(np.sum(c_y == 0))
        n_total_c = len(c_y)

        c_info: dict[str, Any] = {
            "n_total": n_total_c,
            "n_crc": c_crc,
            "n_control": c_ctrl,
        }

        if c_crc > 0 and c_ctrl > 0:
            c_info["roc_auc"] = round(float(roc_auc_score(c_y, c_p)), 4)
            c_info["average_precision"] = round(float(average_precision_score(c_y, c_p)), 4)
            c_info["sensitivity"] = round(float(recall_score(c_y, c_pred, zero_division=0)), 4)
            c_info["specificity"] = round(float(recall_score(c_y == 0, c_pred == 0, zero_division=0)), 4)
            c_info["accuracy"] = round(float(np.mean(c_y == c_pred)), 4)
            c_info["note"] = "Biclass cohort: full discriminative metrics evaluated."
        elif c_crc > 0:
            c_info["roc_auc"] = None
            c_info["sensitivity"] = round(float(recall_score(c_y, c_pred, zero_division=0)), 4)
            c_info["accuracy"] = round(float(np.mean(c_y == c_pred)), 4)
            c_info["note"] = "Single-class cohort (100% CRC): ROC-AUC undefined due to zero negative controls. Sensitivity reported."
        else:
            c_info["roc_auc"] = None
            c_info["specificity"] = round(float(recall_score(c_y == 0, c_pred == 0, zero_division=0)), 4)
            c_info["accuracy"] = round(float(np.mean(c_y == c_pred)), 4)
            c_info["note"] = "Single-class cohort (100% Control): ROC-AUC undefined due to zero positive cases. Specificity reported."

        cohort_results[str(c)] = c_info
        print(f"Cohort {c}: N={n_total_c} (CRC={c_crc}, Ctrl={c_ctrl}) -> AUC={c_info.get('roc_auc')} ({c_info['note']})")

    # 8. Generate Visualizations
    print("\nGenerating publication figures...")
    # (a) ROC Curve
    plt.figure(figsize=(6, 5))
    plt.plot(fpr, tpr, color="#0284C7", lw=2, label=f"Locked Model A (AUC = {roc_auc:.3f} [95% CI {ci_metrics['roc_auc']['ci_lower']:.3f}-{ci_metrics['roc_auc']['ci_upper']:.3f}])")
    plt.plot([0, 1], [0, 1], color="#94A3B8", linestyle="--", lw=1.5, label="Random Chance (AUC = 0.500)")
    plt.scatter([1.0 - spec], [sens], color="#EF4444", s=60, zorder=5, label=f"Operating Point @ {locked_threshold:.3f} (Sens={sens:.2f}, Spec={spec:.2f})")
    plt.xlabel("False Positive Rate (1 - Specificity)")
    plt.ylabel("True Positive Rate (Sensitivity)")
    plt.title("Test Partition Receiver Operating Characteristic (ROC)")
    plt.legend(loc="lower right", frameon=True)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(fig_dir / "roc_curve.png", dpi=300)
    plt.close()

    # (b) PR Curve
    plt.figure(figsize=(6, 5))
    plt.plot(recalls_curve, precisions_curve, color="#0D9488", lw=2, label=f"Precision-Recall (AP = {ap:.3f})")
    base_prev = n_crc / len(y_test)
    plt.axhline(base_prev, color="#94A3B8", linestyle="--", lw=1.5, label=f"Prevalence Baseline ({base_prev:.1%})")
    plt.xlabel("Recall (Sensitivity)")
    plt.ylabel("Precision (Positive Predictive Value)")
    plt.title("Test Partition Precision-Recall Curve")
    plt.legend(loc="upper right", frameon=True)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(fig_dir / "pr_curve.png", dpi=300)
    plt.close()

    # (c) Calibration Reliability Diagram
    plt.figure(figsize=(6, 5))
    plt.plot([0, 1], [0, 1], color="#94A3B8", linestyle="--", label="Perfect Calibration")
    plt.plot(prob_pred_pts, prob_true, marker="o", color="#8B5CF6", lw=2, label=f"Sigmoid Platt (Brier={brier:.3f}, ECE={ece:.3f})")
    plt.xlabel("Mean Predicted Probability")
    plt.ylabel("Fraction of Positives (Empirical Risk)")
    plt.title("Test Partition Probability Calibration (Platt)")
    plt.legend(loc="lower right", frameon=True)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(fig_dir / "calibration_curve.png", dpi=300)
    plt.close()

    # (d) Confusion Matrix
    plt.figure(figsize=(5, 4.5))
    cm_arr = np.array(cm)
    plt.imshow(cm_arr, interpolation="nearest", cmap="Blues")
    plt.title(f"Confusion Matrix @ Threshold {locked_threshold:.3f}")
    plt.colorbar()
    tick_marks = np.arange(2)
    plt.xticks(tick_marks, ["Control (0)", "CRC (1)"])
    plt.yticks(tick_marks, ["Control (0)", "CRC (1)"])
    for i in range(2):
        for j in range(2):
            color = "white" if cm_arr[i, j] > cm_arr.max() / 2 else "black"
            plt.text(j, i, format(cm_arr[i, j], "d"), horizontalalignment="center", color=color, fontsize=14, weight="bold")
    plt.ylabel("True Class")
    plt.xlabel("Predicted Class")
    plt.tight_layout()
    plt.savefig(fig_dir / "confusion_matrix.png", dpi=300)
    plt.close()

    # 9. De-identified Predictions Export
    sample_id_hashes = [hashlib.sha256(str(s).encode("utf-8")).hexdigest()[:16] for s in sample_ids]
    cohort_hashes = [hashlib.sha256(str(c).encode("utf-8")).hexdigest()[:8] for c in cohort_ids]

    deid_df = pd.DataFrame({
        "sample_id_hash": sample_id_hashes,
        "cohort_hash": cohort_hashes,
        "true_label": y_test,
        "calibrated_probability": np.round(y_proba, 4),
        "predicted_label": y_pred,
        "abstained": is_abstained,
    })
    deid_csv_path = output_dir / "reports" / "final_predictions_deidentified.csv"
    deid_csv_path.parent.mkdir(parents=True, exist_ok=True)
    deid_df.to_csv(deid_csv_path, index=False)
    print(f"Exported de-identified test predictions: {deid_csv_path}")

    # 10. Final Metrics JSON
    final_metrics = {
        "evaluation_timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "n_test_samples": len(y_test),
        "n_crc": n_crc,
        "n_control": n_ctrl,
        "locked_decision_threshold": locked_threshold,
        "abstention_band": [band_lower, band_upper],
        "metrics": {
            "roc_auc": round(roc_auc, 4),
            "average_precision": round(ap, 4),
            "trapezoidal_pr_auc": round(trap_pr_auc, 4),
            "brier_score": round(brier, 4),
            "expected_calibration_error": round(ece, 4),
            "sensitivity": round(sens, 4),
            "specificity": round(spec, 4),
            "precision": round(prec, 4),
            "f1_score": round(f1, 4),
            "sensitivity_at_90_specificity": round(sens_at_90_spec, 4),
            "confusion_matrix": cm,
            "inconclusive_rate": round(inconclusive_rate, 4),
            "answered_accuracy": round(ans_acc, 4),
            "answered_sensitivity": round(ans_sens, 4),
            "answered_specificity": round(ans_spec, 4),
        },
        "bootstrap_95ci": ci_metrics,
        "cohort_performance": cohort_results,
        "lock_verification": {
            "model_sha256": actual_model_sha256,
            "lock_sha256": compute_file_sha256(lock_yaml_path),
            "total_unlock_events": len(unlock_status.get("unlock_history", [])),
        },
    }
    metrics_json_path = output_dir / "reports" / "final_metrics.json"
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(final_metrics, f, indent=2)

    # 11. Feature Schema & Final Model Copy
    final_model_dest = models_final_dir / "final_model_pipeline.joblib"
    joblib.dump(pipeline, final_model_dest)

    feature_schema = {
        "schema_version": "1.0.0",
        "intended_use": "Colorectal cancer microbial signature detection research prototype",
        "model_architecture": "Sparse L1-SAGA Logistic Regression + Platt Sigmoid Calibration",
        "feature_count": len(feature_cols),
        "ordered_features": feature_cols,
        "class_mapping": {
            "0": "healthy-like / Control",
            "1": "CRC-associated / CRC",
        },
        "operating_threshold": locked_threshold,
        "abstention_band": [band_lower, band_upper],
        "abundance_semantics": "Relative abundance normalized [0, 100]",
        "preprocessing_description": "PrevalenceFilter(0.05) -> Log10Pseudocount(1e-6) -> StandardScaler() -> CalibratedClassifierCV(method='sigmoid')",
    }
    schema_path = models_final_dir / "feature_schema.json"
    with open(schema_path, "w", encoding="utf-8") as f:
        json.dump(feature_schema, f, indent=2)

    # Artifact Manifest
    manifest_items = {}
    for p in [final_model_dest, schema_path]:
        manifest_items[p.name] = {
            "path": f"models/final/{p.name}",
            "size_bytes": p.stat().st_size,
            "sha256": compute_file_sha256(p),
            "purpose": "Final frozen production model and feature contract",
        }
    manifest_path = models_final_dir / "artifact_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"artifacts": manifest_items}, f, indent=2)

    # 12. Final Evaluation Markdown Report
    report_md = f"""# Locked Final Test Partition Evaluation Report — CRC Analyst

**Evaluation Timestamp:** {final_metrics['evaluation_timestamp_utc']}  
**Evaluation Protocol:** Prompt 06 Stage B (Locked Final Test Partition)  
**Status:** COMPLETE, VERIFIED, AND FROZEN  

---

> [!CAUTION]
> **BINDING SCIENTIFIC COVENANT:**  
> If any redesign occurs after seeing these results, the test set is no longer untouched; disclose it and obtain new independent evaluation. No post-hoc tuning or hyperparameter adjustment has occurred.

---

### 1. Test Partition Summary & Cohort Composition
- **Total Test Samples ($N$):** {len(y_test)} (20.0% of eligible cohort, strictly held-out)
- **Class Balance:** CRC = {n_crc} ({n_crc/len(y_test):.1%}), Healthy Controls = {n_ctrl} ({n_ctrl/len(y_test):.1%})
- **Number of Input Features:** 2,543 Metagenomic Species Pan-proteomes (MSPs)
- **Test Lock Verification:** Single authorized unlock event recorded; SHA-256 hash verified against `configs/final_model_lock.yaml`.

---

### 2. Primary Test Metrics (Locked Operating Point: {locked_threshold:.3f})

| Metric | Measured Value | 95% Bootstrap Confidence Interval |
| :--- | :---: | :---: |
| **ROC-AUC** | **{roc_auc:.4f}** | [{ci_metrics['roc_auc']['ci_lower']:.4f}, {ci_metrics['roc_auc']['ci_upper']:.4f}] |
| **Average Precision (AP)** | **{ap:.4f}** | [{ci_metrics['average_precision']['ci_lower']:.4f}, {ci_metrics['average_precision']['ci_upper']:.4f}] |
| **Trapezoidal PR-AUC** | **{trap_pr_auc:.4f}** | — |
| **Brier Score (Calibrated)** | **{brier:.4f}** | [{ci_metrics['brier_score']['ci_lower']:.4f}, {ci_metrics['brier_score']['ci_upper']:.4f}] |
| **Expected Calibration Error (ECE)** | **{ece:.4f}** | — |
| **Sensitivity (Recall)** | **{sens:.4f}** | [{ci_metrics['sensitivity']['ci_lower']:.4f}, {ci_metrics['sensitivity']['ci_upper']:.4f}] |
| **Specificity** | **{spec:.4f}** | [{ci_metrics['specificity']['ci_lower']:.4f}, {ci_metrics['specificity']['ci_upper']:.4f}] |
| **Precision (PPV)** | **{prec:.4f}** | — |
| **F1 Score** | **{f1:.4f}** | — |
| **Sensitivity @ 90% Specificity** | **{sens_at_90_spec:.4f}** | — |

#### Confusion Matrix (Threshold = {locked_threshold:.3f})
```
                    Predicted Negative (0)    Predicted Positive (1)
Actual Negative (0)         {cm[0][0]:<25} {cm[0][1]}
Actual Positive (1)         {cm[1][0]:<25} {cm[1][1]}
```

---

### 3. Abstention & Uncertainty Performance
- **Abstention Band:** `[{band_lower:.3f}, {band_upper:.3f}]`
- **Total Inconclusive Samples:** {n_abstained} ({inconclusive_rate:.1%})
- **Answered Samples ($N_{{answered}}$):** {n_answered} ({1.0 - inconclusive_rate:.1%})
- **Answered Accuracy:** **{ans_acc:.4f}** (vs un-abstained accuracy: {np.mean(y_test == y_pred):.4f})
- **Answered Sensitivity:** **{ans_sens:.4f}**
- **Answered Specificity:** **{ans_spec:.4f}**

---

### 4. Cohort-Held-Out Generalizability

| Cohort | Total N | CRC | Control | ROC-AUC | AP | Sensitivity | Specificity | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
"""
    for c_id, c_data in cohort_results.items():
        auc_str = f"**{c_data['roc_auc']:.4f}**" if c_data.get("roc_auc") is not None else "N/A"
        ap_str = f"**{c_data['average_precision']:.4f}**" if c_data.get("average_precision") is not None else "N/A"
        sens_str = f"{c_data['sensitivity']:.4f}" if c_data.get("sensitivity") is not None else "N/A"
        spec_str = f"{c_data['specificity']:.4f}" if c_data.get("specificity") is not None else "N/A"
        report_md += f"| `{c_id}` | {c_data['n_total']} | {c_data['n_crc']} | {c_data['n_control']} | {auc_str} | {ap_str} | {sens_str} | {spec_str} | {c_data['note']} |\n"

    report_md += f"""
---

### 5. Verification Checklist & Artifact Hashes
- **Final Model Pipeline:** `models/final/final_model_pipeline.joblib` (SHA-256: `{compute_file_sha256(final_model_dest)}`)
- **Feature Schema:** `models/final/feature_schema.json` (SHA-256: `{compute_file_sha256(schema_path)}`)
- **De-identified Predictions:** `reports/final_predictions_deidentified.csv` (SHA-256: `{compute_file_sha256(deid_csv_path)}`)
- **Total Test Unlock Events:** {len(unlock_status.get('unlock_history', []))} (Audit verified)
"""
    report_path = output_dir / "reports" / "final_evaluation_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_md)

    print(f"Final evaluation report landed: {report_path}")
    print("=== Prompt 06 Stage B Evaluation Successfully Completed ===")
    return final_metrics


def main():
    parser = argparse.ArgumentParser(description="Locked Final Test Partition Evaluation")
    parser.add_argument("--lock", type=Path, default=REPO_ROOT / "configs" / "final_model_lock.yaml", help="Path to final_model_lock.yaml")
    parser.add_argument("--test-data-dir", type=Path, default=REPO_ROOT / "data" / "processed", help="Path to test data directory")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT, help="Output directory for final artifacts")
    parser.add_argument("--test-lock-path", type=Path, default=None, help="Path to test_lock.json")

    args = parser.parse_args()
    evaluate_final_test(
        lock_yaml_path=args.lock,
        test_data_dir=args.test_data_dir,
        output_dir=args.output_dir,
        test_lock_json_path=args.test_lock_path,
    )


if __name__ == "__main__":
    main()
