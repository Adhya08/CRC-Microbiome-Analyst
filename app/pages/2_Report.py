"""Clinical Summary Report View and Printable Export Page (2_Report.py)."""

import streamlit as st

from app.utils.styling import apply_custom_styling, render_disclaimer_banner
from crc_analyst.report.generator import ReportGenerator

st.set_page_config(page_title="Clinical Report | CRC Microbiome Analyst", page_icon="📄", layout="wide")
apply_custom_styling()
render_disclaimer_banner()

st.title("📄 Clinical Summary Report")

@st.cache_resource
def get_cached_report_gen():
    return ReportGenerator()

if "current_session" not in st.session_state or st.session_state.current_session is None:
    st.info("No completed assessment report is currently loaded. Please run an assessment in the **Analysis** tab first.")
    if st.button("← Go to Analysis"):
        st.switch_page("pages/1_Analysis.py")
else:
    sess = st.session_state.current_session
    rep_gen = get_cached_report_gen()
    st.session_state.report_gen = rep_gen

    report = st.session_state.get("current_report") or rep_gen.generate_report(sess)

    # Render download buttons at the top (omitting questions and bottom disclaimer from report view)
    html_data = rep_gen.generate_printable_html(sess, report, include_questions=False, include_disclaimer=False)
    md_data = rep_gen.generate_markdown(sess, report, include_questions=False, include_disclaimer=False)

    dcol1, dcol2, dcol3 = st.columns([1, 1, 2])
    with dcol1:
        st.download_button(
            "🖨️ Download Printable HTML",
            data=html_data,
            file_name=f"{report.report_id}.html",
            mime="text/html",
            type="primary",
            use_container_width=True,
        )
    with dcol2:
        st.download_button(
            "📝 Download Markdown",
            data=md_data,
            file_name=f"{report.report_id}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with dcol3:
        if st.button("💬 Discuss Report with Clinical Assistant →", use_container_width=True):
            st.switch_page("pages/3_Assistant.py")

    st.markdown("---")

    # Render Markdown Preview directly
    st.markdown(md_data)
