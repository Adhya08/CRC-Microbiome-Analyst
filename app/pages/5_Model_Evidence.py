"""Model Evidence, Cryptographic Audit, and Validation Metrics with Stitch Design (5_Model_Evidence.py)."""

import json
from pathlib import Path
import pandas as pd
import streamlit as st

from app.utils.styling import apply_custom_styling, render_disclaimer_banner

st.set_page_config(page_title="Model Evidence | CRC Microbiome Analyst", page_icon="🔍", layout="wide")
apply_custom_styling()

st.caption("Home / Research dashboard")
st.markdown('<div class="stitch-eyebrow">Model evaluation & audit</div>', unsafe_allow_html=True)
st.title("Research Validation Dashboard")
st.markdown("<p>Measured held-out metrics, diagnostic curves, and cryptographic SHA-256 integrity audits.</p>", unsafe_allow_html=True)

render_disclaimer_banner()

tab_metrics, tab_curves, tab_cohorts, tab_hashes = st.tabs([
    "1. Locked Test Partition Metrics (N=391)",
    "2. Diagnostic Curves & Calibration",
    "3. Cohort Generalizability & Taxa Drivers",
    "4. Cryptographic Hashes & Kaggle Audit",
])

with tab_metrics:
    st.markdown('<div class="stitch-eyebrow">Untouched test partition</div>', unsafe_allow_html=True)
    st.markdown("<h3>Measured Test Performance (N=391: 170 CRC, 221 Control)</h3>", unsafe_allow_html=True)
    st.caption("Evaluated strictly once following formal unlock command. Pre-registered operating threshold: 0.475.")

    st.markdown(
        """
        <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 15px 0;">
          <div class="stitch-stat">
            <b>0.6935</b>
            <span>ROC-AUC [0.635, 0.745]</span>
          </div>
          <div class="stitch-stat">
            <b>0.6330</b>
            <span>Average Precision (AP)</span>
          </div>
          <div class="stitch-stat">
            <b>0.2193</b>
            <span>Calibrated Brier Score</span>
          </div>
          <div class="stitch-stat">
            <b>81.21%</b>
            <span>Answered Specificity</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("#### Comprehensive Performance Table:")
    perf_data = [
        {"Metric": "ROC-AUC", "Value": "0.6935", "95% CI": "[0.6353, 0.7446]", "Clinical Significance": "Significant signal above chance (0.500) across 15 global cohorts"},
        {"Metric": "Average Precision (PR-AUC)", "Value": "0.6330", "95% CI": "[0.5742, 0.7063]", "Clinical Significance": "+19.82% absolute lift over baseline prevalence (43.48%)"},
        {"Metric": "Calibrated Brier Score", "Value": "0.2193", "95% CI": "[0.2076, 0.2322]", "Clinical Significance": "Well-calibrated Platt scaling probabilities"},
        {"Metric": "Expected Calibration Error (ECE)", "Value": "0.1584", "95% CI": "N/A", "Clinical Significance": "Uniform binning reliability index"},
        {"Metric": "Full Test Sensitivity", "Value": "0.5647 (96/170)", "95% CI": "N/A", "Clinical Significance": "Detection rate at locked operating threshold (0.475)"},
        {"Metric": "Full Test Specificity", "Value": "0.7738 (171/221)", "95% CI": "N/A", "Clinical Significance": "Exclusion rate for disease-free controls"},
        {"Metric": "Abstention Rate ([0.425, 0.525])", "Value": "25.06% (98/391)", "95% CI": "N/A", "Clinical Significance": "High-entropy borderline samples withheld from forced call"},
        {"Metric": "Answered Test Specificity", "Value": "81.21% (134/165)", "95% CI": "N/A", "Clinical Significance": "Lifted by +3.83% via abstention protocol"},
        {"Metric": "Answered Test Accuracy", "Value": "70.65% (207/293)", "95% CI": "N/A", "Clinical Significance": "Overall correct classification rate for answered samples"},
    ]
    st.table(pd.DataFrame(perf_data))

with tab_curves:
    st.markdown('<div class="stitch-eyebrow">Diagnostic curves</div>', unsafe_allow_html=True)
    st.markdown("<h3>Empirical Validation Plots</h3>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        roc_img = Path("reports/figures/roc_curve.png")
        if roc_img.exists():
            st.image(str(roc_img), caption="Receiver Operating Characteristic (ROC) Curve (AUC = 0.6935)")
    with c2:
        pr_img = Path("reports/figures/pr_curve.png")
        if pr_img.exists():
            st.image(str(pr_img), caption="Precision-Recall Curve (AP = 0.6330 vs 0.435 baseline)")

    c3, c4 = st.columns(2)
    with c3:
        cal_img = Path("reports/figures/calibration_curve.png")
        if cal_img.exists():
            st.image(str(cal_img), caption="Calibration Curve (Platt Sigmoidal Scaling)")
    with c4:
        cm_img = Path("reports/figures/confusion_matrix.png")
        if cm_img.exists():
            st.image(str(cm_img), caption="Confusion Matrix on Locked Test Partition (N=391)")

with tab_cohorts:
    st.markdown('<div class="stitch-eyebrow">Cross-cohort validation</div>', unsafe_allow_html=True)
    st.markdown("<h3>International Cohort Generalizability</h3>", unsafe_allow_html=True)
    cohort_csv = Path("reports/model_evidence/cohort_generalizability.csv")
    if cohort_csv.exists():
        st.dataframe(pd.read_csv(cohort_csv), use_container_width=True)

    st.markdown("### Top Global Taxonomic Coefficients (L1-SAGA)")
    coeff_csv = Path("reports/model_evidence/top_global_coefficients.csv")
    if coeff_csv.exists():
        df_c = pd.read_csv(coeff_csv)
        st.dataframe(df_c.head(30), use_container_width=True)

with tab_hashes:
    st.markdown('<div class="stitch-eyebrow">Cryptographic manifest</div>', unsafe_allow_html=True)
    st.markdown("<h3>Integrity Hashes & Kaggle Audit</h3>", unsafe_allow_html=True)
    manifest_path = Path("reports/model_evidence/index.json")
    if manifest_path.exists():
        with open(manifest_path, "r", encoding="utf-8") as f:
            idx_data = json.load(f)
        st.json(idx_data)
    
    st.markdown("#### Kaggle Execution Record:")
    st.markdown(
        """
        - **Kernel:** `adhyakulshreshtha/crc-analyst-model-training` (Version 13, Status: COMPLETE)
        - **CPU Container:** Linux Debian, Python 3.10.12, scikit-learn 1.6.1
        - **Verification:** 13/13 SHA-256 output hashes verified via `scripts/ingest_stage_b.py`
        """
    )
