"""Deterministic clinical assessment agent orchestrator (Prompt 10)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional, Union
import uuid

from crc_analyst.agent.states import AssessmentState, StateTransitionRecord, STATE_TRANSITIONS
from crc_analyst.inference.schema import InferenceResult, ValidationResult
from crc_analyst.inference.service import PredictionService
from crc_analyst.inference.validator import InputValidator
from crc_analyst.symptoms.engine import SymptomGuidanceEngine, SymptomInput
from crc_analyst.symptoms.schema import GuidanceLevel, SymptomAssessmentResult
from crc_analyst.xai.explainer import ModelExplainer
from crc_analyst.xai.schema import ExplanationResult


class SynthesisCategory(str, Enum):
    """Clinical synthesis classification combining microbiome and symptom streams."""
    HIGH_PRIORITY_CLINICAL_FOLLOWUP = "HIGH_PRIORITY_CLINICAL_FOLLOWUP"
    PROMPT_CLINICAL_REVIEW = "PROMPT_CLINICAL_REVIEW"
    ROUTINE_DISCUSSION = "ROUTINE_DISCUSSION"
    BORDERLINE_UNCERTAIN = "BORDERLINE_UNCERTAIN"
    GENERAL_AWARENESS = "GENERAL_AWARENESS"


@dataclass
class AssessmentSession:
    """Stateful assessment container with an immutable audit log."""
    session_id: str = field(default_factory=lambda: f"SESS-{uuid.uuid4().hex[:8]}")
    current_state: AssessmentState = AssessmentState.HOME
    audit_trail: list[StateTransitionRecord] = field(default_factory=list)
    
    # Input & Intermediate Results
    symptom_input: Optional[SymptomInput] = None
    symptom_result: Optional[SymptomAssessmentResult] = None
    validation_result: Optional[ValidationResult] = None
    inference_result: Optional[InferenceResult] = None
    explanation_result: Optional[ExplanationResult] = None
    
    # Synthesized Assessment
    synthesis_category: Optional[SynthesisCategory] = None
    synthesis_narrative: str = ""
    created_at_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AssessmentOrchestrator:
    """Deterministic orchestrator managing assessment workflows and safety transitions."""

    def __init__(
        self,
        validator: Optional[InputValidator] = None,
        prediction_service: Optional[PredictionService] = None,
        explainer: Optional[ModelExplainer] = None,
        symptom_engine: Optional[SymptomGuidanceEngine] = None,
    ):
        self.validator = validator or InputValidator()
        self.prediction_service = prediction_service or PredictionService()
        self.explainer = explainer or ModelExplainer()
        self.symptom_engine = symptom_engine or SymptomGuidanceEngine()

    def transition(self, session: AssessmentSession, next_state: AssessmentState, reason: str = "") -> None:
        """Execute and log a state machine transition if permitted."""
        allowed = STATE_TRANSITIONS.get(session.current_state, set())
        if next_state not in allowed:
            raise ValueError(
                f"Illegal state transition from {session.current_state.value} to {next_state.value}. "
                f"Permitted next states: {[s.value for s in allowed]}"
            )
        
        record = StateTransitionRecord(
            from_state=session.current_state,
            to_state=next_state,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            reason=reason,
        )
        session.audit_trail.append(record)
        session.current_state = next_state

    def run_symptom_flow(
        self,
        session: AssessmentSession,
        symptom_input: SymptomInput,
        deliver_report: bool = True,
    ) -> SymptomAssessmentResult:
        """Run independent symptom assessment journey."""
        if session.current_state == AssessmentState.HOME:
            self.transition(session, AssessmentState.ROUTE_SELECT, "User selected symptom route")
        
        self.transition(session, AssessmentState.SYMPTOM_INTRO, "Presenting symptom intake questions")
        self.transition(session, AssessmentState.SYMPTOM_QUESTIONS, "Evaluating reported symptoms")
        
        session.symptom_input = symptom_input
        result = self.symptom_engine.evaluate(symptom_input)
        session.symptom_result = result
        
        self.transition(session, AssessmentState.SYMPTOM_GUIDANCE, "Symptom rules evaluated")
        
        if deliver_report and session.inference_result is None:
            self._synthesize(session)
            self.transition(session, AssessmentState.REPORT, "Delivering symptom-only report")
        
        return result

    def run_microbiome_flow(
        self,
        session: AssessmentSession,
        file_source: Any,
        deliver_report: bool = True,
    ) -> InferenceResult:
        """Run metagenomic microbiome profile assessment journey."""
        if session.current_state == AssessmentState.HOME:
            self.transition(session, AssessmentState.ROUTE_SELECT, "User selected microbiome route")
        
        self.transition(session, AssessmentState.INTRO_CONSENT, "User agreed to research disclaimer")
        self.transition(session, AssessmentState.PROFILE_REQUESTED, "Awaiting file upload")
        self.transition(session, AssessmentState.FILE_VALIDATION, "Validating CSV file structure")
        
        val_res = self.validator.validate_csv(file_source)
        session.validation_result = val_res

        if not val_res.is_valid:
            self.transition(session, AssessmentState.INVALID_FILE, f"Validation failed: {val_res.error_codes}")
            raise ValueError(f"File validation failed: {val_res.messages}")

        self.transition(session, AssessmentState.INPUT_READY, "File valid and aligned to schema")
        self.transition(session, AssessmentState.MODEL_INFERENCE, "Executing calibrated model inference")

        inf_res = self.prediction_service.predict(val_res.cleaned_df)
        session.inference_result = inf_res

        # If model abstained in borderline band
        if inf_res.is_abstained:
            self.transition(session, AssessmentState.INCONCLUSIVE, "Model score in abstention band [0.425, 0.525]")
        else:
            self.transition(session, AssessmentState.EXPLANATION, "Generating feature attributions")
            explanation = self.explainer.explain_sample(
                X_row=val_res.cleaned_df.iloc[0],
                sample_id=val_res.sample_id or "SAMPLE_001",
                top_k=10,
                threshold=inf_res.decision_threshold,
            )
            session.explanation_result = explanation

        if deliver_report and session.symptom_result is None:
            self._synthesize(session)
            self.transition(session, AssessmentState.REPORT, "Delivering microbiome-only report")

        return inf_res

    def run_comprehensive_flow(
        self,
        session: AssessmentSession,
        file_source: Any,
        symptom_input: SymptomInput,
    ) -> None:
        """Execute dual-intake comprehensive assessment."""
        # Step 1: Run symptom evaluation without delivering intermediate report
        self.run_symptom_flow(session, symptom_input, deliver_report=False)
        
        # Step 2: Transition to microbiome intake
        self.transition(session, AssessmentState.INTRO_CONSENT, "Proceeding to microbiome profile upload")
        
        # Step 3: Run microbiome evaluation without delivering intermediate report
        self.transition(session, AssessmentState.PROFILE_REQUESTED, "Awaiting file upload")
        self.transition(session, AssessmentState.FILE_VALIDATION, "Validating CSV file structure")
        
        val_res = self.validator.validate_csv(file_source)
        session.validation_result = val_res

        if not val_res.is_valid:
            self.transition(session, AssessmentState.INVALID_FILE, f"Validation failed: {val_res.error_codes}")
            raise ValueError(f"File validation failed: {val_res.messages}")

        self.transition(session, AssessmentState.INPUT_READY, "File valid and aligned to schema")
        self.transition(session, AssessmentState.MODEL_INFERENCE, "Executing calibrated model inference")

        inf_res = self.prediction_service.predict(val_res.cleaned_df)
        session.inference_result = inf_res

        if inf_res.is_abstained:
            self.transition(session, AssessmentState.INCONCLUSIVE, "Model score in abstention band [0.425, 0.525]")
        else:
            self.transition(session, AssessmentState.EXPLANATION, "Generating feature attributions")
            explanation = self.explainer.explain_sample(
                X_row=val_res.cleaned_df.iloc[0],
                sample_id=val_res.sample_id or "SAMPLE_001",
                top_k=10,
                threshold=inf_res.decision_threshold,
            )
            session.explanation_result = explanation

        # Step 4: Synthesize both independent signals
        self.transition(session, AssessmentState.SYNTHESIZING, "Synthesizing dual clinical streams")
        self._synthesize(session)
        self.transition(session, AssessmentState.REPORT, "Delivering comprehensive integrated report")

    def _synthesize(self, session: AssessmentSession) -> None:
        """Deterministically synthesize symptom and microbiome streams into a unified clinical posture."""
        has_urgent_symptoms = False
        has_prompt_symptoms = False
        
        if session.symptom_result:
            has_urgent_symptoms = session.symptom_result.has_urgent_escalation
            has_prompt_symptoms = any(
                item.guidance_level == GuidanceLevel.PROMPT_MEDICAL_REVIEW
                for item in session.symptom_result.guidance_items
            )

        microbiome_label = session.inference_result.predicted_label if session.inference_result else None
        is_abstained = session.inference_result.is_abstained if session.inference_result else False

        # Synthesis Rule 1: Urgent symptoms always dominate
        if has_urgent_symptoms:
            session.synthesis_category = SynthesisCategory.HIGH_PRIORITY_CLINICAL_FOLLOWUP
            session.synthesis_narrative = (
                "Severe red-flag clinical symptoms were reported that require immediate medical attention. "
                "Acute clinical findings take absolute precedence over microbiome statistical indicators."
            )
            return

        # Synthesis Rule 2: CRC-associated microbiome + any prompt symptoms
        if microbiome_label == "CRC-associated" and has_prompt_symptoms:
            session.synthesis_category = SynthesisCategory.HIGH_PRIORITY_CLINICAL_FOLLOWUP
            session.synthesis_narrative = (
                "Microbiome analysis detected an elevated statistical association with CRC patterns, "
                "and persistent gastrointestinal symptoms were reported. Prompt clinical evaluation "
                "(such as colonoscopy) is strongly advised."
            )
            return

        # Synthesis Rule 3: CRC-associated microbiome alone (asymptomatic)
        if microbiome_label == "CRC-associated":
            session.synthesis_category = SynthesisCategory.PROMPT_CLINICAL_REVIEW
            session.synthesis_narrative = (
                "Microbiome profile exhibits taxonomic patterns associated with colorectal cancer cohorts. "
                "As an experimental prototype, this does not diagnose cancer. A healthcare professional "
                "should review your overall screening status."
            )
            return

        # Synthesis Rule 4: Symptom-driven prompt review (regardless of microbiome)
        if has_prompt_symptoms:
            session.synthesis_category = SynthesisCategory.PROMPT_CLINICAL_REVIEW
            if microbiome_label == "healthy-like":
                session.synthesis_narrative = (
                    "Microbial profile shows lower association with CRC patterns, but reported symptoms "
                    "warrant independent clinical evaluation. A healthy-like microbiome score never rules out "
                    "colorectal lesions or malignancy."
                )
            else:
                session.synthesis_narrative = (
                    "Reported gastrointestinal symptoms warrant clinical evaluation by a physician."
                )
            return

        # Synthesis Rule 5: Borderline / Inconclusive Microbiome
        if is_abstained:
            session.synthesis_category = SynthesisCategory.BORDERLINE_UNCERTAIN
            session.synthesis_narrative = (
                f"Microbiome score fell within the pre-specified abstention band [0.425, 0.525] "
                f"(observed probability: {session.inference_result.model_score:.3f}). The model abstains "
                f"from classification to maintain diagnostic reliability. Adhere to routine clinical screening."
            )
            return

        # Synthesis Rule 6: Routine Discussion (e.g., screening age 45-75 or family history)
        if session.symptom_result and any(
            item.guidance_level == GuidanceLevel.DISCUSS_WITH_CLINICIAN
            for item in session.symptom_result.guidance_items
        ):
            session.synthesis_category = SynthesisCategory.ROUTINE_DISCUSSION
            session.synthesis_narrative = (
                "Routine screening age eligibility or risk factors were noted. Discuss guideline-recommended "
                "colorectal cancer screening with your primary care provider."
            )
            return

        # Synthesis Rule 7: Healthy-like and Asymptomatic
        session.synthesis_category = SynthesisCategory.GENERAL_AWARENESS
        session.synthesis_narrative = (
            "Microbiome taxonomic profile is healthy-like, and no alarm symptoms were reported. "
            "Remember that colorectal cancer can develop silently without symptoms or dysbiosis. "
            "Continue adhering to routine screening guidelines."
        )
