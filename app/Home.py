"""CRC Microbiome Analyst — Clinical Research Prototype Landing Page (Home.py)."""

import streamlit as st
from app.utils.styling import apply_custom_styling, render_disclaimer_banner

st.set_page_config(
    page_title="CRC Microbiome Analyst | Research Prototype",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_styling()
render_disclaimer_banner()

# Header & Hero
st.title("🔬 Colorectal Cancer Microbiome Analyst")
st.subheader("Dual-Stream Clinical Risk Assessment & Metagenomic Dysbiosis Platform")

st.markdown(
    """
    Welcome to the **CRC Microbiome Analyst**, a clinical research prototype designed to explore the intersection 
    of gut metagenomic dysbiosis and gastrointestinal symptom presentation.
    """
)

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📊 Dual-Signal Analysis")
    st.markdown(
        """
        Evaluate stool metagenomic species pan-genomes (MSPs) alongside independent clinical symptom questionnaires.
        - **Calibrated Prediction:** Rigorous L1-penalized logistic regression with Platt scaling.
        - **Abstention Protocol:** Explicit borderline uncertainty band [0.425, 0.525].
        """
    )
    if st.button("Start Analysis →", type="primary", use_container_width=True):
        st.switch_page("pages/1_Analysis.py")

with col2:
    st.markdown("### 📚 Sourced Education")
    st.markdown(
        """
        Explore authoritative medical information regarding colorectal cancer anatomy, warning signs, 
        and established screening modalities.
        - Backed by **USPSTF (2021)**, **NCI**, **CDC**, and **NHS** guidelines.
        - Educational review of polyp progression and stages.
        """
    )
    if st.button("Explore Education →", use_container_width=True):
        st.switch_page("pages/4_Education.py")

with col3:
    st.markdown("### 🔍 Model Evidence")
    st.markdown(
        """
        Inspect complete model transparency, international cohort generalizability, and cryptographic audit manifests.
        - **Kaggle CPU Run Hashes:** 13/13 SHA-256 verified outputs.
        - **Explainable AI:** Exact linear logit feature attributions.
        """
    )
    if st.button("View Model Evidence →", use_container_width=True):
        st.switch_page("pages/5_Model_Evidence.py")

st.markdown("---")

# Regulatory & Clinical Bounds Card
with st.container():
    st.markdown("### ⚖️ Clinical & Ethical Boundary Commitments")
    st.markdown(
        """
        1. **Strict Research Scope:** This application is strictly an investigative software prototype for clinical researchers 
           and health informatics professionals. It is **not FDA-cleared** or CE-marked as a medical device.
        2. **Non-Exclusion Invariant:** A low or 'healthy-like' microbiome probability score **never rules out** colorectal cancer, 
           adenomatous polyps, or other gastrointestinal lesions.
        3. **Standard of Care:** Screening colonoscopy and recommended guideline tests (such as FIT or stool DNA) remain 
           the definitive clinical standard for prevention and diagnosis.
        4. **Zero Test Contamination:** All reported model validation metrics represent strictly untouched, pre-registered test partition samples.
        """
    )

st.sidebar.info("💡 **Navigation:** Use the sidebar to navigate between Analysis, Clinical Reports, AI Assistant, Education, and Model Evidence.")
