"""Design system styles, tokens, and WCAG AA CSS injection from Stitch design (Prompt 13)."""

import streamlit as st

# Design tokens extracted from stitch design.html
NAVY = "#17324d"
INK = "#183047"
MUTED = "#637487"
TEAL = "#168c88"
TEAL2 = "#e7f5f3"
RED = "#a43a50"
ROSE = "#fff1f3"
BG = "#f4f7fa"
LINE = "#dce5ec"
WHITE = "#ffffff"
AMBER = "#98651a"
AMBERBG = "#fff6e5"

RESEARCH_DISCLAIMER_TEXT = (
    "Research use only. This prototype is not a diagnostic, screening, or treatment tool. "
    "It cannot determine whether a person has cancer or will develop cancer. A healthy-like result never rules out colorectal cancer."
)


def apply_custom_styling() -> None:
    """Inject exact Stitch design CSS into Streamlit page."""
    css = f"""
    <style>
      :root {{
        --navy: {NAVY};
        --ink: {INK};
        --muted: {MUTED};
        --teal: {TEAL};
        --teal2: {TEAL2};
        --red: {RED};
        --rose: {ROSE};
        --bg: {BG};
        --line: {LINE};
        --white: {WHITE};
        --amber: {AMBER};
        --amberbg: {AMBERBG};
        --shadow: 0 8px 28px #17324d0c;
      }}

      /* Base app style */
      .stApp {{
        background: var(--bg);
        color: var(--ink);
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
      }}

      h1 {{
        font-size: clamp(30px, 3.5vw, 44px) !important;
        line-height: 1.1 !important;
        letter-spacing: -0.04em !important;
        color: var(--navy) !important;
        font-weight: 800 !important;
      }}

      h2 {{
        font-size: 24px !important;
        line-height: 1.25 !important;
        color: var(--navy) !important;
        letter-spacing: -0.025em !important;
        font-weight: 750 !important;
      }}

      h3 {{
        font-size: 16px !important;
        color: var(--navy) !important;
        font-weight: 700 !important;
      }}

      /* Main content text color */
      [data-testid="stMain"] p,
      [data-testid="stMain"] div:not([class*="stitch-"]):not([class*="badge"]):not([class*="hero"]):not([class*="alert"]),
      [data-testid="stMain"] span:not([class*="stitch-"]):not([class*="badge"]),
      [data-testid="stMain"] label {{
        color: var(--ink);
      }}

      /* Sidebar navigation and text: white and light styling */
      [data-testid="stSidebar"],
      section[data-testid="stSidebar"] {{
        background-color: #17324d !important;
      }}

      [data-testid="stSidebar"] *,
      [data-testid="stSidebar"] p,
      [data-testid="stSidebar"] span,
      [data-testid="stSidebar"] div,
      [data-testid="stSidebar"] label,
      [data-testid="stSidebar"] a {{
        color: #f1f5f9 !important;
      }}

      /* Streamlit navigation items in sidebar */
      [data-testid="stSidebarNav"] a {{
        border-radius: 8px !important;
        margin-bottom: 2px !important;
        padding: 6px 12px !important;
        transition: all 0.15s ease-in-out !important;
      }}

      [data-testid="stSidebarNav"] a span {{
        color: #e2e8f0 !important;
        font-weight: 500 !important;
        font-size: 14px !important;
      }}

      [data-testid="stSidebarNav"] a:hover {{
        background-color: rgba(255, 255, 255, 0.12) !important;
      }}

      [data-testid="stSidebarNav"] a:hover span {{
        color: #ffffff !important;
      }}

      /* Active page in sidebar */
      [data-testid="stSidebarNav"] a[aria-current="page"],
      [data-testid="stSidebarNav"] li[aria-current="page"] a,
      [data-testid="stSidebarNav"] a.active {{
        background-color: rgba(22, 140, 136, 0.35) !important;
        border-left: 3px solid #38bdf8 !important;
      }}

      [data-testid="stSidebarNav"] a[aria-current="page"] span,
      [data-testid="stSidebarNav"] li[aria-current="page"] a span,
      [data-testid="stSidebarNav"] a.active span {{
        color: #ffffff !important;
        font-weight: 700 !important;
      }}

      /* Fallback for native nav links in different Streamlit versions */
      ul[data-testid="stSidebarNavItems"] a span,
      nav[data-testid="stSidebarNav"] a span {{
        color: #f1f5f9 !important;
      }}

      /* Eyebrow badge */
      .stitch-eyebrow {{
        color: var(--red);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        margin-bottom: 6px;
      }}

      /* Notice boxes from Stitch */
      .stitch-notice {{
        border: 1px solid #ead7aa;
        background: var(--amberbg);
        color: #77511a;
        padding: 13px 16px;
        border-radius: 10px;
        font-size: 13px;
        margin: 14px 0;
        line-height: 1.5;
      }}
      .stitch-notice strong {{
        color: #68440f;
      }}
      .stitch-notice.good {{
        border-color: #c5e6df;
        background: #effaf7;
        color: #22695e;
      }}
      .stitch-notice.bad {{
        border-color: #efc7cf;
        background: #fff4f5;
        color: #92364b;
      }}

      /* Stitch Hero Container */
      .stitch-hero {{
        background: linear-gradient(115deg, #fff 0%, #fff 64%, #edf7f7 100%);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 34px;
        box-shadow: var(--shadow);
        margin-bottom: 24px;
      }}

      /* Abstract Colon Art Illustration from Stitch */
      .hero-art-container {{
        background: #f0f7f7;
        border-radius: 14px;
        min-height: 190px;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 20px;
      }}
      .colon {{
        width: 190px;
        height: 150px;
        position: relative;
        border: 13px solid #287d80;
        border-radius: 46px 46px 32px 32px;
        border-bottom-color: transparent;
        filter: drop-shadow(0 6px 0 #c6e4e1);
      }}
      .colon:before {{
        content: "";
        position: absolute;
        left: -13px;
        bottom: -9px;
        width: 13px;
        height: 48px;
        background: #287d80;
        border-radius: 10px;
      }}
      .colon:after {{
        content: "";
        position: absolute;
        right: 28px;
        bottom: -13px;
        width: 46px;
        height: 13px;
        background: #287d80;
        border-radius: 10px;
      }}
      .colon span {{
        position: absolute;
        right: 17px;
        bottom: -27px;
        width: 16px;
        height: 27px;
        background: #287d80;
        border-radius: 0 0 9px 9px;
      }}

      /* Stitch Card Component */
      .stitch-card {{
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 22px;
        box-shadow: var(--shadow);
        height: 100%;
      }}
      .stitch-card .icon {{
        width: 38px;
        height: 38px;
        border-radius: 11px;
        background: var(--teal2);
        color: var(--teal);
        display: grid;
        place-items: center;
        font-size: 18px;
        margin-bottom: 12px;
      }}

      /* Stitch Panels */
      .stitch-panel {{
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 24px;
        margin-top: 16px;
        box-shadow: var(--shadow);
      }}

      /* Stitch Stats Grid */
      .stitch-stat {{
        padding: 14px;
        background: #f6f9fb;
        border-radius: 10px;
        border: 1px solid var(--line);
        text-align: center;
      }}
      .stitch-stat b {{
        display: block;
        font-size: 24px;
        color: var(--navy);
      }}
      .stitch-stat span {{
        font-size: 12px;
        color: var(--muted);
      }}

      /* Stitch Steps */
      .stitch-steps {{
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin: 15px 0;
      }}
      .stitch-step {{
        font-size: 12px;
        padding: 6px 12px;
        border-radius: 20px;
        background: #edf1f4;
        color: #65788a;
      }}
      .stitch-step.current {{
        background: var(--teal2);
        color: #116d69;
        font-weight: 800;
      }}
      .stitch-step.done {{
        background: #e8f5ef;
        color: #26724e;
        font-weight: 600;
      }}

      /* Pills */
      .stitch-pill {{
        display: inline-block;
        border-radius: 30px;
        padding: 4px 10px;
        background: #edf1f4;
        color: #586b7d;
        font-size: 11px;
        font-weight: 700;
      }}
      .stitch-pill.warn {{
        background: var(--amberbg);
        color: var(--amber);
      }}
      .stitch-pill.good {{
        background: #effaf7;
        color: #22695e;
      }}
      .stitch-pill.bad {{
        background: #fff4f5;
        color: var(--red);
      }}

      /* Custom button styling */
      button[kind="primary"] {{
        background-color: var(--navy) !important;
        border-color: var(--navy) !important;
        color: #fff !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
      }}
      button[kind="secondary"] {{
        background-color: #fff !important;
        border: 1px solid var(--navy) !important;
        color: var(--navy) !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
      }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_disclaimer_banner() -> None:
    """Render Stitch design notice banner."""
    st.markdown(
        f'<div class="stitch-notice"><strong>Research use only.</strong> {RESEARCH_DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )


def render_colon_illustration() -> str:
    """Return HTML for the Stitch abstract colon illustration."""
    return '<div class="hero-art-container"><div class="colon"><span></span></div></div>'
