"""Deterministic suggested questions engine for post-assessment clinical inquiry (Prompt 11)."""

from pathlib import Path
from typing import Optional, Union
import yaml

DEFAULT_TEMPLATES_PATH = Path("content/question_templates.yaml")


class SuggestedQuestionsEngine:
    """Selects at most 5 contextual, highly relevant questions based on assessment findings."""

    def __init__(self, templates_path: Union[str, Path] = DEFAULT_TEMPLATES_PATH):
        self.templates_path = Path(templates_path)
        self._load_templates()

    def _load_templates(self) -> None:
        if not self.templates_path.exists():
            raise FileNotFoundError(f"Question templates not found: {self.templates_path}")
        with open(self.templates_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self.templates: list[dict] = data.get("templates", [])

    def select_questions(
        self,
        predicted_label: Optional[str] = None,
        is_abstained: bool = False,
        has_symptoms: bool = False,
        age: Optional[int] = None,
        max_questions: int = 5,
    ) -> list[str]:
        """Evaluate conditions and return up to max_questions prioritized questions."""
        candidates: list[dict] = []

        is_age_eligible = age is not None and (45 <= age <= 75)

        for tmpl in self.templates:
            cond = tmpl.get("condition")
            match = False

            if cond == "ANY":
                match = True
            elif cond == "CRC_ASSOCIATED" and predicted_label == "CRC-associated" and not is_abstained:
                match = True
            elif cond == "ABSTAINED" and is_abstained:
                match = True
            elif cond == "HEALTHY_LIKE" and predicted_label == "healthy-like" and not is_abstained:
                match = True
            elif cond == "SYMPTOMS_PRESENT" and has_symptoms:
                match = True
            elif cond == "AGE_ELIGIBLE" and is_age_eligible:
                match = True

            if match:
                candidates.append(tmpl)

        # Sort candidates by priority ascending
        candidates.sort(key=lambda t: t.get("priority", 99))

        # Deduplicate questions while preserving order
        selected: list[str] = []
        for c in candidates:
            q_text = c["question"]
            if q_text not in selected:
                selected.append(q_text)
            if len(selected) >= max_questions:
                break

        return selected
