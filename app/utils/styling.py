"""Design system styles, tokens, and WCAG AA CSS injection for Streamlit application (Prompt 13)."""

import streamlit as st

PRIMARY_TEAL = "#0F4C5C"
CORAL_ACCENT = "#E36414"
SLATE_TEXT = "#0F172A"
LIGHT_CREAM = "#F8FAFC"
WHITE_CARD = "#FFFFFF"
BORDER_COLOR = "#CBD5E1"

RESEARCH_DISCLAIMER_TEXT = (
    "Research prototype only. Not approved for diagnostic use. "
    "A healthy-like result never rules out colorectal cancer. Always consult a qualified physician."
)


def apply_custom_styling() -> None:
    """Inject WCAG 2.1 AA compliant CSS styling into current Streamlit page."""
    css = f"""
    <style>
      /* Main page background and typography */
      .stApp {{
        background-color: {LIGHT_CREAM};
        color: {SLATE_TEXT};
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      }}
      
      /* Primary headers */
      h1, h2, h3 {{
        color: {PRIMARY_TEAL} !important;
        font-weight: 700 !important;
      }}
      
      /* Research disclaimer banner */
      .crc-disclaimer-banner {{
        background-color: #FEF3C7;
        border-left: 5px solid {CORAL_ACCENT};
        padding: 12px 18px;
        border-radius: 4px;
        color: #92400E;
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 24px;
      }}
      
      /* Card containers */
      .crc-card {{
        background-color: {WHITE_CARD};
        border: 1px solid {BORDER_COLOR};
        border-radius: 8px;
        padding: 20px 24px;
        margin-bottom: 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
      }}
      
      /* Badges */
      .crc-badge {{
        display: inline-block;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
      }}
      .crc-badge-urgent {{ background-color: #FEE2E2; color: #991B1B; }}
      .crc-badge-crc {{ background-color: #FFEDD5; color: #9A3412; }}
      .crc-badge-healthy {{ background-color: #DCFCE7; color: #166534; }}
      .crc-badge-inconclusive {{ background-color: #F1F5F9; color: #475569; }}
      
      /* Accessible Buttons */
      button[kind="primary"] {{
        background-color: {PRIMARY_TEAL} !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
      }}
      button[kind="secondary"] {{
        background-color: #FFFFFF !important;
        color: {PRIMARY_TEAL} !important;
        border: 1px solid {PRIMARY_TEAL} !important;
        border-radius: 6px !important;
      }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_disclaimer_banner() -> None:
    """Render prominent regulatory and clinical boundary banner."""
    st.markdown(
        f'<div class="crc-disclaimer-banner"><strong>Research Prototype Boundary:</strong> {RESEARCH_DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )
