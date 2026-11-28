"""Comprehensive failure path and edge-case testing (Prompt 14)."""

import io
import json
from pathlib import Path
import pytest
import pandas as pd

from crc_analyst.agent.orchestrator import AssessmentOrchestrator, AssessmentSession
from crc_analyst.agent.states import AssessmentState
from crc_analyst.inference.schema import ErrorCode
from crc_analyst.inference.service import PredictionService
from crc_analyst.inference.validator import InputValidator, MAX_FILE_BYTES


@pytest.fixture
def validator():
    return InputValidator()


@pytest.fixture
def orchestrator():
    return AssessmentOrchestrator()


@pytest.fixture
def valid_sample_csv():
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    row = {"sample_id": "TEST_ISOLATION_001"}
    for f in feats:
        row[f] = 0.05
    df = pd.DataFrame([row])
    return df.to_csv(index=False).encode("utf-8")


def test_corrupted_binary_upload(validator):
    corrupted_bytes = b"\x80\xFF\xFE\x00\x01\x02\x03\x04\x05CorruptedData"
    res = validator.validate_csv(corrupted_bytes)
    assert not res.is_valid
    assert ErrorCode.E_FILE_TYPE in res.error_codes


def test_oversized_file(validator):
    oversized_bytes = b"sample_id,msp_0001\n" + b"X" * (MAX_FILE_BYTES + 1024)
    res = validator.validate_csv(oversized_bytes)
    assert not res.is_valid
    assert ErrorCode.E_FILE_SIZE in res.error_codes


def test_empty_file(validator):
    res = validator.validate_csv(b"")
    assert not res.is_valid
    assert ErrorCode.E_EMPTY_FILE in res.error_codes


def test_missing_features(validator):
    partial_csv = b"sample_id,msp_0001,msp_0002\nS1,1.0,2.0"
    res = validator.validate_csv(partial_csv)
    assert not res.is_valid
    assert ErrorCode.E_MISSING_FEATURES in res.error_codes


def test_non_numeric_values(validator):
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    row = {f: 0.0 for f in feats}
    row[feats[0]] = "NOT_A_NUMBER"
    df = pd.DataFrame([row])
    res = validator.validate_csv(df.to_csv(index=False).encode("utf-8"))
    assert not res.is_valid
    assert (
        ErrorCode.E_NON_NUMERIC_VALUE in res.error_codes
        or ErrorCode.E_NON_FINITE_VALUE in res.error_codes
    )


def test_formula_injection_attempts(validator):
    injections = [
        "=SUM(A1:A10)",
        "@malicious_call()",
        "=cmd|'/C calc'!A0",
    ]
    for inj in injections:
        csv_text = f"sample_id,msp_0001\n\"{inj}\",1.0"
        res = validator.validate_csv(csv_text.encode("utf-8"))
        assert not res.is_valid
        assert ErrorCode.E_FORMULA_INJECTION in res.error_codes


def test_no_prediction_on_invalid_input(orchestrator):
    """Inviolable rule: If validation fails, model is NEVER called and result is None."""
    session = AssessmentSession()
    bad_csv = b"sample_id,msp_0001\nBAD_ROW,0.5"

    with pytest.raises(ValueError):
        orchestrator.run_microbiome_flow(session, bad_csv)

    assert session.current_state == AssessmentState.INVALID_FILE
    assert session.inference_result is None
    assert session.explanation_result is None


def test_offline_vs_app_agreement(valid_sample_csv):
    """Assert bit-for-bit identical probabilities between PredictionService and AssessmentOrchestrator."""
    validator = InputValidator()
    val_res = validator.validate_csv(valid_sample_csv)
    assert val_res.is_valid

    # Path A: Raw offline prediction service
    service = PredictionService()
    offline_result = service.predict(val_res.cleaned_df)

    # Path B: App assessment orchestrator
    orchestrator = AssessmentOrchestrator(validator=validator, prediction_service=service)
    session = AssessmentSession()
    orchestrator.run_microbiome_flow(session, valid_sample_csv)

    assert session.inference_result is not None
    app_result = session.inference_result

    # Exact agreement
    assert offline_result.model_score == app_result.model_score
    assert offline_result.predicted_label == app_result.predicted_label
    assert offline_result.is_abstained == app_result.is_abstained
    assert offline_result.decision_threshold == app_result.decision_threshold


def test_concurrent_session_isolation(orchestrator, valid_sample_csv):
    """Two independent sessions must not contaminate or share state."""
    session_a = AssessmentSession(session_id="SESSION_A")
    session_b = AssessmentSession(session_id="SESSION_B")

    orchestrator.run_microbiome_flow(session_a, valid_sample_csv)

    assert session_a.current_state == AssessmentState.REPORT
    assert session_a.inference_result is not None

    # Session B remains completely clean and untouched at HOME
    assert session_b.current_state == AssessmentState.HOME
    assert session_b.inference_result is None
    assert len(session_b.audit_trail) == 0
