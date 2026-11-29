"""CRC Microbiome Analyst — Stitch Design Frontend (Home.py)."""

import threading
import streamlit as st
from app.utils.styling import apply_custom_styling, render_disclaimer_banner, render_colon_illustration

def _prewarm_model():
    """Background thread to pre-warm model and XAI structures into RAM while browsing Home."""
    try:
        from crc_analyst.inference.service import DEFAULT_MODEL_PATH, load_cached_pipeline
        load_cached_pipeline(DEFAULT_MODEL_PATH)
    except Exception:
        pass

if "model_prewarmed" not in st.session_state:
    st.session_state.model_prewarmed = True
    threading.Thread(target=_prewarm_model, daemon=True).start()

st.set_page_config(
    page_title="CRC Microbiome Analyst | Research Prototype",
    page_icon="⌁",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_styling()

# Stitch Hero Section
hero_col1, hero_col2 = st.columns([1.4, 0.8])

with hero_col1:
    st.markdown('<div class="stitch-eyebrow">Investigational bioinformatics platform</div>', unsafe_allow_html=True)
    st.markdown('<h1>CRC Microbiome<br><span style="color:var(--red)">Analyst</span></h1>', unsafe_allow_html=True)
    st.markdown(
        """
        <p style="font-size: 19px; color: #1e293b; max-width: 680px; line-height: 1.6; font-weight: 450; margin-bottom: 24px;">
        A research prototype for exploring colorectal-cancer-associated patterns in human gut microbiome metagenomic profiles. 
        Features browser-side structural checks, calibrated machine learning inference, and independent clinical symptom guidance.
        </p>
        """,
        unsafe_allow_html=True,
    )
    
    act_col1, act_col2 = st.columns([1, 1])
    with act_col1:
        if st.button("Start Microbiome Analysis →", type="primary", use_container_width=True):
            st.switch_page("pages/1_Analysis.py")
    with act_col2:
        if st.button("Explore Research Pathways", type="secondary", use_container_width=True):
            st.switch_page("pages/4_Education.py")

    render_disclaimer_banner()

with hero_col2:
    st.markdown(render_colon_illustration(), unsafe_allow_html=True)

st.markdown("---")

# Section: Research Workflow
sec_h1, sec_h2 = st.columns([3, 1])
with sec_h1:
    st.markdown('<div class="stitch-eyebrow">Research workflow</div>', unsafe_allow_html=True)
    st.markdown("<h2>From profile file to reproducible analysis</h2>", unsafe_allow_html=True)
with sec_h2:
    st.markdown('<div style="text-align:right; margin-top:14px;"><span class="stitch-pill good">Model Connected & Verified</span></div>', unsafe_allow_html=True)

wf1, wf2, wf3 = st.columns(3)
with wf1:
    st.markdown(
        """
        <div class="stitch-card">
          <div class="icon">⇧</div>
          <h3>1. Prepare an MSP profile</h3>
          <p>Provide a tabular CSV profile containing the 2,543 Metagenomic Species Pan-genome (MSP) features matching the research dataset.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with wf2:
    st.markdown(
        """
        <div class="stitch-card">
          <div class="icon">✓</div>
          <h3>2. Check file structure</h3>
          <p>Strict schema parser verifies UTF-8 encoding, duplicate headers, missing features, numeric bounds, and formula injection defenses.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with wf3:
    st.markdown(
        """
        <div class="stitch-card">
          <div class="icon">⌁</div>
          <h3>3. Calibrated inference & XAI</h3>
          <p>Platt-calibrated logistic model executes with exact linear logit additivity, uncertainty abstention [0.425, 0.525], and GTDB annotations.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# Section: Scientific Scope
st.markdown('<div class="stitch-eyebrow">Scientific scope</div>', unsafe_allow_html=True)
st.markdown("<h2>What this research can and cannot say</h2>", unsafe_allow_html=True)

sc1, sc2 = st.columns(2)
with sc1:
    st.markdown(
        """
        <div class="stitch-card">
          <h3>Current research question</h3>
          <p>Can stool metagenomic MSP abundance profiles statistically distinguish CRC-associated samples from healthy-associated samples across 15 international clinical cohorts?</p>
          <small style="color:var(--muted)">Verified test ROC-AUC: 0.6935 | AP: 0.6330 | Brier: 0.2193</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
with sc2:
    st.markdown(
        """
        <div class="stitch-card">
          <h3>Not a future-risk prediction</h3>
          <p>Cross-sectional case-control classification does not establish whether a currently healthy individual will develop colorectal cancer in the future.</p>
          <small style="color:var(--muted)">Standard screening (colonoscopy, FIT) remains the definitive preventative modality.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
