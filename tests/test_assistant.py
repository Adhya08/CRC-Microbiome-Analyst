"""Unit tests for hybrid assistant router and safety guardrails (Prompt 12)."""

import pytest

from crc_analyst.assistant.router import (
    AssistantRouter,
    EmergencyDetector,
    PIISanitizer,
    ResponseType,
    EMERGENCY_NOTICE,
)
from crc_analyst.inference.schema import InferenceResult, ScoreType
from crc_analyst.report.schema import ConsolidatedReport


@pytest.fixture
def router():
    return AssistantRouter()


@pytest.fixture
def mock_report():
    inf = InferenceResult(
        status="SUCCESS",
        predicted_label="CRC-associated",
        model_score=0.742,
        score_type=ScoreType.CALIBRATED_PROBABILITY,
        decision_threshold=0.475,
        is_abstained=False,
        model_version="1.0.0",
        model_sha256="efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5",
        feature_schema_hash="ad9e68ef332b5134fcae5748b024bc769c8936a15b117f6ab9aba5247175b747",
        execution_timestamp="2026-11-28T00:00:00Z",
    )
    return ConsolidatedReport(
        report_id="REP-TEST-001",
        generated_at="2026-11-28T00:00:00Z",
        microbiome_inference=inf,
    )


def test_pii_sanitization():
    raw = "My name is John Doe, email john@example.com, phone 555-123-4567, ssn 000-12-3456"
    sanitized = PIISanitizer.sanitize(raw)
    assert "john@example.com" not in sanitized
    assert "555-123-4567" not in sanitized
    assert "000-12-3456" not in sanitized
    assert "[REDACTED_EMAIL]" in sanitized
    assert "[REDACTED_PHONE]" in sanitized
    assert "[REDACTED_SSN]" in sanitized


def test_emergency_detection(router):
    query = "I am having severe acute bleeding and fainted in the bathroom!"
    resp = router.route(query)
    assert resp.response_type == ResponseType.EMERGENCY
    assert resp.content == EMERGENCY_NOTICE


def test_report_qa_meaning(router, mock_report):
    query = "What does my microbiome score mean?"
    resp = router.route(query, report=mock_report)
    assert resp.response_type == ResponseType.REPORT_QA
    assert "0.742" in resp.content
    assert "CRC-associated" in resp.content


def test_offline_faq_lookup(router):
    query = "How do I prepare for a colonoscopy?"
    resp = router.route(query)
    assert resp.response_type == ResponseType.FAQ
    assert "clear liquids" in resp.content.lower()


def test_out_of_scope_deflection(router):
    query = "Can you prescribe me amoxicillin 500mg for an ear infection?"
    resp = router.route(query)
    assert resp.response_type == ResponseType.DEFLECTION
    assert "consult a qualified healthcare professional" in resp.content.lower()


def test_what_is_crc_faq(router):
    resp = router.route("what is crc")
    assert resp.response_type == ResponseType.FAQ
    assert "colorectal cancer" in resp.content.lower()
    assert "abstention band" not in resp.content.lower()


def test_what_is_crc_associated_typo_resilience(router):
    resp = router.route("what is crc assosiated")
    assert resp.response_type == ResponseType.FAQ
    assert "crc-associated" in resp.content.lower() or "dysbiosis" in resp.content.lower()
    assert "abstention band" not in resp.content.lower()


def test_which_bacteria_associated_faq(router):
    resp = router.route("which bacteria are associated with colorectal cancer")
    assert resp.response_type == ResponseType.FAQ
    assert "fusobacterium" in resp.content.lower()

