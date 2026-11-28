"""Unit tests for input parsing, validation, and prediction service (Prompt 08)."""

import io
import json
from pathlib import Path
import pytest
import pandas as pd

from crc_analyst.inference.schema import ErrorCode, ScoreType
from crc_analyst.inference.validator import InputValidator
from crc_analyst.inference.service import PredictionService


@pytest.fixture
def schema_path():
    return Path("models/final/feature_schema.json")


@pytest.fixture
def validator(schema_path):
    return InputValidator(schema_path=schema_path)


@pytest.fixture
def prediction_service(schema_path):
    return PredictionService(
        model_path=Path("models/final/final_model_pipeline.joblib"),
        schema_path=schema_path,
        manifest_path=Path("models/final/artifact_manifest.json"),
        verify_hashes=True,
    )


def test_validator_empty_file(validator):
    result = validator.validate_csv(b"")
    assert not result.is_valid
    assert ErrorCode.E_EMPTY_FILE in result.error_codes


def test_validator_formula_injection(validator):
    bad_csv = "=1+1,msp_0001\n=cmd|' /C calc'!A0,1.0"
    result = validator.validate_csv(bad_csv.encode("utf-8"))
    assert not result.is_valid
    assert ErrorCode.E_FORMULA_INJECTION in result.error_codes


def test_validator_missing_features(validator):
    partial_csv = "sample_id,msp_0001,msp_0002\nSAMPLE_1,0.5,1.2"
    result = validator.validate_csv(partial_csv.encode("utf-8"))
    assert not result.is_valid
    assert ErrorCode.E_MISSING_FEATURES in result.error_codes


def test_validator_duplicate_columns(validator):
    dup_csv = "sample_id,msp_0001,msp_0001\nSAMPLE_1,0.5,1.2"
    result = validator.validate_csv(dup_csv.encode("utf-8"))
    assert not result.is_valid
    assert ErrorCode.E_DUPLICATE_COLUMNS in result.error_codes


def test_validator_negative_values(validator):
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    
    row = {f: 0.0 for f in feats}
    row[feats[0]] = -5.0
    df = pd.DataFrame([row])
    
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    result = validator.validate_csv(csv_bytes)
    assert not result.is_valid
    assert ErrorCode.E_NEGATIVE_ABUNDANCE in result.error_codes


def test_validator_valid_sample(validator):
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    
    # Create row summing to 100
    row = {"sample_id": "TEST_SUBJECT_001"}
    equal_val = 100.0 / len(feats)
    for f in feats:
        row[f] = equal_val
    
    df = pd.DataFrame([row])
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    
    result = validator.validate_csv(csv_bytes)
    assert result.is_valid
    assert len(result.error_codes) == 0
    assert result.sample_id == "TEST_SUBJECT_001"
    assert result.cleaned_df is not None
    assert result.cleaned_df.shape == (1, 2543)


def test_prediction_service_inference(prediction_service, validator):
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    
    row = {"sample_id": "TEST_SUBJECT_001"}
    for f in feats:
        row[f] = 0.0
    
    df = pd.DataFrame([row])
    val_res = validator.validate_csv(df.to_csv(index=False).encode("utf-8"))
    assert val_res.is_valid
    
    res = prediction_service.predict(val_res.cleaned_df)
    assert res.score_type == ScoreType.CALIBRATED_PROBABILITY
    assert 0.0 <= res.model_score <= 1.0
    assert res.predicted_label in ("CRC-associated", "healthy-like", "inconclusive")
    assert res.model_sha256 != ""
    assert res.decision_threshold == 0.475
