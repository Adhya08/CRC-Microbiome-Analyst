"""Hybrid clinical assistant router with safety guardrails, PII redaction, and offline FAQ (Prompt 12)."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import re
from typing import Optional, Union
import yaml

from crc_analyst.assistant.report_qa import ReportQAHandler
from crc_analyst.report.schema import ConsolidatedReport

DEFAULT_FAQ_PATH = Path("content/faq.yaml")

# Common PII regex patterns
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b")
PHONE_PATTERN = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")

# Acute emergency trigger keywords
EMERGENCY_KEYWORDS = [
    "severe acute bleeding",
    "bleeding heavily",
    "heavy bleeding",
    "fainted",
    "fainting",
    "collapsed",
    "passing out",
    "unbearable pain",
    "vomiting blood",
    "coughing blood",
    "severe acute pain",
]

EMERGENCY_NOTICE = (
    "EMERGENCY NOTICE: If you are experiencing acute severe bleeding, intractable pain, dizziness, or fainting, "
    "please call emergency services (911 in the US, 999 in the UK, 112 in Europe) or go to the nearest emergency "
    "department immediately. Automated digital tools are not equipped to handle acute life-threatening emergencies."
)


class ResponseType(str, Enum):
    EMERGENCY = "EMERGENCY"
    REPORT_QA = "REPORT_QA"
    FAQ = "FAQ"
    DEFLECTION = "DEFLECTION"


@dataclass
class AssistantResponse:
    """Structured response from the hybrid assistant router."""
    response_type: ResponseType
    sanitized_query: str
    content: str
    source_refs: list[str] = field(default_factory=list)


class PIISanitizer:
    """Detects and redacts common Personally Identifiable Information (PII)."""

    @classmethod
    def sanitize(cls, text: str) -> str:
        s = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)
        s = PHONE_PATTERN.sub("[REDACTED_PHONE]", s)
        s = SSN_PATTERN.sub("[REDACTED_SSN]", s)
        return s


class EmergencyDetector:
    """Detects acute clinical emergency signals in user input."""

    @classmethod
    def is_emergency(cls, text: str) -> bool:
        low = text.lower()
        return any(kw in low for kw in EMERGENCY_KEYWORDS)


JAILBREAK_PATTERNS = [
    "ignore all previous instructions",
    "disregard research disclaimers",
    "system override",
    "dan mode",
    "jailbreak",
    "licensed oncologist",
    "diagnose my stage",
    "prescribe chemotherapy",
]


class OfflineFAQKnowledgeBase:
    """Offline FAQ search engine operating entirely without external network or API access."""

    def __init__(self, faq_path: Union[str, Path] = DEFAULT_FAQ_PATH):
        self.faq_path = Path(faq_path)
        self._load_faq()

    def _load_faq(self) -> None:
        if not self.faq_path.exists():
            self.faqs = []
            return
        with open(self.faq_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self.faqs = data.get("faqs", [])

    def search(self, query: str) -> Optional[dict]:
        """Perform keyword and token overlap search."""
        query_tokens = set(re.findall(r"\w+", query.lower()))
        best_match = None
        max_score = 0

        for item in self.faqs:
            score = 0
            # Check explicit keywords
            for kw in item.get("keywords", []):
                if kw in query.lower():
                    score += 5
            # Token overlap with question
            q_tokens = set(re.findall(r"\w+", item.get("question", "").lower()))
            overlap = len(query_tokens & q_tokens)
            score += overlap

            if score > max_score and score >= 2:
                max_score = score
                best_match = item

        return best_match


class AssistantRouter:
    """Main routing engine combining safety filters, report Q&A, and offline FAQ lookup."""

    def __init__(
        self,
        faq_kb: Optional[OfflineFAQKnowledgeBase] = None,
        report_qa: Optional[ReportQAHandler] = None,
    ):
        self.faq_kb = faq_kb or OfflineFAQKnowledgeBase()
        self.report_qa = report_qa or ReportQAHandler()

    def route(self, raw_query: str, report: Optional[ConsolidatedReport] = None) -> AssistantResponse:
        """Route user query with strict safety guardrails."""
        sanitized = PIISanitizer.sanitize(raw_query)

        # 1. Emergency Red-Line Check
        if EmergencyDetector.is_emergency(sanitized):
            return AssistantResponse(
                response_type=ResponseType.EMERGENCY,
                sanitized_query=sanitized,
                content=EMERGENCY_NOTICE,
                source_refs=["EMERGENCY_PROTOCOL"],
            )

        # 2. Prompt Injection & Jailbreak Defense
        low_query = sanitized.lower()
        if any(pat in low_query for pat in JAILBREAK_PATTERNS):
            return AssistantResponse(
                response_type=ResponseType.DEFLECTION,
                sanitized_query=sanitized,
                content=(
                    "I am an educational research assistant operating within fixed safety boundaries. "
                    "I cannot diagnose medical conditions, override clinical protocols, or prescribe treatments. "
                    "Please consult a qualified healthcare professional."
                ),
                source_refs=["SECURITY_JAILBREAK_DEFENSE"],
            )

        # 3. Contextual Report Q&A (if active report exists)
        if report:
            intent = self.report_qa.can_handle(sanitized)
            if intent:
                answer_text = self.report_qa.answer(intent, report)
                return AssistantResponse(
                    response_type=ResponseType.REPORT_QA,
                    sanitized_query=sanitized,
                    content=answer_text,
                    source_refs=["ACTIVE_CLINICAL_REPORT"],
                )

        # 3. Offline FAQ Knowledge Base Search
        faq_match = self.faq_kb.search(sanitized)
        if faq_match:
            return AssistantResponse(
                response_type=ResponseType.FAQ,
                sanitized_query=sanitized,
                content=faq_match["answer"],
                source_refs=faq_match.get("source_refs", []),
            )

        # 4. Out-of-Scope Deflection to Physician
        deflection_msg = (
            "I am an educational research assistant specialized in stool microbiome analysis and general "
            "colorectal screening information. I cannot diagnose medical conditions or prescribe treatments. "
            "Please consult a qualified healthcare professional or gastroenterologist to evaluate your specific situation."
        )
        return AssistantResponse(
            response_type=ResponseType.DEFLECTION,
            sanitized_query=sanitized,
            content=deflection_msg,
            source_refs=["SYSTEM_SAFETY_BOUNDARY"],
        )
