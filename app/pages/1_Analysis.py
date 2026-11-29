"""Dual-Stream Clinical Analysis & Assessment Page with Stitch Design (1_Analysis.py)."""

from pathlib import Path
import pandas as pd
import streamlit as st

from app.utils.styling import apply_custom_styling, render_disclaimer_banner
from crc_analyst.agent.orchestrator import AssessmentOrchestrator, AssessmentSession
from crc_analyst.report.generator import ReportGenerator
from crc_analyst.symptoms.engine import SymptomInput

st.set_page_config(page_title="Microbiome Analysis | CRC Microbiome Analyst", page_icon="⌁", layout="wide")
apply_custom_styling()

st.caption("Home / Microbiome analysis")
st.markdown('<div class="stitch-eyebrow">MSP abundance input</div>', unsafe_allow_html=True)
st.title("Microbiome Profile & Assessment")
st.markdown("<p>Select a CSV file containing a single stool metagenomic profile or choose a pre-evaluated demo profile to run calibrated inference.</p>", unsafe_allow_html=True)

render_disclaimer_banner()

# Initialize cached session state objects to eliminate slow model reload
@st.cache_resource
def get_cached_orchestrator():
    return AssessmentOrchestrator()

@st.cache_resource
def get_cached_report_gen():
    return ReportGenerator()

orchestrator = get_cached_orchestrator()
report_gen = get_cached_report_gen()
st.session_state.orchestrator = orchestrator
st.session_state.report_gen = report_gen

if "current_session" not in st.session_state:
    st.session_state.current_session = None
if "current_report" not in st.session_state:
    st.session_state.current_report = None


tab_intake, tab_results = st.tabs(["1. Clinical Intake & Profile Selection", "2. Assessment Results & Findings"])

with tab_intake:
    col_sym, col_mb = st.columns(2)

    with col_sym:
        st.markdown(
            """
            <div class="stitch-panel">
              <div class="stitch-eyebrow">Educational questionnaire</div>
              <h3>Stream A: Clinical Symptom Intake</h3>
              <p>Organise self-reported information for discussion with a clinician. It does not replace clinical evaluation.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        age = st.number_input("Patient Age (Years)", min_value=18, max_value=105, value=52, step=1)
        duration_weeks = st.slider("Duration of Current Digestive Symptoms (Weeks)", min_value=0, max_value=24, value=4)

        st.markdown("**Reported Symptoms & Alarm Signs:**")
        sym_bleeding_acute = st.checkbox("Severe acute rectal bleeding (large volume or with dizziness)")
        sym_pain_acute = st.checkbox("Severe acute or intractable abdominal pain")
        sym_bleeding = st.checkbox("Persistent or recurrent rectal bleeding / hematochezia")
        sym_bowel_habit = st.checkbox("Change in bowel habits (looser stools, persistent constipation, or stool narrowing)")
        sym_weight_loss = st.checkbox("Unexplained involuntary weight loss")
        sym_anemia = st.checkbox("Known unexplained iron deficiency anemia")
        sym_fam_hist = st.checkbox("First-degree relative diagnosed with colorectal cancer or advanced adenoma")

    with col_mb:
        st.markdown(
            """
            <div class="stitch-panel">
              <div class="stitch-eyebrow">Research data pathway</div>
              <h3>Stream B: Metagenomic Profile Intake</h3>
              <p>Tabular abundance profile containing the 2,543 Metagenomic Species Pan-genome (MSP) features.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        intake_mode = st.radio("Profile Selection Mode:", ["Pre-loaded Demo Profile", "Upload Custom CSV Profile"])

        selected_csv_bytes = None
        sample_label = "CUSTOM_UPLOAD"

        if intake_mode == "Pre-loaded Demo Profile":
            demo_choice = st.selectbox(
                "Choose a Pre-evaluated De-identified Clinical Profile:",
                [
                    "Demo Profile 1: Elevated Risk (CRC-Associated, Dysbiotic)",
                    "Demo Profile 2: Borderline / Inconclusive (Abstention Zone)",
                    "Demo Profile 3: Low Risk (Healthy-Like Commensal Balance)",
                ],
            )
            demo_paths = {
                "Demo Profile 1: Elevated Risk (CRC-Associated, Dysbiotic)": Path("data/demo_profiles/demo_crc_sample.csv"),
                "Demo Profile 2: Borderline / Inconclusive (Abstention Zone)": Path("data/demo_profiles/demo_inconclusive_sample.csv"),
                "Demo Profile 3: Low Risk (Healthy-Like Commensal Balance)": Path("data/demo_profiles/demo_control_sample.csv"),
            }
            target_path = demo_paths[demo_choice]
            if target_path.exists():
                selected_csv_bytes = target_path.read_bytes()
                sample_label = target_path.stem
                st.markdown(
                    f'<div class="stitch-notice good"><strong>Profile Loaded:</strong> {target_path.name} ({len(selected_csv_bytes):,} bytes ready for analysis).</div>',
                    unsafe_allow_html=True,
                )
        else:
            uploaded_file = st.file_uploader("Upload CSV Profile (max 5MB, UTF-8):", type=["csv"])
            if uploaded_file:
                selected_csv_bytes = uploaded_file.getvalue()
                sample_label = uploaded_file.name

        with st.expander("ℹ️ Download Input Template & Format Specification"):
            template_path = Path("data/template_microbiome_profile.csv")
            if template_path.exists():
                st.download_button(
                    "Download CSV Template (2,543 MSP Columns)",
                    data=template_path.read_bytes(),
                    file_name="crc_microbiome_template.csv",
                    mime="text/csv",
                )

    st.markdown("---")
    if st.button("🚀 Execute Comprehensive Dual-Signal Assessment", type="primary", use_container_width=True):
        if not selected_csv_bytes:
            st.error("Please select a pre-loaded demo profile or upload a valid CSV file.")
        else:
            reported_symptoms = []
            if sym_bleeding_acute:
                reported_symptoms.append("severe_acute_rectal_bleeding")
            if sym_pain_acute:
                reported_symptoms.append("severe_acute_abdominal_pain")
            if sym_bleeding:
                reported_symptoms.append("rectal_bleeding")
            if sym_bowel_habit:
                reported_symptoms.append("bowel_habit_change")
            if sym_weight_loss:
                reported_symptoms.append("unexplained_weight_loss")
            if sym_anemia:
                reported_symptoms.append("iron_deficiency_anemia")

            s_inp = SymptomInput(
                age=int(age),
                symptoms=reported_symptoms,
                duration_weeks=int(duration_weeks),
                family_history_crc=sym_fam_hist,
            )

            session = AssessmentSession()
            try:
                with st.spinner("Executing calibrated model inference and deterministic clinical rules..."):
                    st.session_state.orchestrator.run_comprehensive_flow(session, selected_csv_bytes, s_inp)
                    report = st.session_state.report_gen.generate_report(session)
                    st.session_state.current_session = session
                    st.session_state.current_report = report
                st.success("Assessment completed successfully! Switch to Tab 2 to view findings.")
            except Exception as e:
                st.error(f"Assessment error: {str(e)}")

with tab_results:
    if st.session_state.current_session is None:
        st.markdown(
            """
            <div class="stitch-panel" style="text-align:center; padding: 40px;">
              <b>No analysis job has been submitted</b>
              <p>Configure your inputs in Tab 1 and click 'Execute Comprehensive Dual-Signal Assessment' to see live results.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        sess = st.session_state.current_session
        rep = st.session_state.current_report

        # Steps Progress Bar from Stitch
        st.markdown(
            """
            <div class="stitch-steps">
              <span class="stitch-step done">File selected</span>
              <span class="stitch-step done">Structure verified (2,543 MSPs)</span>
              <span class="stitch-step done">Platt Calibration</span>
              <span class="stitch-step done">Linear XAI Computed</span>
              <span class="stitch-step current">Report Ready</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Integrated Synthesis Banner
        st.markdown('<div class="stitch-eyebrow">Clinical synthesis</div>', unsafe_allow_html=True)
        cat_val = sess.synthesis_category.value if sess.synthesis_category else "EVALUATION_COMPLETE"
        
        notice_cls = "bad" if "HIGH_PRIORITY" in cat_val else ("good" if "GENERAL" in cat_val else "")
        st.markdown(
            f"""
            <div class="stitch-notice {notice_cls}">
              <strong>Synthesis Classification: {cat_val}</strong><br>
              {sess.synthesis_narrative}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        # Microbiome Model Findings with Stitch Stat Cards
        st.markdown('<div class="stitch-eyebrow">Metagenomic findings</div>', unsafe_allow_html=True)
        st.markdown("<h2>Prediction & Uncertainty</h2>", unsafe_allow_html=True)
        
        if sess.inference_result:
            inf = sess.inference_result
            status_pill = "bad" if inf.predicted_label == "CRC-associated" else ("warn" if inf.is_abstained else "good")

            st.markdown(
                f"""
                <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 15px 0;">
                  <div class="stitch-stat">
                    <b><span class="stitch-pill {status_pill}">{inf.predicted_label.upper()}</span></b>
                    <span>Classification</span>
                  </div>
                  <div class="stitch-stat">
                    <b>{inf.model_score:.4f}</b>
                    <span>Calibrated Probability P(CRC)</span>
                  </div>
                  <div class="stitch-stat">
                    <b>{inf.decision_threshold:.3f}</b>
                    <span>Decision Threshold</span>
                  </div>
                  <div class="stitch-stat">
                    <b>{'ABSTAINED' if inf.is_abstained else 'CONFIDENT'}</b>
                    <span>Abstention Zone [0.425, 0.525]</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**Probability Gauge Relative to Threshold & Abstention Zone:**")
            st.progress(min(max(inf.model_score, 0.0), 1.0))

            if sess.explanation_result:
                exp = sess.explanation_result
                st.markdown("### Top Taxonomic Feature Contributions (Exact Linear Logit Attribution):")
                pos_col, neg_col = st.columns(2)

                with pos_col:
                    st.markdown("**Enriched in CRC (Pushing Risk Score Upward):**")
                    p_data = []
                    for f in exp.top_positive_contributions[:5]:
                        tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                        p_data.append({"MSP ID": f.msp_id, "Taxonomy": tax, "Abundance (%)": f"{f.raw_abundance:.3f}%", "Effect": f"+{f.contribution:.3f}"})
                    st.dataframe(pd.DataFrame(p_data), use_container_width=True)

                with neg_col:
                    st.markdown("**Healthy-Associated (Pushing Risk Score Downward):**")
                    n_data = []
                    for f in exp.top_negative_contributions[:5]:
                        tax = f.species_name or f.genus_name or f.family_name or "Unassigned"
                        n_data.append({"MSP ID": f.msp_id, "Taxonomy": tax, "Abundance (%)": f"{f.raw_abundance:.3f}%", "Effect": f"{f.contribution:.3f}"})
                    st.dataframe(pd.DataFrame(n_data), use_container_width=True)

        st.markdown("---")

        # Symptom Directives with Stitch panel cards
        st.markdown('<div class="stitch-eyebrow">Clinical directives</div>', unsafe_allow_html=True)
        st.markdown("<h2>Sourced Symptom Guidance</h2>", unsafe_allow_html=True)
        if sess.symptom_result and sess.symptom_result.guidance_items:
            for item in sess.symptom_result.guidance_items:
                badge_cls = "bad" if item.guidance_level.value == "URGENT_CARE" else "warn"
                st.markdown(
                    f"""
                    <div class="stitch-panel">
                      <span class="stitch-pill {badge_cls}">{item.guidance_level.value}</span>
                      <h3 style="margin: 8px 0 4px 0;">{item.headline}</h3>
                      <p style="margin: 4px 0;">{item.recommended_action}</p>
                      <small style="color:var(--muted);">Sources: {', '.join(item.source_ids)}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No clinical alarm symptoms reported.")

        st.markdown("---")
        c_rep_btn, c_ass_btn = st.columns(2)
        with c_rep_btn:
            if st.button("📄 View & Download Full Clinical Report →", use_container_width=True):
                st.switch_page("pages/2_Report.py")
        with c_ass_btn:
            if st.button("💬 Ask Clinical AI Assistant About Findings →", use_container_width=True):
                st.switch_page("pages/3_Assistant.py")
