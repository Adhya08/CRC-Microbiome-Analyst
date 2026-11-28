"""Dual-Stream Clinical Analysis & Assessment Page (1_Analysis.py)."""

from pathlib import Path
import pandas as pd
import streamlit as st

from app.utils.styling import apply_custom_styling, render_disclaimer_banner
from crc_analyst.agent.orchestrator import AssessmentOrchestrator, AssessmentSession
from crc_analyst.report.generator import ReportGenerator
from crc_analyst.symptoms.engine import SymptomInput

st.set_page_config(page_title="Assessment | CRC Microbiome Analyst", page_icon="🧬", layout="wide")
apply_custom_styling()
render_disclaimer_banner()

st.title("🧬 Dual-Signal Clinical Assessment")
st.markdown("Integrate stool metagenomic taxonomic profiles with structured clinical symptom screening.")

# Initialize session state objects
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = AssessmentOrchestrator()
if "report_gen" not in st.session_state:
    st.session_state.report_gen = ReportGenerator()
if "current_session" not in st.session_state:
    st.session_state.current_session = None
if "current_report" not in st.session_state:
    st.session_state.current_report = None

tab_intake, tab_results = st.tabs(["1. Clinical Intake & Profile Selection", "2. Assessment Results & Findings"])

with tab_intake:
    col_sym, col_mb = st.columns(2)

    with col_sym:
        st.markdown("### 📋 Stream A: Clinical Symptom Intake")
        st.caption("Deterministic medical rules strictly independent of machine learning models.")

        age = st.number_input("Patient Age (Years)", min_value=18, max_value=105, value=52, step=1)
        duration_weeks = st.slider("Duration of Current Digestive Symptoms (Weeks)", min_value=0, max_value=24, value=4)

        st.markdown("**Reported Symptoms & Alarm Signs:**")
        sym_bleeding_acute = st.checkbox("Severe acute rectal bleeding (large volume or accompanied by dizziness)")
        sym_pain_acute = st.checkbox("Severe acute or intractable abdominal pain")
        sym_bleeding = st.checkbox("Persistent or recurrent rectal bleeding / hematochezia")
        sym_bowel_habit = st.checkbox("Change in bowel habits (looser stools, persistent constipation, or stool narrowing)")
        sym_weight_loss = st.checkbox("Unexplained involuntary weight loss")
        sym_anemia = st.checkbox("Known unexplained iron deficiency anemia")
        sym_fam_hist = st.checkbox("First-degree relative diagnosed with colorectal cancer or advanced adenoma")

    with col_mb:
        st.markdown("### 🧪 Stream B: Metagenomic Profile Intake")
        st.caption("Metagenomic Species Pan-genome (MSP) relative abundance profile (2,543 features).")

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
                st.success(f"Loaded {target_path.name} ({len(selected_csv_bytes):,} bytes).")
            else:
                st.error("Demo profile not found.")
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
            # Construct SymptomInput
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

            # Create new session & execute
            session = AssessmentSession()
            try:
                with st.spinner("Executing calibrated model inference and deterministic clinical rules..."):
                    st.session_state.orchestrator.run_comprehensive_flow(session, selected_csv_bytes, s_inp)
                    report = st.session_state.report_gen.generate_report(session)
                    st.session_state.current_session = session
                    st.session_state.current_report = report
                st.success("Assessment completed successfully! Switch to the 'Assessment Results & Findings' tab to view details.")
            except Exception as e:
                st.error(f"Assessment error: {str(e)}")

with tab_results:
    if st.session_state.current_session is None:
        st.info("No active assessment has been run yet. Configure your inputs in Tab 1 and click 'Execute Comprehensive Assessment'.")
    else:
        sess = st.session_state.current_session
        rep = st.session_state.current_report

        # Integrated Synthesis Banner
        st.markdown("### 1. Integrated Clinical Synthesis")
        cat_val = sess.synthesis_category.value if sess.synthesis_category else "EVALUATION_COMPLETE"
        
        if "HIGH_PRIORITY" in cat_val:
            st.error(f"**Classification: {cat_val}**\n\n{sess.synthesis_narrative}")
        elif "PROMPT" in cat_val:
            st.warning(f"**Classification: {cat_val}**\n\n{sess.synthesis_narrative}")
        elif "BORDERLINE" in cat_val:
            st.info(f"**Classification: {cat_val}**\n\n{sess.synthesis_narrative}")
        else:
            st.success(f"**Classification: {cat_val}**\n\n{sess.synthesis_narrative}")

        st.markdown("---")

        # Microbiome Model Findings
        st.markdown("### 2. Microbiome Metagenomic Findings")
        if sess.inference_result:
            inf = sess.inference_result
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Predicted Status", inf.predicted_label.upper())
            m2.metric("Calibrated Probability P(CRC)", f"{inf.model_score:.4f}")
            m3.metric("Decision Threshold", f"{inf.decision_threshold:.3f}")
            m4.metric("Abstention Zone [0.425, 0.525]", "ABSTAINED" if inf.is_abstained else "CONFIDENT")

            # Probability visual gauge
            st.markdown("**Probability Gauge Relative to Decision Threshold & Abstention Zone:**")
            st.progress(min(max(inf.model_score, 0.0), 1.0))

            if sess.explanation_result:
                exp = sess.explanation_result
                st.markdown("#### Top Taxonomic Feature Contributions (Exact Linear Logit Attribution):")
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

        # Symptom Directives
        st.markdown("### 3. Sourced Symptom Guidance Directives")
        if sess.symptom_result:
            sym = sess.symptom_result
            if sym.guidance_items:
                for item in sym.guidance_items:
                    with st.expander(f"[{item.guidance_level.value}] {item.headline}", expanded=True):
                        st.write(item.recommended_action)
                        st.caption(f"Sources: {', '.join(item.source_ids)}")
            else:
                st.write("No clinical red-flag symptoms reported.")

        st.markdown("---")
        c_rep_btn, c_ass_btn = st.columns(2)
        with c_rep_btn:
            if st.button("📄 View & Download Full Clinical Report →", use_container_width=True):
                st.switch_page("pages/2_Report.py")
        with c_ass_btn:
            if st.button("💬 Ask Clinical AI Assistant About Findings →", use_container_width=True):
                st.switch_page("pages/3_Assistant.py")
