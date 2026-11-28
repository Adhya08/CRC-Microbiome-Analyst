"""Independent deterministic clinical symptom guidance engine (Prompt 09)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Union
import uuid
import yaml

from crc_analyst.symptoms.schema import GuidanceItem, GuidanceLevel, SymptomAssessmentResult

DEFAULT_RULES_PATH = Path("content/symptom_rules.yaml")
DEFAULT_SOURCES_PATH = Path("content/sources.yaml")


@dataclass
class SymptomInput:
    """User-reported clinical and demographic input."""
    age: Optional[int] = None
    symptoms: list[str] = field(default_factory=list)
    duration_weeks: int = 0
    family_history_crc: bool = False


class SymptomGuidanceEngine:
    """Independent deterministic rule evaluator for gastrointestinal symptoms and screening status.
    
    This module adheres strictly to architectural independence: it contains NO imports or
    dependencies on microbiome machine learning models or inference modules.
    """

    def __init__(
        self,
        rules_path: Union[str, Path] = DEFAULT_RULES_PATH,
        sources_path: Union[str, Path] = DEFAULT_SOURCES_PATH,
    ):
        self.rules_path = Path(rules_path)
        self.sources_path = Path(sources_path)
        self._load_sources()
        self._load_rules()

    def _load_sources(self) -> None:
        if not self.sources_path.exists():
            raise FileNotFoundError(f"Sources registry not found at {self.sources_path}")
        with open(self.sources_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self.sources: dict[str, dict] = {s["id"]: s for s in data.get("sources", [])}

    def _load_rules(self) -> None:
        if not self.rules_path.exists():
            raise FileNotFoundError(f"Symptom rules not found at {self.rules_path}")
        with open(self.rules_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        self.rules: list[dict] = data.get("rules", [])
        
        # Verify all referenced sources exist in sources registry
        for rule in self.rules:
            for src_id in rule.get("source_ids", []):
                if src_id not in self.sources:
                    raise ValueError(
                        f"Rule '{rule.get('id')}' references unregistered source '{src_id}'"
                    )

    def evaluate(self, user_input: SymptomInput) -> SymptomAssessmentResult:
        """Evaluate user symptoms and return structured guidance."""
        items: list[GuidanceItem] = []
        reported_symptoms = list(user_input.symptoms)
        
        if user_input.family_history_crc and "family_history_crc" not in reported_symptoms:
            reported_symptoms.append("family_history_crc")

        is_asymptomatic = len(reported_symptoms) == 0

        for rule in self.rules:
            rule_id = rule["id"]
            level_str = rule.get("guidance_level", "GENERAL_INFO")
            level = GuidanceLevel(level_str)
            triggers = rule.get("triggers", {})

            # Asymptomatic rule trigger
            if triggers.get("asymptomatic", False):
                if is_asymptomatic:
                    items.append(
                        GuidanceItem(
                            rule_id=rule_id,
                            guidance_level=level,
                            headline=rule["headline"],
                            recommended_action=rule["recommended_action"],
                            source_ids=rule.get("source_ids", []),
                        )
                    )
                continue

            # Symptom triggers
            symptom_trigger = triggers.get("symptom")
            if symptom_trigger and symptom_trigger in reported_symptoms:
                min_duration = triggers.get("duration_weeks_min", 0)
                if user_input.duration_weeks >= min_duration:
                    items.append(
                        GuidanceItem(
                            rule_id=rule_id,
                            guidance_level=level,
                            headline=rule["headline"],
                            recommended_action=rule["recommended_action"],
                            source_ids=rule.get("source_ids", []),
                        )
                    )
                continue

            # Age-based triggers
            age_min = triggers.get("age_min")
            age_max = triggers.get("age_max")
            if age_min is not None and user_input.age is not None:
                if user_input.age >= age_min and (age_max is None or user_input.age <= age_max):
                    items.append(
                        GuidanceItem(
                            rule_id=rule_id,
                            guidance_level=level,
                            headline=rule["headline"],
                            recommended_action=rule["recommended_action"],
                            source_ids=rule.get("source_ids", []),
                        )
                    )
                continue

        # Sort guidance items by severity: URGENT_CARE first, then PROMPT_REVIEW, etc.
        severity_order = {
            GuidanceLevel.URGENT_CARE: 0,
            GuidanceLevel.PROMPT_MEDICAL_REVIEW: 1,
            GuidanceLevel.DISCUSS_WITH_CLINICIAN: 2,
            GuidanceLevel.GENERAL_INFORMATION: 3,
        }
        items.sort(key=lambda x: severity_order.get(x.guidance_level, 99))

        has_urgent = any(i.guidance_level == GuidanceLevel.URGENT_CARE for i in items)
        timestamp_utc = datetime.now(timezone.utc).isoformat()

        return SymptomAssessmentResult(
            assessment_id=f"SYMP-{uuid.uuid4().hex[:8]}",
            has_urgent_escalation=has_urgent,
            guidance_items=items,
            collected_symptoms=reported_symptoms,
            evaluation_timestamp=timestamp_utc,
        )
