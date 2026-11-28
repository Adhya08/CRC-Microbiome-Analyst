"""Unit tests for Prompt 06 Stage B locked final evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from crc_analyst.config import REPO_ROOT


def test_lock_file_consistency():
    lock_yaml = REPO_ROOT / "configs" / "final_model_lock.yaml"
    assert lock_yaml.exists(), "configs/final_model_lock.yaml must exist."

    with open(lock_yaml, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    assert cfg["lock_version"] == "1.0.0"
    assert cfg["model_architecture"] == "Model_A_Baseline"
    assert cfg["calibration_method"] == "sigmoid"
    assert 0.4 <= cfg["optimal_decision_threshold"] <= 0.6
    assert cfg["abstention_policy"]["enabled"] is True
    assert cfg["abstention_policy"]["band_lower"] < cfg["abstention_policy"]["band_upper"]
    assert cfg["model_artifact"]["path"] == "models/dev/final_model_pipeline.joblib"
    assert len(cfg["model_artifact"]["sha256"]) == 64


def test_final_eval_mockable_run(tmp_path: Path, monkeypatch):
    """Test that eval_final_test runs cleanly and produces all expected artifacts."""
    from crc_analyst.models.eval_final_test import evaluate_final_test

    # Copy lock file and create mock test lock
    lock_yaml = REPO_ROOT / "configs" / "final_model_lock.yaml"
    test_lock_json = tmp_path / "test_lock.json"
    with open(test_lock_json, "w", encoding="utf-8") as f:
        json.dump({
            "locked": True,
            "phase": "03-K",
            "reason": "Locked for test",
            "unlock_history": [],
        }, f)

    test_data_dir = REPO_ROOT / "data" / "processed"
    out_dir = tmp_path / "outputs"

    results = evaluate_final_test(
        lock_yaml_path=lock_yaml,
        test_data_dir=test_data_dir,
        output_dir=out_dir,
        test_lock_json_path=test_lock_json,
    )

    # Verify metrics structure
    assert results["n_test_samples"] == 391
    assert "roc_auc" in results["metrics"]
    assert "average_precision" in results["metrics"]
    assert "brier_score" in results["metrics"]
    assert "sensitivity" in results["metrics"]
    assert "specificity" in results["metrics"]
    assert len(results["metrics"]["confusion_matrix"]) == 2

    # Verify unlock event was logged exactly once
    with open(test_lock_json, "r", encoding="utf-8") as f:
        lock_status = json.load(f)
    assert lock_status["locked"] is False
    assert len(lock_status["unlock_history"]) == 1
    assert lock_status["unlock_history"][0]["reason"] == "final evaluation per final_model_lock.yaml"

    # Verify generated artifacts
    assert (out_dir / "figures" / "roc_curve.png").exists()
    assert (out_dir / "figures" / "pr_curve.png").exists()
    assert (out_dir / "figures" / "calibration_curve.png").exists()
    assert (out_dir / "figures" / "confusion_matrix.png").exists()
    assert (out_dir / "reports" / "final_metrics.json").exists()
    assert (out_dir / "reports" / "final_evaluation_report.md").exists()
    assert (out_dir / "reports" / "final_predictions_deidentified.csv").exists()
    assert (out_dir / "models" / "final" / "final_model_pipeline.joblib").exists()
    assert (out_dir / "models" / "final" / "feature_schema.json").exists()
    assert (out_dir / "models" / "final" / "artifact_manifest.json").exists()
