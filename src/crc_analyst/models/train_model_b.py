"""Training and Controlled Comparison Engine for Model B (Microbiome + Demographics).

Performs:
1. Controlled complete-case comparison on identical samples and folds.
2. Full development set comparison with in-pipeline imputation.
3. Demographics-only baseline to diagnose confounding.
4. Tree ensemble comparator (Random Forest).
5. Pre-stated rule-based model selection evaluation.
"""

from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT
from crc_analyst.models.data import load_development_dataset_with_demographics
from crc_analyst.models.model_a import build_model_a_pipeline
from crc_analyst.models.model_b import (
    DEMOGRAPHIC_COLUMNS,
    build_demographics_only_pipeline,
    build_model_b_pipeline,
    build_random_forest_pipeline,
)
from crc_analyst.models.train_model_a import compute_metrics


def evaluate_pipeline_cv(
    pipeline_fn: Any,
    X: pd.DataFrame,
    y: pd.Series,
    folds: pd.Series,
    model_name: str,
) -> tuple[dict[str, Any], list[dict[str, Any]], np.ndarray]:
    """Evaluate pipeline across CV folds and return pooled and fold-level metrics."""
    n_samples = len(X)
    oof_probs = np.zeros(n_samples, dtype=float)
    unique_folds = sorted(folds.unique())
    fold_metrics = []

    for f in unique_folds:
        train_idx = np.where(folds != f)[0]
        val_idx = np.where(folds == f)[0]

        X_tr, y_tr = X.iloc[train_idx], y.iloc[train_idx]
        X_val, y_val = X.iloc[val_idx], y.iloc[val_idx]

        pipe = pipeline_fn()
        pipe.fit(X_tr, y_tr)
        val_probs = pipe.predict_proba(X_val)[:, 1]
        oof_probs[val_idx] = val_probs

        m = compute_metrics(y_val.values, val_probs)
        m["fold"] = f
        m["model"] = model_name
        fold_metrics.append(m)

    pooled = compute_metrics(y.values, oof_probs)
    pooled["fold"] = "pooled"
    pooled["model"] = model_name
    return pooled, fold_metrics, oof_probs


def train_and_compare_models(
    manifest_path: Path | str | None = None,
    features_path: Path | str | None = None,
    metadata_path: Path | str | None = None,
    output_dir: Path | str | None = None,
    seed: int = GLOBAL_SEED,
) -> dict[str, Any]:
    """Execute complete controlled comparison between Model A, Model B, and comparators."""
    out_dir = Path(output_dir) if output_dir else REPO_ROOT / "reports" / "dev"
    models_dir = REPO_ROOT / "models" / "dev"
    out_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    print("Loading development dataset with demographics...")
    X_msp, X_demo, y, groups, folds, meta = load_development_dataset_with_demographics(
        manifest_path, features_path, metadata_path
    )
    msp_cols = list(X_msp.columns)
    demo_cols = list(X_demo.columns)
    X_combined = pd.concat([X_msp, X_demo], axis=1)

    print(f"Total development samples: {len(X_combined)} ({len(msp_cols)} MSPs, {len(demo_cols)} demographics)")

    # -------------------------------------------------------------
    # Experiment 1: Complete-Case Analysis (Matched Samples)
    # -------------------------------------------------------------
    print("\n--- Running Experiment 1: Matched Complete-Case Analysis ---")
    complete_mask = X_demo[demo_cols].notna().all(axis=1)
    complete_samples = X_combined[complete_mask].index
    print(f"Complete-case samples: {len(complete_samples)} / {len(X_combined)} ({len(complete_samples)/len(X_combined)*100:.1f}%)")

    X_msp_cc = X_msp.loc[complete_samples]
    X_comb_cc = X_combined.loc[complete_samples]
    X_demo_cc = X_demo.loc[complete_samples]
    y_cc = y.loc[complete_samples]
    folds_cc = folds.loc[complete_samples]

    # 1. Model A on Complete Cases
    print("Evaluating Model A (Microbiome Only) on Complete Cases...")
    m_a_cc_pooled, m_a_cc_folds, oof_a_cc = evaluate_pipeline_cv(
        lambda: build_model_a_pipeline(C=0.5, penalty="l1", random_state=seed),
        X_msp_cc, y_cc, folds_cc, "Model_A_CompleteCase"
    )

    # 2. Model B on Complete Cases
    print("Evaluating Model B (Microbiome + Demographics) on Complete Cases...")
    m_b_cc_pooled, m_b_cc_folds, oof_b_cc = evaluate_pipeline_cv(
        lambda: build_model_b_pipeline(msp_columns=msp_cols, demo_columns=demo_cols, C=0.5, penalty="l1", random_state=seed),
        X_comb_cc, y_cc, folds_cc, "Model_B_CompleteCase"
    )

    # 3. Demographics Only on Complete Cases
    print("Evaluating Demographics-Only on Complete Cases...")
    demo_cc_pooled, demo_cc_folds, oof_demo_cc = evaluate_pipeline_cv(
        lambda: build_demographics_only_pipeline(demo_columns=demo_cols, C=0.5, penalty="l1", random_state=seed),
        X_demo_cc, y_cc, folds_cc, "Demographics_Only_CompleteCase"
    )

    # -------------------------------------------------------------
    # Experiment 2: Full Development Set with Imputation
    # -------------------------------------------------------------
    print("\n--- Running Experiment 2: Full Development Set Analysis (1,562 samples) ---")
    # 1. Model A Full
    print("Evaluating Model A (Microbiome Only) Full...")
    m_a_full_pooled, m_a_full_folds, oof_a_full = evaluate_pipeline_cv(
        lambda: build_model_a_pipeline(C=0.5, penalty="l1", random_state=seed),
        X_msp, y, folds, "Model_A_Full"
    )

    # 2. Model B Full (In-pipeline Median/Most-Frequent Imputation)
    print("Evaluating Model B (Microbiome + Imputed Demographics) Full...")
    m_b_full_pooled, m_b_full_folds, oof_b_full = evaluate_pipeline_cv(
        lambda: build_model_b_pipeline(msp_columns=msp_cols, demo_columns=demo_cols, C=0.5, penalty="l1", random_state=seed),
        X_combined, y, folds, "Model_B_Full_Imputed"
    )

    # 3. Demographics Only Full
    print("Evaluating Demographics-Only Full...")
    demo_full_pooled, demo_full_folds, oof_demo_full = evaluate_pipeline_cv(
        lambda: build_demographics_only_pipeline(demo_columns=demo_cols, C=0.5, penalty="l1", random_state=seed),
        X_demo, y, folds, "Demographics_Only_Full"
    )

    # 4. Random Forest Comparator Full
    print("Evaluating Random Forest Comparator Full...")
    rf_full_pooled, rf_full_folds, oof_rf_full = evaluate_pipeline_cv(
        lambda: build_random_forest_pipeline(msp_columns=msp_cols, n_estimators=100, max_depth=10, random_state=seed, n_jobs=2),
        X_combined, y, folds, "RandomForest_Full"
    )

    # Dummy Baselines
    dummy_mf = DummyClassifier(strategy="most_frequent")
    dummy_mf.fit(X_msp, y)
    dummy_pooled = compute_metrics(y.values, dummy_mf.predict_proba(X_msp)[:, 1])
    dummy_pooled["fold"] = "pooled"
    dummy_pooled["model"] = "Dummy_Baseline"

    # Assemble Comparison Table
    all_rows = [
        m_a_full_pooled,
        m_b_full_pooled,
        demo_full_pooled,
        rf_full_pooled,
        dummy_pooled,
        m_a_cc_pooled,
        m_b_cc_pooled,
        demo_cc_pooled,
    ]
    all_fold_rows = m_a_full_folds + m_b_full_folds + demo_full_folds + rf_full_folds + m_a_cc_folds + m_b_cc_folds + demo_cc_folds

    comparison_df = pd.DataFrame(all_rows)
    fold_df = pd.DataFrame(all_fold_rows)

    comp_csv_path = out_dir / "model_comparison.csv"
    comparison_df.to_csv(comp_csv_path, index=False)
    print(f"\nModel comparison metrics saved to {comp_csv_path}")

    # -------------------------------------------------------------
    # Model Selection Rule Evaluation
    # -------------------------------------------------------------
    # Paired fold differences on Complete Cases:
    a_aucs_cc = [m["roc_auc"] for m in m_a_cc_folds]
    b_aucs_cc = [m["roc_auc"] for m in m_b_cc_folds]
    diffs_cc = [b - a for a, b in zip(a_aucs_cc, b_aucs_cc)]
    b_better_cc_folds = sum(d > 0 for d in diffs_cc)
    mean_diff_cc = float(np.mean(diffs_cc))
    std_diff_cc = float(np.std(diffs_cc))

    # Paired fold differences on Full Development Set:
    a_aucs_full = [m["roc_auc"] for m in m_a_full_folds]
    b_aucs_full = [m["roc_auc"] for m in m_b_full_folds]
    diffs_full = [b - a for a, b in zip(a_aucs_full, b_aucs_full)]
    b_better_full_folds = sum(d > 0 for d in diffs_full)
    mean_diff_full = float(np.mean(diffs_full))
    std_diff_full = float(np.std(diffs_full))

    print("\n--- Model Selection Analysis ---")
    print(f"Complete-Case: B better in {b_better_cc_folds}/5 folds. Mean Delta AUC: {mean_diff_cc:+.4f} (Std: {std_diff_cc:.4f})")
    print(f"Full Set:      B better in {b_better_full_folds}/5 folds. Mean Delta AUC: {mean_diff_full:+.4f} (Std: {std_diff_full:.4f})")
    print(f"Demographics-Only Full ROC-AUC: {demo_full_pooled['roc_auc']:.4f}")
    print(f"Random Forest Full ROC-AUC:    {rf_full_pooled['roc_auc']:.4f}")

    # Pre-stated Selection Decision:
    # Rule: Keep Model A unless Model B is better in a majority of folds (>=3/5) AND mean delta > std delta.
    model_b_justified = (b_better_cc_folds >= 3 and mean_diff_cc > std_diff_cc) or (b_better_full_folds >= 3 and mean_diff_full > std_diff_full)
    selected_model = "Model_B" if model_b_justified else "Model_A"
    selection_reason = (
        f"Model B demonstrated robust improvement (Delta AUC: {mean_diff_cc:+.4f}) in {b_better_cc_folds}/5 folds."
        if model_b_justified
        else f"Model A retained: Model B failed pre-stated criteria (B better in only {b_better_full_folds}/5 full folds, Delta AUC {mean_diff_full:+.4f} <= std {std_diff_full:.4f}). Demographics provide marginal or inconsistent benefit beyond microbiome signal alone."
    )
    print(f"Selection Decision: {selected_model}")
    print(f"Reason: {selection_reason}")

    # Fit and serialize final Model B on full development data for deployment/reference
    print("\nFitting full Model B pipeline on all development data...")
    import joblib
    full_b = build_model_b_pipeline(msp_columns=msp_cols, demo_columns=demo_cols, C=0.5, penalty="l1", random_state=seed)
    full_b.fit(X_combined, y)
    model_b_path = models_dir / "model_b_dev.joblib"
    joblib.dump(full_b, model_b_path)
    print(f"Saved Model B artifact to {model_b_path}")

    # Save Model B Config
    b_config = {
        "model_name": "Model_B_Demographics",
        "algorithm": "LogisticRegression_ColumnTransformer",
        "penalty": "l1",
        "C": 0.5,
        "solver": "saga",
        "seed": seed,
        "demographic_columns": demo_cols,
        "n_samples_development": len(X_combined),
        "n_samples_complete_case": len(complete_samples),
        "selection_decision": selected_model,
        "selection_reason": selection_reason,
        "complete_case_delta_auc": mean_diff_cc,
        "full_delta_auc": mean_diff_full,
        "metrics_full_pooled": m_b_full_pooled,
        "metrics_complete_case_pooled": m_b_cc_pooled,
        "created_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(out_dir / "model_b_config.json", "w", encoding="utf-8") as f:
        json.dump(b_config, f, indent=2)

    return {
        "comparison_table": comparison_df.to_dict(orient="records"),
        "selected_model": selected_model,
        "selection_reason": selection_reason,
        "model_b_path": str(model_b_path),
        "comp_csv_path": str(comp_csv_path),
        "m_a_full_auc": m_a_full_pooled["roc_auc"],
        "m_b_full_auc": m_b_full_pooled["roc_auc"],
        "demo_full_auc": demo_full_pooled["roc_auc"],
        "rf_full_auc": rf_full_pooled["roc_auc"],
        "m_a_cc_auc": m_a_cc_pooled["roc_auc"],
        "m_b_cc_auc": m_b_cc_pooled["roc_auc"],
    }


def main():
    parser = argparse.ArgumentParser(description="Train and compare Model B against Model A.")
    parser.add_argument("--manifest", default=None, help="Path to split_manifest.csv")
    parser.add_argument("--features", default=None, help="Path to analysis_matrix.parquet")
    parser.add_argument("--metadata", default=None, help="Path to sample_metadata.csv")
    parser.add_argument("--output-dir", default=None, help="Output directory for reports")
    parser.add_argument("--seed", type=int, default=GLOBAL_SEED)
    args = parser.parse_args()

    train_and_compare_models(
        manifest_path=args.manifest,
        features_path=args.features,
        metadata_path=args.metadata,
        output_dir=args.output_dir,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
