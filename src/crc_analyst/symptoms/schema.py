"""Data schemas for the independent symptom guidance engine."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class GuidanceLevel(str, Enum):
    """Clinical severity and urgency levels for symptom guidance."""
    URGENT_CARE = "URGENT_CARE"                       # Seek immediate emergency or urgent care
    PROMPT_MEDICAL_REVIEW = "PROMPT_REVIEW"           # Consult a physician promptly
    DISCUSS_WITH_CLINICIAN = "ROUTINE_DISCUSSION"     # Discuss during routine appointment
    GENERAL_INFORMATION = "GENERAL_INFO"              # Educational / screening awareness


@dataclass(frozen=True)
class GuidanceItem:
    """Individual clinical guidance directive backed by authoritative sources."""
    rule_id: str
    guidance_level: GuidanceLevel
    headline: str
    recommended_action: str
    source_ids: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class SymptomAssessmentResult:
    """Structured output of independent symptom evaluation."""
    assessment_id: str
    has_urgent_escalation: bool
    guidance_items: List[GuidanceItem] = field(default_factory=list)
    collected_symptoms: List[str] = field(default_factory=list)
    disclaimer: str = (
        "This evaluation is strictly educational and does not provide a medical diagnosis. "
        "The absence of symptoms does not rule out colorectal cancer."
    )
    evaluation_timestamp: str = ""
