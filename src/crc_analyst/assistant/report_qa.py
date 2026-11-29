"""Report Q&A handler extracting precise factual slots from ConsolidatedReport (Prompt 12)."""

import re
from typing import Optional
from crc_analyst.report.schema import ConsolidatedReport


class ReportQAHandler:
    """Answers patient inquiries using the verified fields of a generated ConsolidatedReport."""

    def __init__(self):
        pass

    def can_handle(self, query: str) -> Optional[str]:
        """Detect intent from query string when specifically inquiring about personal report."""
        q = query.lower()
        
        # 1. Personal Result / Score Meaning
        personal_meaning_phrases = [
            "my score",
            "my result",
            "my report",
            "my analysis",
            "my microbiome score",
            "explain my result",
            "explain my score",
            "what does my score mean",
            "meaning of my score",
            "result mean for me",
            "why did i get this score",
        ]
        if any(p in q for p in personal_meaning_phrases):
            return "MEANING_OF_RESULT"
        if ("score" in q or "result" in q) and any(w in q for w in ["my", "mine", "this score"]) and any(w in q for w in ["mean", "meaning", "explain"]):
            return "MEANING_OF_RESULT"

        # 2. Bacteria / Taxa driving my personal score
        if any(w in q for w in ["contributed most", "my bacteria", "in my sample", "driving my score", "key taxonomic drivers in my"]):
            return "TOP_FEATURES"

        # 3. Inconclusive / Abstention in personal report
        if any(w in q for w in ["why was my", "why was i inconclusive", "why did my score abstain", "my abstention"]):
            return "ABSTENTION_EXPLANATION"

        # 4. Symptoms Recorded in Report
        if any(w in q for w in ["my symptoms", "symptom next steps", "what to do about my symptoms"]):
            return "SYMPTOM_NEXT_STEPS"

        # 5. Suggested Questions for Physician from report
        if any(w in q for w in ["present this", "how to present this", "show this report to my doctor", "discuss this report"]):
            return "PHYSICIAN_DISCUSSION"

        return None


    def answer(self, intent: str, report: ConsolidatedReport) -> str:
        """Generate structured clinical response for detected intent."""
        if intent == "MEANING_OF_RESULT":
            if not report.microbiome_inference:
                return "Microbiome assessment was not performed in this session."
            inf = report.microbiome_inference
            if inf.is_abstained:
                return (
                    f"Your microbiome score is {inf.model_score:.3f}. Because this falls within the "
                    f"uncertainty band [0.425, 0.525], the classifier explicitly abstains rather than making an "
                    f"unreliable call. A healthcare professional should evaluate your overall screening status."
                )
            if inf.predicted_label == "CRC-associated":
                return (
                    f"Your microbiome analysis yielded a calibrated probability of {inf.model_score:.3f} "
                    f"(classification: CRC-associated), which exceeds the decision threshold of {inf.decision_threshold:.3f}. "
                    f"This indicates an elevated compositional resemblance to gut dysbiosis patterns observed in CRC cohorts. "
                    f"This is an experimental research prototype and NOT a clinical diagnosis. Consult your physician for recommended screening."
                )
            return (
                f"Your microbiome score is {inf.model_score:.3f} (below threshold {inf.decision_threshold:.3f}), "
                f"representing a healthy-like microbial profile. IMPORTANT: A healthy-like score never rules out "
                f"colorectal cancer or polyps. Continue following routine screening guidelines."
            )

        if intent == "TOP_FEATURES":
            if not report.microbiome_explanation:
                return "Detailed taxonomic attribution is not available for this report."
            exp = report.microbiome_explanation
            top_pos = exp.top_positive_contributions[:3]
            top_neg = exp.top_negative_contributions[:3]

            res = ["**Key Taxonomic Drivers in Your Sample:**\n"]
            res.append("*Taxa pushing score toward CRC association:*")
            for f in top_pos:
                tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                res.append(f"- `{f.msp_id}` (*{tax}*): abundance {f.raw_abundance:.3f}%, effect +{f.contribution:.3f}")
            res.append("\n*Taxa pushing score toward healthy-like association:*")
            for f in top_neg:
                tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                res.append(f"- `{f.msp_id}` (*{tax}*): abundance {f.raw_abundance:.3f}%, effect {f.contribution:.3f}")
            return "\n".join(res)

        if intent == "ABSTENTION_EXPLANATION":
            return (
                "Our model includes a calibrated abstention band [0.425, 0.525] around the operating threshold (0.475). "
                "Samples falling in this band are classified as 'inconclusive' to prevent unreliable false calls. "
                "In clinical validation, this protocol lifted answered specificity to 81.2% by filtering out high-entropy cases."
            )

        if intent == "SYMPTOM_NEXT_STEPS":
            if not report.symptom_assessment or not report.symptom_assessment.guidance_items:
                return "No symptoms were recorded for this session. Routine age-based screening remains recommended."
            sym = report.symptom_assessment
            lines = ["**Recommended Actions Based on Reported Symptoms:**"]
            for item in sym.guidance_items:
                lines.append(f"- **[{item.guidance_level.value}]**: {item.recommended_action}")
            return "\n".join(lines)

        if intent == "SCREENING_INTERVALS":
            return (
                "USPSTF 2021 guidelines recommend regular colorectal cancer screening for all adults aged 45 to 75. "
                "Established options include colonoscopy every 10 years, annual FIT stool tests, or stool DNA-FIT co-testing every 3 years."
            )

        if intent == "PHYSICIAN_DISCUSSION":
            return (
                "When discussing this report with your physician or gastroenterologist, emphasize that this is an experimental "
                "metagenomic research prototype that evaluates bacterial dysbiosis patterns. Share the specific calibrated score, "
                "any reported symptoms, and request guidance on appropriate diagnostic or screening procedures (such as colonoscopy)."
            )

        return "I am unable to find specific details for that inquiry in your report."
