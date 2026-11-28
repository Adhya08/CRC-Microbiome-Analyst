"""Unit tests for deterministic assessment agent and orchestrator (Prompt 10)."""

import json
from pathlib import Path
import pytest
import pandas as pd

from crc_analyst.agent.orchestrator import AssessmentOrchestrator, AssessmentSession, SynthesisCategory
from crc_analyst.agent.states import AssessmentState
from crc_analyst.symptoms.engine import SymptomInput


@pytest.fixture
def orchestrator():
    return AssessmentOrchestrator()


@pytest.fixture
def valid_csv_bytes():
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    row = {"sample_id": "TEST_SESSION_SAMPLE"}
    for f in feats:
        row[f] = 0.05
    df = pd.DataFrame([row])
    return df.to_csv(index=False).encode("utf-8")


def test_illegal_transition(orchestrator):
    session = AssessmentSession()
    assert session.current_state == AssessmentState.HOME
    
    with pytest.raises(ValueError, match="Illegal state transition"):
        orchestrator.transition(session, AssessmentState.REPORT)


def test_audit_trail_logging(orchestrator):
    session = AssessmentSession()
    orchestrator.transition(session, AssessmentState.ROUTE_SELECT, "User clicked start")
    assert session.current_state == AssessmentState.ROUTE_SELECT
    assert len(session.audit_trail) == 1
    assert session.audit_trail[0].from_state == AssessmentState.HOME
    assert session.audit_trail[0].to_state == AssessmentState.ROUTE_SELECT
    assert session.audit_trail[0].reason == "User clicked start"


def test_symptom_only_flow(orchestrator):
    session = AssessmentSession()
    symptom_input = SymptomInput(
        age=55,
        symptoms=["rectal_bleeding"],
        duration_weeks=4,
    )
    result = orchestrator.run_symptom_flow(session, symptom_input)
    assert result is not None
    assert session.current_state == AssessmentState.REPORT
    assert session.synthesis_category == SynthesisCategory.PROMPT_CLINICAL_REVIEW
    assert len(session.audit_trail) >= 4


def test_microbiome_only_flow(orchestrator, valid_csv_bytes):
    session = AssessmentSession()
    inf_res = orchestrator.run_microbiome_flow(session, valid_csv_bytes)
    assert inf_res is not None
    assert session.current_state == AssessmentState.REPORT
    assert session.synthesis_category is not None


def test_comprehensive_flow_urgent_precedence(orchestrator, valid_csv_bytes):
    session = AssessmentSession()
    symptom_input = SymptomInput(
        age=60,
        symptoms=["severe_acute_rectal_bleeding"],
        duration_weeks=1,
    )
    orchestrator.run_comprehensive_flow(session, valid_csv_bytes, symptom_input)
    assert session.current_state == AssessmentState.REPORT
    assert session.synthesis_category == SynthesisCategory.HIGH_PRIORITY_CLINICAL_FOLLOWUP
    assert "immediate medical attention" in session.synthesis_narrative.lower()


def test_invalid_file_transition(orchestrator):
    session = AssessmentSession()
    bad_csv = b"sample_id,msp_0001\nBAD_SAMPLE,1.0"
    
    with pytest.raises(ValueError, match="File validation failed"):
        orchestrator.run_microbiome_flow(session, bad_csv)
    
    assert session.current_state == AssessmentState.INVALID_FILE
