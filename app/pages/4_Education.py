"""Patient & Clinician Educational Hub with Stitch Design (4_Education.py)."""

from pathlib import Path
import streamlit as st
import yaml

from app.utils.styling import apply_custom_styling, render_disclaimer_banner

st.set_page_config(page_title="Education | CRC Microbiome Analyst", page_icon="📚", layout="wide")
apply_custom_styling()

st.caption("Home / About & limitations")
st.markdown('<div class="stitch-eyebrow">Scientific methodology & governance</div>', unsafe_allow_html=True)
st.title("Medical Educational Hub")
st.markdown("<p>Authoritative clinical guidance, polyp progression biology, and gut metagenomics science.</p>", unsafe_allow_html=True)

render_disclaimer_banner()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Anatomy & Polyp Biology",
    "2. Symptoms & Risks",
    "3. Official Screening Guidelines",
    "4. Microbiome Science & MSPs",
    "5. Authoritative Clinical Sources",
])

with tab1:
    fpath = Path("content/education/01_what_is_crc.md")
    if fpath.exists():
        st.markdown(fpath.read_text(encoding="utf-8"))

with tab2:
    fpath = Path("content/education/02_symptoms_and_risks.md")
    if fpath.exists():
        st.markdown(fpath.read_text(encoding="utf-8"))

with tab3:
    fpath = Path("content/education/03_screening_overview.md")
    if fpath.exists():
        st.markdown(fpath.read_text(encoding="utf-8"))

with tab4:
    fpath = Path("content/education/04_microbiome_science.md")
    if fpath.exists():
        st.markdown(fpath.read_text(encoding="utf-8"))

with tab5:
    st.markdown('<div class="stitch-eyebrow">Registered guidelines</div>', unsafe_allow_html=True)
    st.markdown("<h3>Verified Clinical Sources Registry</h3>", unsafe_allow_html=True)
    sources_path = Path("content/sources.yaml")
    if sources_path.exists():
        with open(sources_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        for s in data.get("sources", []):
            with st.expander(f"{s['id']}: {s['title']} ({s['publisher']})", expanded=True):
                st.write(f"**Key Recommendation:** {s.get('key_recommendation')}")
                st.markdown(f"🔗 [Official Link]({s['url']}) | *Status: {s.get('status')}*")
