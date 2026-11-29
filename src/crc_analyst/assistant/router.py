"""Hybrid clinical assistant router with safety guardrails, PII redaction, and offline FAQ (Prompt 12)."""

import difflib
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

# Stop words to exclude from fuzzy token matching to prevent false positives
STOP_WORDS = {
    "a", "about", "above", "after", "again", "all", "am", "an", "and", "any", "are", 
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", 
    "but", "by", "can", "could", "did", "do", "does", "doing", "down", "during", "each", 
    "few", "for", "from", "further", "had", "has", "have", "having", "he", "her", "here", 
    "hers", "herself", "him", "himself", "his", "how", "i", "if", "in", "into", "is", 
    "it", "its", "itself", "just", "me", "more", "most", "my", "myself", "no", "nor", 
    "not", "now", "of", "off", "on", "once", "only", "or", "other", "our", "ours", 
    "ourselves", "out", "over", "own", "s", "same", "she", "should", "so", "some", 
    "such", "t", "than", "that", "the", "their", "theirs", "them", "themselves", "then", 
    "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", 
    "up", "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", 
    "whom", "why", "will", "with", "would", "you", "your", "yours", "yourself", "yourselves",
    "tell", "explain", "give", "please"
}

# Common spelling variants, typos, and abbreviations
SYNONYM_MAP = {
    "assosiated": "associated",
    "asociated": "associated",
    "microbome": "microbiome",
    "microbiom": "microbiome",
    "colonscopy": "colonoscopy",
    "coloscopy": "colonoscopy",
    "polyps": "polyp",
    "cancers": "cancer",
    "cancr": "cancer",
    "screning": "screening",
    "symptom": "symptoms",
}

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
        """Perform responsive semantic keyword, phrase, and content-token overlap search with typo tolerance."""
        low_query = query.lower().strip()
        raw_tokens = re.findall(r"[a-z0-9_-]+", low_query)
        normalized_tokens = [SYNONYM_MAP.get(t, t) for t in raw_tokens]
        content_tokens = [t for t in normalized_tokens if t not in STOP_WORDS and len(t) > 1]
        normalized_query_str = " ".join(normalized_tokens)

        best_match = None
        max_score = 0.0

        for item in self.faqs:
            score = 0.0
            matched_content_term = False

            item_keywords = [kw.lower() for kw in item.get("keywords", [])]
            q_text = item.get("question", "").lower()
            q_tokens = [t for t in re.findall(r"[a-z0-9_-]+", q_text) if t not in STOP_WORDS]

            # 1. Exact phrase / substring matching in keywords (high priority)
            for kw in item_keywords:
                if kw in low_query or kw in normalized_query_str:
                    score += 20.0
                    matched_content_term = True
                elif low_query in kw and len(low_query) >= 4:
                    score += 10.0
                    matched_content_term = True

            # 2. Token overlap and fuzzy matching across content tokens
            for c_token in content_tokens:
                # Direct check against question content tokens
                if c_token in q_tokens:
                    score += 4.0
                    matched_content_term = True
                else:
                    # Fuzzy match against question tokens
                    matches = difflib.get_close_matches(c_token, q_tokens, n=1, cutoff=0.85)
                    if matches:
                        score += 3.0
                        matched_content_term = True

                # Check against individual keyword tokens
                for kw in item_keywords:
                    kw_tokens = [t for t in re.findall(r"[a-z0-9_-]+", kw) if t not in STOP_WORDS]
                    if c_token in kw_tokens:
                        score += 5.0
                        matched_content_term = True
                    else:
                        matches = difflib.get_close_matches(c_token, kw_tokens, n=1, cutoff=0.85)
                        if matches:
                            score += 3.5
                            matched_content_term = True

            # Must have matched at least one non-stopword content term and have score >= 3.5
            if matched_content_term and score > max_score and score >= 3.5:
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
