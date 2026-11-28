"""Unit tests for report generator and suggested questions (Prompt 11)."""

import json
from pathlib import Path
import pytest
import pandas as pd

from crc_analyst.agent.orchestrator import AssessmentOrchestrator, AssessmentSession
from crc_analyst.report.generator import ReportGenerator, RESEARCH_DISCLAIMER
from crc_analyst.report.questions import SuggestedQuestionsEngine
from crc_analyst.symptoms.engine import SymptomInput


@pytest.fixture
def questions_engine():
    return SuggestedQuestionsEngine()


@pytest.fixture
def report_generator(questions_engine):
    return ReportGenerator(questions_engine=questions_engine)


@pytest.fixture
def sample_csv():
    with open("models/final/feature_schema.json", "r") as f:
        feats = json.load(f)["ordered_features"]
    row = {"sample_id": "TEST_REPORT_PATIENT"}
    for f in feats:
        row[f] = 0.05
    df = pd.DataFrame([row])
    return df.to_csv(index=False).encode("utf-8")


def test_questions_selection_bounds(questions_engine):
    qs = questions_engine.select_questions(
        predicted_label="CRC-associated",
        is_abstained=False,
        has_symptoms=True,
        age=50,
        max_questions=5,
    )
    assert 1 <= len(qs) <= 5
    assert any("microbial pattern" in q.lower() for q in qs)


def test_questions_abstention(questions_engine):
    qs = questions_engine.select_questions(
        predicted_label="inconclusive",
        is_abstained=True,
        has_symptoms=False,
        age=35,
        max_questions=5,
    )
    assert any("inconclusive" in q.lower() for q in qs)


def test_report_generation_markdown_and_html(report_generator, sample_csv):
    orchestrator = AssessmentOrchestrator()
    session = AssessmentSession()
    symptom_input = SymptomInput(
        age=52,
        symptoms=["rectal_bleeding"],
        duration_weeks=3,
    )
    orchestrator.run_comprehensive_flow(session, sample_csv, symptom_input)
    
    report = report_generator.generate_report(session)
    assert report.report_id.startswith("REP-")
    assert len(report.suggested_questions) <= 5
    
    md = report_generator.generate_markdown(session, report)
    assert RESEARCH_DISCLAIMER in md
    assert "Integrated Clinical Synthesis" in md
    assert "Microbiome Metagenomic Findings" in md
    
    html_out = report_generator.generate_printable_html(session, report)
    assert "<!DOCTYPE html>" in html_out
    assert RESEARCH_DISCLAIMER in html_out
    assert "@media print" in html_out

    # Test report generation with questions and bottom disclaimer omitted (per user preference on report tab)
    md_omitted = report_generator.generate_markdown(session, report, include_questions=False, include_disclaimer=False)
    assert "Suggested Questions for Your Physician" not in md_omitted
    assert not md_omitted.strip().endswith(f"*{RESEARCH_DISCLAIMER}*")
    assert "Integrated Clinical Synthesis" in md_omitted

    html_omitted = report_generator.generate_printable_html(session, report, include_questions=False, include_disclaimer=False)
    assert "Suggested Questions for Your Doctor" not in html_omitted
    assert "margin-top: 36px; padding-top: 16px" not in html_omitted
