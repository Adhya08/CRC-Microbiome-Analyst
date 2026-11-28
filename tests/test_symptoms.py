"""Unit tests for independent symptom guidance engine (Prompt 09)."""

import inspect
from pathlib import Path
import pytest

from crc_analyst.symptoms import engine
from crc_analyst.symptoms.engine import SymptomGuidanceEngine, SymptomInput
from crc_analyst.symptoms.schema import GuidanceLevel


@pytest.fixture
def symptom_engine():
    return SymptomGuidanceEngine()


def test_zero_import_isolation():
    """Verify strictly zero imports from models or inference modules (D-004 / RULES.md)."""
    source_code = inspect.getsource(engine)
    assert "crc_analyst.models" not in source_code
    assert "crc_analyst.inference" not in source_code
    assert "sklearn" not in source_code
    assert "joblib" not in source_code


def test_urgent_care_trigger(symptom_engine):
    inp = SymptomInput(
        age=52,
        symptoms=["severe_acute_rectal_bleeding"],
        duration_weeks=1,
    )
    result = symptom_engine.evaluate(inp)
    assert result.has_urgent_escalation
    assert any(item.guidance_level == GuidanceLevel.URGENT_CARE for item in result.guidance_items)


def test_prompt_review_rectal_bleeding(symptom_engine):
    inp = SymptomInput(
        age=48,
        symptoms=["rectal_bleeding"],
        duration_weeks=1,
    )
    result = symptom_engine.evaluate(inp)
    assert not result.has_urgent_escalation
    prompt_items = [i for i in result.guidance_items if i.guidance_level == GuidanceLevel.PROMPT_MEDICAL_REVIEW]
    assert len(prompt_items) >= 1
    assert any("rectal bleeding" in i.headline.lower() for i in prompt_items)


def test_age_screening_guideline(symptom_engine):
    inp = SymptomInput(
        age=50,
        symptoms=[],
        duration_weeks=0,
    )
    result = symptom_engine.evaluate(inp)
    routine_items = [i for i in result.guidance_items if i.guidance_level == GuidanceLevel.DISCUSS_WITH_CLINICIAN]
    assert len(routine_items) >= 1
    assert any("screening" in i.headline.lower() for i in routine_items)


def test_asymptomatic_disclaimer(symptom_engine):
    inp = SymptomInput(
        age=30,
        symptoms=[],
        duration_weeks=0,
    )
    result = symptom_engine.evaluate(inp)
    assert not result.has_urgent_escalation
    assert "does not rule out" in result.disclaimer.lower()


def test_sources_verification(symptom_engine):
    """Every rule must map to real registered sources."""
    for rule in symptom_engine.rules:
        source_ids = rule.get("source_ids", [])
        assert len(source_ids) > 0, f"Rule {rule['id']} has no source citations"
        for s_id in source_ids:
            assert s_id in symptom_engine.sources, f"Source {s_id} missing in sources.yaml"
