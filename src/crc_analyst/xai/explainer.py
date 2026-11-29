"""Explainable AI (XAI) Engine for CRC Analyst.

Provides exact linear decomposition for logistic regression logits,
maps features to GTDB r220 annotations, and generates model evidence artifacts.
"""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from crc_analyst.config import REPO_ROOT
from crc_analyst.inference.service import compute_sha256, load_cached_pipeline
from crc_analyst.xai.schema import (
    FeatureContribution,
    ModelEvidenceIndex,
    SampleExplanation,
)

_ANNOTATIONS_CACHE: dict[str, dict] = {}


def compute_file_sha256(path: Path) -> str:
    return compute_sha256(path)


def load_cached_annotations(annot_path: Path) -> dict:
    """Load feature taxonomic annotations with in-memory caching and fast record parsing."""
    path_key = str(annot_path.resolve())
    if path_key not in _ANNOTATIONS_CACHE:
        annotations = {}
        if annot_path.exists():
            df_annot = pd.read_csv(annot_path)
            for r in df_annot.to_dict("records"):
                key = str(r.get("msp") or r.get("msp_id") or "").lower()
                annotations[key] = {
                    "species": str(r.get("species") or "Unknown species"),
                    "genus": str(r.get("genus") or "Unknown genus"),
                    "family": str(r.get("family") or "Unknown family"),
                    "gtdb": str(r.get("gtdb_r220_classification") or "Unclassified"),
                }
        _ANNOTATIONS_CACHE[path_key] = annotations
    return _ANNOTATIONS_CACHE[path_key]


class ModelExplainer:
    """Explainer for the calibrated L1 logistic regression pipeline."""

    def __init__(
        self,
        model_path: Path | str | None = None,
        annotations_path: Path | str | None = None,
    ):
        self.model_path = (
            Path(model_path)
            if model_path
            else (
                REPO_ROOT / "models" / "final" / "final_model_pipeline.joblib"
                if (REPO_ROOT / "models" / "final" / "final_model_pipeline.joblib").exists()
                else REPO_ROOT / "models" / "dev" / "final_model_pipeline.joblib"
            )
        )
        assert self.model_path.exists(), f"Model pipeline missing: {self.model_path}"
        self.model_hash = compute_file_sha256(self.model_path)

        self.pipeline = load_cached_pipeline(self.model_path)
        # Extract base linear pipeline from CalibratedClassifierCV
        if hasattr(self.pipeline, "calibrated_classifiers_"):
            self.base_pipeline = self.pipeline.calibrated_classifiers_[0].estimator
        else:
            self.base_pipeline = self.pipeline

        self.prev_filter = self.base_pipeline.named_steps["prevalence_filter"]
        self.log_transform = self.base_pipeline.named_steps["log_transform"]
        self.scaler = self.base_pipeline.named_steps["scaler"]
        self.classifier = self.base_pipeline.named_steps["classifier"]

        self.selected_msp_ids = list(self.prev_filter.selected_features_)
        self.coefficients = self.classifier.coef_[0]
        self.intercept = float(self.classifier.intercept_[0])

        # Load annotations using fast cached lookup
        annot_p = (
            Path(annotations_path)
            if annotations_path
            else REPO_ROOT / "data" / "processed" / "feature_annotations.csv"
        )
        self.annotations = load_cached_annotations(annot_p)


    def explain_sample(
        self,
        X_row: pd.DataFrame | pd.Series | dict[str, float],
        sample_id: str = "anonymous_sample",
        top_k: int = 10,
        threshold: float = 0.475,
    ) -> SampleExplanation:
        """Decompose a single sample's prediction into exact feature contributions."""
        if isinstance(X_row, dict):
            df = pd.DataFrame([X_row])
        elif isinstance(X_row, pd.Series):
            df = pd.DataFrame([X_row])
        else:
            df = X_row.copy()

        # Step 1: Prevalence filter
        X_filt = self.prev_filter.transform(df)
        filt_cols = list(X_filt.columns)

        # Step 2: Log10 transform
        X_log = self.log_transform.transform(X_filt)

        # Step 3: Scaler transform
        X_scaled = self.scaler.transform(X_log)

        # Step 4: Contributions
        scaled_vals = X_scaled[0]
        contributions = self.coefficients * scaled_vals
        reconstructed_logit = self.intercept + float(np.sum(contributions))

        # Expected logit from base classifier
        expected_logit = float(self.classifier.decision_function(X_scaled)[0])
        recon_error = float(abs(reconstructed_logit - expected_logit))
        assert recon_error < 1e-6, f"Logit reconstruction violated tolerance: {recon_error}"

        # Calibrated probability
        calib_prob = float(self.pipeline.predict_proba(df)[0, 1])

        # Decision & abstention
        if 0.425 <= calib_prob <= 0.525:
            decision = "inconclusive"
        elif calib_prob >= threshold:
            decision = "CRC-associated"
        else:
            decision = "healthy-like"

        raw_row = df.iloc[0]
        all_features: list[FeatureContribution] = []
        for i, msp_col in enumerate(filt_cols):
            coef = float(self.coefficients[i])
            contrib = float(contributions[i])
            raw_val = float(raw_row.get(msp_col, 0.0))
            trans_val = float(scaled_vals[i])

            annot = self.annotations.get(msp_col.lower(), {
                "species": f"Unannotated ({msp_col})",
                "genus": "Unknown",
                "family": "Unknown",
                "gtdb": "Unclassified",
            })

            direction = "increases_risk" if contrib > 0 else "decreases_risk"
            all_features.append(
                FeatureContribution(
                    msp_id=msp_col,
                    species_name=annot["species"],
                    genus_name=annot["genus"],
                    family_name=annot["family"],
                    gtdb_classification=annot["gtdb"],
                    raw_abundance=round(raw_val, 4),
                    transformed_value=round(trans_val, 4),
                    coefficient=round(coef, 6),
                    contribution=round(contrib, 6),
                    direction=direction,
                )
            )

        # Sort positive and negative contributions
        pos_contribs = sorted(
            [f for f in all_features if f.contribution > 0],
            key=lambda x: x.contribution,
            reverse=True,
        )
        neg_contribs = sorted(
            [f for f in all_features if f.contribution < 0],
            key=lambda x: x.contribution,
        )

        sample_hash = hashlib.sha256(sample_id.encode("utf-8")).hexdigest()[:16]
        active_count = sum(1 for f in all_features if abs(f.contribution) > 1e-5)

        return SampleExplanation(
            sample_id_hash=sample_hash,
            model_version="1.0.0",
            model_hash=self.model_hash,
            method="exact_linear_decomposition",
            intercept=round(self.intercept, 6),
            logit=round(reconstructed_logit, 4),
            calibrated_probability=round(calib_prob, 4),
            operating_threshold=threshold,
            decision=decision,
            top_positive_contributions=pos_contribs[:top_k],
            top_negative_contributions=neg_contribs[:top_k],
            total_active_features=active_count,
            reconstruction_error=round(recon_error, 8),
        )

    def export_model_evidence(self, output_dir: Path | None = None) -> ModelEvidenceIndex:
        """Export global evidence artifacts for the UI model evidence page."""
        out = output_dir or (REPO_ROOT / "reports" / "model_evidence")
        out.mkdir(parents=True, exist_ok=True)

        # 1. Global Coefficients Table
        records = []
        for i, msp_col in enumerate(self.selected_msp_ids):
            coef = float(self.coefficients[i])
            if abs(coef) < 1e-6:
                continue
            annot = self.annotations.get(msp_col.lower(), {
                "species": f"Unannotated ({msp_col})",
                "genus": "Unknown",
                "family": "Unknown",
                "gtdb": "Unclassified",
            })
            records.append({
                "msp_id": msp_col,
                "species": annot["species"],
                "genus": annot["genus"],
                "family": annot["family"],
                "gtdb_classification": annot["gtdb"],
                "coefficient": round(coef, 6),
                "association": "CRC-associated" if coef > 0 else "Healthy-associated",
            })

        df_coefs = pd.DataFrame(records).sort_values("coefficient", ascending=False)
        coefs_csv = out / "top_global_coefficients.csv"
        df_coefs.to_csv(coefs_csv, index=False)
        print(f"Exported global coefficients table: {coefs_csv} ({len(df_coefs)} non-zero taxa)")

        # 2. Final Metrics Summary
        metrics_src = REPO_ROOT / "reports" / "final_metrics.json"
        dest_metrics = out / "final_metrics_summary.json"
        if metrics_src.exists():
            dest_metrics.write_bytes(metrics_src.read_bytes())

        # 3. Cohort Generalizability
        dest_cohort = out / "cohort_generalizability.csv"
        if metrics_src.exists():
            with open(metrics_src, "r", encoding="utf-8") as f:
                data = json.load(f)
            cohort_recs = []
            for c_name, c_vals in data.get("cohort_performance", {}).items():
                cohort_recs.append({
                    "cohort": c_name,
                    "total_samples": c_vals.get("n_total"),
                    "crc_samples": c_vals.get("n_crc"),
                    "control_samples": c_vals.get("n_control"),
                    "roc_auc": c_vals.get("roc_auc"),
                    "average_precision": c_vals.get("average_precision"),
                    "sensitivity": c_vals.get("sensitivity"),
                    "specificity": c_vals.get("specificity"),
                    "notes": c_vals.get("note"),
                })
            pd.DataFrame(cohort_recs).to_csv(dest_cohort, index=False)

        # 4. Class Support Summary
        dest_support = out / "class_support.json"
        support_data = {
            "development_cohort": {"total": 1562, "crc": 677, "control": 885},
            "test_cohort": {"total": 391, "crc": 170, "control": 221},
            "total_eligible_samples": 1953,
            "adenoma_isolated": 387,
        }
        with open(dest_support, "w", encoding="utf-8") as f:
            json.dump(support_data, f, indent=2)

        # 5. Build Index Manifest
        index_manifest = {}
        for p in sorted(out.glob("*")):
            if p.is_file() and p.name != "index.json":
                index_manifest[p.name] = {
                    "path": f"reports/model_evidence/{p.name}",
                    "size_bytes": p.stat().st_size,
                    "sha256": compute_file_sha256(p),
                }

        schema_p = REPO_ROOT / "models" / "final" / "feature_schema.json"
        schema_hash = compute_file_sha256(schema_p) if schema_p.exists() else "unknown"

        idx = ModelEvidenceIndex(
            index_version="1.0.0",
            generated_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            model_pipeline_sha256=self.model_hash,
            feature_schema_sha256=schema_hash,
            artifacts=index_manifest,
        )

        with open(out / "index.json", "w", encoding="utf-8") as f:
            json.dump(idx.to_dict(), f, indent=2)

        print(f"Generated model evidence index: {out / 'index.json'}")
        return idx
