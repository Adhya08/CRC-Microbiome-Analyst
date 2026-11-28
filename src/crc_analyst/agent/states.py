"""Assessment agent state machine enum and transition definitions."""

from enum import Enum
from typing import Dict, Set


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
    
    # Terminal / Consolidated
    REPORT = "REPORT"
    
    # Failure / Guardrail States
    INVALID_FILE = "INVALID_FILE"
    MISSING_REQUIRED_INPUT = "MISSING_REQUIRED_INPUT"
    UNRELIABLE_INPUT = "UNRELIABLE_INPUT"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    INCONCLUSIVE = "INCONCLUSIVE"


# Explicit transition dictionary: CurrentState -> Set of Permitted NextStates
STATE_TRANSITIONS: Dict[AssessmentState, Set[AssessmentState]] = {
    AssessmentState.HOME: {AssessmentState.ROUTE_SELECT},
    AssessmentState.ROUTE_SELECT: {
        AssessmentState.SYMPTOM_INTRO,
        AssessmentState.INTRO_CONSENT,
        AssessmentState.REPORT
    },
    
    # Symptom flow
    AssessmentState.SYMPTOM_INTRO: {AssessmentState.SYMPTOM_QUESTIONS, AssessmentState.ROUTE_SELECT},
    AssessmentState.SYMPTOM_QUESTIONS: {AssessmentState.SYMPTOM_GUIDANCE, AssessmentState.ROUTE_SELECT},
    AssessmentState.SYMPTOM_GUIDANCE: {AssessmentState.ROUTE_SELECT, AssessmentState.REPORT},
    
    # Microbiome flow
    AssessmentState.INTRO_CONSENT: {AssessmentState.PROFILE_REQUESTED, AssessmentState.ROUTE_SELECT},
    AssessmentState.PROFILE_REQUESTED: {AssessmentState.FILE_VALIDATION, AssessmentState.ROUTE_SELECT},
    AssessmentState.FILE_VALIDATION: {
        AssessmentState.DEMOGRAPHIC_QUESTIONS,
        AssessmentState.INPUT_READY,
        AssessmentState.INVALID_FILE
    },
    AssessmentState.INVALID_FILE: {AssessmentState.PROFILE_REQUESTED, AssessmentState.ROUTE_SELECT},
    AssessmentState.DEMOGRAPHIC_QUESTIONS: {AssessmentState.INPUT_READY, AssessmentState.ROUTE_SELECT},
    AssessmentState.INPUT_READY: {AssessmentState.MODEL_INFERENCE, AssessmentState.ROUTE_SELECT},
    AssessmentState.MODEL_INFERENCE: {
        AssessmentState.EXPLANATION,
        AssessmentState.MODEL_UNAVAILABLE,
        AssessmentState.INCONCLUSIVE
    },
    AssessmentState.EXPLANATION: {AssessmentState.REPORT, AssessmentState.ROUTE_SELECT},
    
    # Report & Reset
    AssessmentState.REPORT: {AssessmentState.HOME, AssessmentState.ROUTE_SELECT},
    AssessmentState.MODEL_UNAVAILABLE: {AssessmentState.ROUTE_SELECT, AssessmentState.HOME},
    AssessmentState.INCONCLUSIVE: {AssessmentState.REPORT, AssessmentState.ROUTE_SELECT},
}
