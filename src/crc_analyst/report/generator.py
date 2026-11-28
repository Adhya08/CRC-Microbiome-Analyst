"""Clinical report generator producing structured dataclasses, Markdown, and printable HTML (Prompt 11)."""

from datetime import datetime, timezone
import html
from pathlib import Path
from typing import Optional
import uuid

from crc_analyst.agent.orchestrator import AssessmentSession, SynthesisCategory
from crc_analyst.report.questions import SuggestedQuestionsEngine
from crc_analyst.report.schema import ConsolidatedReport

RESEARCH_DISCLAIMER = (
    "Research prototype only. Not approved for diagnostic use. "
    "A healthy-like result never rules out colorectal cancer. Always consult a qualified physician."
)


class ReportGenerator:
    """Generates comprehensive clinical summary reports from completed assessment sessions."""

    def __init__(self, questions_engine: Optional[SuggestedQuestionsEngine] = None):
        self.questions_engine = questions_engine or SuggestedQuestionsEngine()

    def generate_report(self, session: AssessmentSession) -> ConsolidatedReport:
        """Create structured ConsolidatedReport from session state."""
        # Derive questions
        pred_label = session.inference_result.predicted_label if session.inference_result else None
        is_abstained = session.inference_result.is_abstained if session.inference_result else False
        has_symptoms = (
            session.symptom_result is not None
            and len(session.symptom_result.collected_symptoms) > 0
        )
        age = session.symptom_input.age if session.symptom_input else None

        questions = self.questions_engine.select_questions(
            predicted_label=pred_label,
            is_abstained=is_abstained,
            has_symptoms=has_symptoms,
            age=age,
            max_questions=5,
        )

        return ConsolidatedReport(
            report_id=f"REP-{uuid.uuid4().hex[:8]}",
            generated_at=datetime.now(timezone.utc).isoformat(),
            app_version="1.0.0",
            symptom_assessment=session.symptom_result,
            microbiome_inference=session.inference_result,
            microbiome_explanation=session.explanation_result,
            suggested_questions=questions,
            screening_disclaimer=RESEARCH_DISCLAIMER,
        )

    def generate_markdown(
        self,
        session: AssessmentSession,
        report: Optional[ConsolidatedReport] = None,
        include_questions: bool = True,
        include_disclaimer: bool = True,
    ) -> str:
        """Render report as formatted GitHub-style Markdown."""
        rep = report or self.generate_report(session)
        lines = []

        lines.append("# CRC Microbiome Analyst — Clinical Assessment Summary")
        lines.append("")
        lines.append(f"> **Notice:** {RESEARCH_DISCLAIMER}")
        lines.append("")
        lines.append(f"- **Report ID:** `{rep.report_id}`")
        lines.append(f"- **Generated At:** {rep.generated_at}")
        lines.append(f"- **Provenance:** {rep.dataset_provenance}")
        lines.append("")

        # Clinical Synthesis Section
        lines.append("## 1. Integrated Clinical Synthesis")
        if session.synthesis_category:
            lines.append(f"**Classification:** `{session.synthesis_category.value}`")
        if session.synthesis_narrative:
            lines.append(f"\n{session.synthesis_narrative}\n")

        # Microbiome Findings
        lines.append("## 2. Microbiome Metagenomic Findings")
        if rep.microbiome_inference:
            inf = rep.microbiome_inference
            lines.append(f"- **Status:** `{inf.predicted_label}`")
            lines.append(f"- **Calibrated Probability:** `{inf.model_score:.4f}`")
            lines.append(f"- **Decision Threshold:** `{inf.decision_threshold:.3f}`")
            lines.append(f"- **Abstained in Uncertainty Band:** `{'Yes' if inf.is_abstained else 'No'}`")
            lines.append(f"- **Model SHA-256:** `{inf.model_sha256[:16]}...`")

            if rep.microbiome_explanation:
                exp = rep.microbiome_explanation
                lines.append("\n### Top Taxonomic Markers Contributing to Prediction:")
                lines.append("| Feature | Direction | Abundance (%) | Contribution | Taxonomy / Species |")
                lines.append("| :--- | :--- | :--- | :--- | :--- |")
                
                # Show top 5 positive and negative
                for f in exp.top_positive_contributions[:5]:
                    tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                    lines.append(f"| `{f.msp_id}` | CRC-Associated | {f.raw_abundance:.4f}% | +{f.contribution:.4f} | *{tax}* |")
                for f in exp.top_negative_contributions[:5]:
                    tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                    lines.append(f"| `{f.msp_id}` | Healthy-Associated | {f.raw_abundance:.4f}% | {f.contribution:.4f} | *{tax}* |")
        else:
            lines.append("*Microbiome evaluation was not performed for this session.*")
        lines.append("")

        # Symptom Guidance
        lines.append("## 3. Symptom Guidance & Clinical Flags")
        if rep.symptom_assessment:
            sym = rep.symptom_assessment
            lines.append(f"- **Reported Symptoms:** {', '.join(sym.collected_symptoms) if sym.collected_symptoms else 'None reported (Asymptomatic)'}")
            lines.append(f"- **Urgent Escalation:** `{'YES - IMMEDIATE ACTION NEEDED' if sym.has_urgent_escalation else 'No'}`")
            lines.append("\n### Clinical Directives:")
            for item in sym.guidance_items:
                lines.append(f"- **[{item.guidance_level.value}] {item.headline}**")
                lines.append(f"  {item.recommended_action}")
                lines.append(f"  *Sources: {', '.join(item.source_ids)}*")
        else:
            lines.append("*Symptom evaluation was not performed for this session.*")
        lines.append("")

        # Suggested Questions (optional)
        if include_questions and rep.suggested_questions:
            lines.append("## 4. Suggested Questions for Your Physician")
            for i, q in enumerate(rep.suggested_questions, 1):
                lines.append(f"{i}. {q}")
            lines.append("")

        # Bottom Disclaimer (optional)
        if include_disclaimer:
            lines.append("---")
            lines.append(f"*{RESEARCH_DISCLAIMER}*")

        return "\n".join(lines)

    def generate_printable_html(
        self,
        session: AssessmentSession,
        report: Optional[ConsolidatedReport] = None,
        include_questions: bool = True,
        include_disclaimer: bool = True,
    ) -> str:
        """Render standalone, print-optimized HTML report with clinical styling."""
        rep = report or self.generate_report(session)

        # Style tokens from DESIGN.md: Deep Teal #0F4C5C, Coral #E36414, Slate #0F172A
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Clinical Assessment Report - {html.escape(rep.report_id)}</title>
<style>
  :root {{
    --teal: #0F4C5C;
    --coral: #E36414;
    --slate: #0F172A;
    --cream: #F8FAFC;
    --border: #CBD5E1;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: var(--slate);
    background-color: var(--cream);
    margin: 0;
    padding: 24px;
    font-size: 15px;
    line-height: 1.6;
  }}
  .container {{
    max-width: 850px;
    margin: 0 auto;
    background: #ffffff;
    padding: 36px 48px;
    border: 1px solid var(--border);
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  }}
  .disclaimer-banner {{
    background-color: #FEF3C7;
    border-left: 4px solid var(--coral);
    padding: 12px 16px;
    margin-bottom: 24px;
    font-size: 13px;
    font-weight: 500;
    color: #92400E;
  }}
  h1 {{
    color: var(--teal);
    font-size: 24px;
    margin-top: 0;
    border-bottom: 2px solid var(--teal);
    padding-bottom: 12px;
  }}
  h2 {{
    color: var(--teal);
    font-size: 18px;
    margin-top: 24px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 6px;
  }}
  .badge {{
    display: inline-block;
    padding: 4px 10px;
    border-radius: 4px;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
  }}
  .badge-urgent {{ background-color: #FEE2E2; color: #991B1B; }}
  .badge-crc {{ background-color: #FFEDD5; color: #9A3412; }}
  .badge-healthy {{ background-color: #DCFCE7; color: #166534; }}
  .badge-inconclusive {{ background-color: #F1F5F9; color: #475569; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0;
    font-size: 14px;
  }}
  th, td {{
    border: 1px solid var(--border);
    padding: 8px 12px;
    text-align: left;
  }}
  th {{
    background-color: #F8FAFC;
    color: var(--slate);
    font-weight: 600;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 16px;
    font-size: 13px;
  }}
  .directive-box {{
    background-color: #F8FAFC;
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 12px 16px;
    margin-bottom: 12px;
  }}
  @media print {{
    body {{ background: #ffffff; padding: 0; }}
    .container {{ box-shadow: none; border: none; padding: 0; width: 100%; max-width: 100%; }}
  }}
</style>
</head>
<body>
<div class="container">
  <div class="disclaimer-banner">
    <strong>Clinical Boundary:</strong> {html.escape(RESEARCH_DISCLAIMER)}
  </div>
  
  <h1>CRC Microbiome Analyst — Clinical Summary Report</h1>
  
  <div class="meta-grid">
    <div><strong>Report ID:</strong> {html.escape(rep.report_id)}</div>
    <div><strong>Generated At:</strong> {html.escape(rep.generated_at)}</div>
    <div><strong>Application Version:</strong> {html.escape(rep.app_version)}</div>
    <div><strong>Provenance:</strong> {html.escape(rep.dataset_provenance)}</div>
  </div>

  <h2>1. Clinical Synthesis</h2>
  <div class="directive-box">
    <p><strong>Synthesis Classification:</strong> <span class="badge badge-crc">{html.escape(session.synthesis_category.value if session.synthesis_category else 'N/A')}</span></p>
    <p>{html.escape(session.synthesis_narrative)}</p>
  </div>

  <h2>2. Microbiome Metagenomic Findings</h2>
"""
        if rep.microbiome_inference:
            inf = rep.microbiome_inference
            status_cls = "badge-crc" if inf.predicted_label == "CRC-associated" else ("badge-inconclusive" if inf.is_abstained else "badge-healthy")
            html_content += f"""
  <div class="meta-grid">
    <div><strong>Classification:</strong> <span class="badge {status_cls}">{html.escape(inf.predicted_label)}</span></div>
    <div><strong>Calibrated Probability:</strong> {inf.model_score:.4f}</div>
    <div><strong>Decision Threshold:</strong> {inf.decision_threshold:.3f}</div>
    <div><strong>Abstained in Uncertainty Band:</strong> {'Yes' if inf.is_abstained else 'No'}</div>
  </div>
"""
            if rep.microbiome_explanation:
                exp = rep.microbiome_explanation
                html_content += """
  <table>
    <thead>
      <tr><th>Feature ID</th><th>Direction</th><th>Abundance</th><th>Effect</th><th>Taxonomy</th></tr>
    </thead>
    <tbody>
"""
                for f in exp.top_positive_contributions[:5]:
                    tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                    html_content += f"<tr><td><code>{html.escape(f.msp_id)}</code></td><td>CRC-Associated</td><td>{f.raw_abundance:.3f}%</td><td>+{f.contribution:.3f}</td><td><em>{html.escape(tax)}</em></td></tr>\n"
                for f in exp.top_negative_contributions[:5]:
                    tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                    html_content += f"<tr><td><code>{html.escape(f.msp_id)}</code></td><td>Healthy-Associated</td><td>{f.raw_abundance:.3f}%</td><td>{f.contribution:.3f}</td><td><em>{html.escape(tax)}</em></td></tr>\n"
                html_content += """
    </tbody>
  </table>
"""
        else:
            html_content += "<p><em>Microbiome assessment was not performed in this session.</em></p>"

        html_content += """
  <h2>3. Symptom Guidance & Clinical Directives</h2>
"""
        if rep.symptom_assessment:
            sym = rep.symptom_assessment
            for item in sym.guidance_items:
                badge_c = "badge-urgent" if item.guidance_level.value == "URGENT_CARE" else "badge-crc"
                html_content += f"""
  <div class="directive-box">
    <span class="badge {badge_c}">{html.escape(item.guidance_level.value)}</span>
    <h3 style="margin: 8px 0 4px 0; font-size: 15px;">{html.escape(item.headline)}</h3>
    <p style="margin: 4px 0;">{html.escape(item.recommended_action)}</p>
    <small style="color: #64748B;">Sources: {html.escape(', '.join(item.source_ids))}</small>
  </div>
"""
        else:
            html_content += "<p><em>Symptom intake was not completed in this session.</em></p>"

        if include_questions and rep.suggested_questions:
            html_content += """
  <h2>4. Suggested Questions for Your Doctor</h2>
  <ol>
"""
            for q in rep.suggested_questions:
                html_content += f"    <li>{html.escape(q)}</li>\n"

            html_content += """
  </ol>
"""

        if include_disclaimer:
            html_content += f"""
  <div style="margin-top: 36px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 12px; color: #64748B; text-align: center;">
    {html.escape(RESEARCH_DISCLAIMER)}
  </div>
"""

        html_content += """
</div>
</body>
</html>
"""
        return html_content
