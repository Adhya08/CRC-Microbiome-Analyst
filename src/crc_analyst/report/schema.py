"""Consolidated report schema integrating independent findings."""

from dataclasses import dataclass, field
from typing import List, Optional

from crc_analyst.inference.schema import InferenceResult
from crc_analyst.symptoms.schema import SymptomAssessmentResult
from crc_analyst.xai.schema import ExplanationResult


@dataclass(frozen=True)
class ConsolidatedReport:
    """Unified assessment report separating symptom and microbiome findings."""
    report_id: str
    generated_at: str
    app_version: str = "0.1.0-dev"
    symptom_assessment: Optional[SymptomAssessmentResult] = None  # None if not performed
    microbiome_inference: Optional[InferenceResult] = None        # None if not performed
    microbiome_explanation: Optional[ExplanationResult] = None    # None if not performed
    dataset_provenance: str = "MetaGenoPolis V16.0 (DOI: 10.57745/7IVO3E)"
    suggested_questions: List[str] = field(default_factory=list)
    screening_disclaimer: str = (
        "CRC Analyst is an experimental research prototype and not a diagnostic device. "
        "A healthy-like result never rules out colorectal cancer. Regular screening saves lives."
    )
