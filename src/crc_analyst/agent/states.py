"""Assessment agent state machine enum and transition definitions."""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class AssessmentState(str, Enum):
    """Permitted assessment workflow states."""
    HOME = "HOME"
    ROUTE_SELECT = "ROUTE_SELECT"
    
    # Symptom Journey
    SYMPTOM_INTRO = "SYMPTOM_INTRO"
    SYMPTOM_QUESTIONS = "SYMPTOM_QUESTIONS"
    SYMPTOM_GUIDANCE = "SYMPTOM_GUIDANCE"
    
    # Microbiome Journey
    INTRO_CONSENT = "INTRO_CONSENT"
    PROFILE_REQUESTED = "PROFILE_REQUESTED"
    FILE_VALIDATION = "FILE_VALIDATION"
    DEMOGRAPHIC_QUESTIONS = "DEMOGRAPHIC_QUESTIONS"
    INPUT_READY = "INPUT_READY"
    MODEL_INFERENCE = "MODEL_INFERENCE"
    EXPLANATION = "EXPLANATION"
    
    # Synthesis & Consolidated
    SYNTHESIZING = "SYNTHESIZING"
    REPORT = "REPORT"
    
    # Failure / Guardrail States
    INVALID_FILE = "INVALID_FILE"
    MISSING_REQUIRED_INPUT = "MISSING_REQUIRED_INPUT"
    UNRELIABLE_INPUT = "UNRELIABLE_INPUT"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass(frozen=True)
class StateTransitionRecord:
    """Immutable audit record of a state machine transition."""
    from_state: AssessmentState
    to_state: AssessmentState
    timestamp_utc: str
    reason: str = ""


# Explicit transition dictionary: CurrentState -> Set of Permitted NextStates
STATE_TRANSITIONS: dict[AssessmentState, set[AssessmentState]] = {
    AssessmentState.HOME: {AssessmentState.ROUTE_SELECT, AssessmentState.SYMPTOM_INTRO, AssessmentState.INTRO_CONSENT},
    AssessmentState.ROUTE_SELECT: {
        AssessmentState.SYMPTOM_INTRO,
        AssessmentState.INTRO_CONSENT,
        AssessmentState.REPORT,
        AssessmentState.HOME
    },
    
    # Symptom flow
    AssessmentState.SYMPTOM_INTRO: {AssessmentState.SYMPTOM_QUESTIONS, AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.SYMPTOM_QUESTIONS: {AssessmentState.SYMPTOM_GUIDANCE, AssessmentState.ROUTE_SELECT},
    AssessmentState.SYMPTOM_GUIDANCE: {
        AssessmentState.ROUTE_SELECT,
        AssessmentState.SYNTHESIZING,
        AssessmentState.REPORT,
        AssessmentState.INTRO_CONSENT
    },
    
    # Microbiome flow
    AssessmentState.INTRO_CONSENT: {AssessmentState.PROFILE_REQUESTED, AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.PROFILE_REQUESTED: {AssessmentState.FILE_VALIDATION, AssessmentState.ROUTE_SELECT},
    AssessmentState.FILE_VALIDATION: {
        AssessmentState.DEMOGRAPHIC_QUESTIONS,
        AssessmentState.INPUT_READY,
        AssessmentState.INVALID_FILE
    },
    AssessmentState.INVALID_FILE: {AssessmentState.PROFILE_REQUESTED, AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.DEMOGRAPHIC_QUESTIONS: {AssessmentState.INPUT_READY, AssessmentState.ROUTE_SELECT},
    AssessmentState.INPUT_READY: {AssessmentState.MODEL_INFERENCE, AssessmentState.ROUTE_SELECT, AssessmentState.MODEL_UNAVAILABLE},
    AssessmentState.MODEL_INFERENCE: {
        AssessmentState.EXPLANATION,
        AssessmentState.MODEL_UNAVAILABLE,
        AssessmentState.INCONCLUSIVE
    },
    AssessmentState.EXPLANATION: {AssessmentState.SYNTHESIZING, AssessmentState.REPORT, AssessmentState.ROUTE_SELECT, AssessmentState.SYMPTOM_INTRO},
    
    # Synthesis & Report
    AssessmentState.SYNTHESIZING: {AssessmentState.REPORT, AssessmentState.ROUTE_SELECT},
    AssessmentState.REPORT: {AssessmentState.HOME, AssessmentState.ROUTE_SELECT},
    
    # Failure & Abstention
    AssessmentState.MODEL_UNAVAILABLE: {AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.INCONCLUSIVE: {AssessmentState.SYNTHESIZING, AssessmentState.REPORT, AssessmentState.ROUTE_SELECT},
    AssessmentState.MISSING_REQUIRED_INPUT: {AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.UNRELIABLE_INPUT: {AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
}
