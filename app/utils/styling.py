"""Design system styles, tokens, and WCAG AA CSS injection from Stitch design (Prompt 13)."""

import streamlit as st

# Design tokens extracted from stitch design.html
NAVY = "#0f2d4a"
INK = "#1e293b"
MUTED = "#475569"
TEAL = "#0d9488"
TEAL_DARK = "#0f766e"
TEAL2 = "#f0fdfa"
RED = "#991b1b"
ROSE = "#fef2f2"
BG = "#f8fafc"
LINE = "#e2e8f0"
WHITE = "#ffffff"
AMBER = "#92400e"
AMBERBG = "#fffbeb"
AMBER_BORDER = "#fde68a"

RESEARCH_DISCLAIMER_TEXT = (
    "Research use only. This prototype is not a diagnostic, screening, or treatment tool. "
    "It cannot determine whether a person has cancer or will develop cancer. A healthy-like result never rules out colorectal cancer."
)


def apply_custom_styling() -> None:
    """Inject exact Stitch design CSS into Streamlit page with high-contrast accessibility."""
    css = f"""
    <style>
      :root {{
        --navy: {NAVY};
        --ink: {INK};
        --muted: {MUTED};
        --teal: {TEAL};
        --teal-dark: {TEAL_DARK};
        --teal2: {TEAL2};
        --red: {RED};
        --rose: {ROSE};
        --bg: {BG};
        --line: {LINE};
        --white: {WHITE};
        --amber: {AMBER};
        --amberbg: {AMBERBG};
        --amber-border: {AMBER_BORDER};
        --shadow: 0 4px 16px rgba(15, 45, 74, 0.05);
        --shadow-hover: 0 8px 24px rgba(15, 45, 74, 0.09);
      }}

      /* Base app layout & typography */
      .stApp {{
        background-color: var(--bg) !important;
        color: var(--ink) !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif !important;
      }}

      /* Top Header */
      header[data-testid="stHeader"] {{
        background-color: var(--bg) !important;
      }}

      /* Sidebar Overrides — Crisp, High-Contrast Light Theme */
      [data-testid="stSidebar"] {{
        background-color: var(--white) !important;
        border-right: 1px solid var(--line) !important;
      }}

      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
      [data-testid="stSidebar"] label {{
        color: var(--ink) !important;
        font-weight: 600 !important;
      }}

      [data-testid="stSidebarNav"] {{
        background-color: var(--white) !important;
        padding-top: 0.8rem !important;
      }}

      [data-testid="stSidebarNav"] a {{
        border-radius: 9px !important;
        padding: 9px 14px !important;
        margin-bottom: 3px !important;
        transition: all 0.15s ease-in-out !important;
      }}

      [data-testid="stSidebarNav"] a span {{
        color: #334155 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
      }}

      [data-testid="stSidebarNav"] a:hover {{
        background-color: #f1f5f9 !important;
      }}

      [data-testid="stSidebarNav"] a:hover span {{
        color: var(--teal) !important;
        font-weight: 600 !important;
      }}

      [data-testid="stSidebarNav"] a[aria-current="page"] {{
        background-color: var(--teal2) !important;
        border-left: 4px solid var(--teal) !important;
      }}

      [data-testid="stSidebarNav"] a[aria-current="page"] span {{
        color: var(--teal-dark) !important;
        font-weight: 750 !important;
      }}

      /* Heading typography */
      h1 {{
        font-size: clamp(32px, 3.8vw, 46px) !important;
        line-height: 1.12 !important;
        letter-spacing: -0.035em !important;
        color: var(--navy) !important;
        font-weight: 800 !important;
        margin-top: 4px !important;
        margin-bottom: 12px !important;
      }}

      h2 {{
        font-size: 24px !important;
        line-height: 1.25 !important;
        color: var(--navy) !important;
        letter-spacing: -0.025em !important;
        font-weight: 750 !important;
        margin-top: 14px !important;
        margin-bottom: 8px !important;
      }}

      h3 {{
        font-size: 17px !important;
        color: var(--navy) !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em !important;
        margin-top: 4px !important;
        margin-bottom: 6px !important;
      }}

      .stMarkdown p {{
        color: #334155 !important;
        font-size: 15px !important;
        line-height: 1.6 !important;
      }}

      /* Primary Button Styling — Bright white text, rich navy gradient */
      .stButton > button[kind="primary"],
      button[kind="primary"],
      div[data-testid="stButton"] > button[kind="primary"] {{
        background: linear-gradient(135deg, #0f2d4a 0%, #1e4265 100%) !important;
        border: 1px solid #0f2d4a !important;
        color: #ffffff !important;
        border-radius: 10px !important;
        padding: 11px 22px !important;
        font-weight: 700 !important;
        font-size: 14.5px !important;
        letter-spacing: 0.01em !important;
        box-shadow: 0 4px 12px rgba(15, 45, 74, 0.16) !important;
        transition: all 0.2s ease !important;
      }}

      .stButton > button[kind="primary"] *,
      button[kind="primary"] *,
      div[data-testid="stButton"] > button[kind="primary"] * {{
        color: #ffffff !important;
        font-weight: 700 !important;
        fill: #ffffff !important;
      }}

      .stButton > button[kind="primary"]:hover,
      button[kind="primary"]:hover,
      div[data-testid="stButton"] > button[kind="primary"]:hover {{
        background: linear-gradient(135deg, #091c2f 0%, #16324d 100%) !important;
        border-color: #091c2f !important;
        box-shadow: 0 6px 16px rgba(15, 45, 74, 0.24) !important;
        transform: translateY(-1px) !important;
      }}

      /* Secondary Button Styling */
      .stButton > button[kind="secondary"],
      button[kind="secondary"],
      div[data-testid="stButton"] > button[kind="secondary"],
      .stButton > button:not([kind="primary"]) {{
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        color: var(--navy) !important;
        border-radius: 10px !important;
        padding: 11px 20px !important;
        font-weight: 650 !important;
        font-size: 14.5px !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03) !important;
        transition: all 0.2s ease !important;
      }}

      .stButton > button[kind="secondary"] *,
      button[kind="secondary"] *,
      div[data-testid="stButton"] > button[kind="secondary"] *,
      .stButton > button:not([kind="primary"]) * {{
        color: var(--navy) !important;
        font-weight: 650 !important;
      }}

      .stButton > button[kind="secondary"]:hover,
      button[kind="secondary"]:hover,
      div[data-testid="stButton"] > button[kind="secondary"]:hover,
      .stButton > button:not([kind="primary"]):hover {{
        background: #f8fafc !important;
        border-color: var(--navy) !important;
        transform: translateY(-1px) !important;
      }}

      /* Download Buttons */
      .stDownloadButton > button {{
        background: #ffffff !important;
        border: 1.5px solid var(--teal) !important;
        color: var(--teal-dark) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 10px 18px !important;
        transition: all 0.2s ease !important;
      }}
      .stDownloadButton > button * {{
        color: var(--teal-dark) !important;
        font-weight: 700 !important;
      }}
      .stDownloadButton > button:hover {{
        background: var(--teal2) !important;
        border-color: var(--teal-dark) !important;
      }}

      /* Eyebrow badge */
      .stitch-eyebrow {{
        color: var(--red);
        font-size: 11.5px;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 6px;
      }}

      /* Notice boxes from Stitch */
      .stitch-notice {{
        border: 1px solid var(--amber-border);
        background: var(--amberbg);
        color: var(--amber);
        padding: 13px 18px;
        border-radius: 11px;
        font-size: 13.5px;
        margin: 14px 0;
        line-height: 1.55;
        box-shadow: 0 1px 4px rgba(146, 64, 14, 0.04);
      }}
      .stitch-notice strong {{
        color: #78350f;
        font-weight: 750;
      }}
      .stitch-notice.good {{
        border-color: #99f6e4;
        background: #f0fdfa;
        color: #0f766e;
      }}
      .stitch-notice.bad {{
        border-color: #fecaca;
        background: #fef2f2;
        color: #991b1b;
      }}

      /* Stitch Hero Container */
      .stitch-hero {{
        background: linear-gradient(120deg, #ffffff 0%, #ffffff 60%, #f0fdfa 100%);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 34px;
        box-shadow: var(--shadow);
        margin-bottom: 24px;
      }}

      /* Elegant Anatomical Colon Illustration Container */
      .hero-art-container {{
        background: linear-gradient(135deg, #f0fdfa 0%, #e6f7f5 100%);
        border: 1px solid #ccfbf1;
        border-radius: 16px;
        min-height: 220px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 22px 18px;
        box-shadow: inset 0 2px 6px rgba(13, 148, 136, 0.05);
      }}

      /* Stitch Card Component */
      .stitch-card {{
        background: var(--white);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 24px;
        box-shadow: var(--shadow);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
      }}
      .stitch-card:hover {{
        transform: translateY(-2px);
        box-shadow: var(--shadow-hover);
        border-color: #cbd5e1;
      }}
      .stitch-card .icon {{
        width: 42px;
        height: 42px;
        border-radius: 12px;
        background: var(--teal2);
        color: var(--teal);
        border: 1px solid #ccfbf1;
        display: grid;
        place-items: center;
        font-size: 19px;
        margin-bottom: 14px;
        font-weight: 700;
      }}

      /* Stitch Panels */
      .stitch-panel {{
        background: var(--white);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 26px;
        margin-top: 16px;
        box-shadow: var(--shadow);
      }}

      /* Stitch Stats Grid */
      .stitch-stat {{
        padding: 16px;
        background: #f8fafc;
        border-radius: 12px;
        border: 1px solid var(--line);
        text-align: center;
      }}
      .stitch-stat b {{
        display: block;
        font-size: 26px;
        color: var(--navy);
        font-weight: 800;
        letter-spacing: -0.02em;
      }}
      .stitch-stat span {{
        font-size: 12.5px;
        color: var(--muted);
        font-weight: 550;
      }}

      /* Stitch Steps */
      .stitch-steps {{
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin: 15px 0;
      }}
      .stitch-step {{
        font-size: 12.5px;
        padding: 6px 14px;
        border-radius: 20px;
        background: #edf1f4;
        color: #475569;
        font-weight: 500;
      }}
      .stitch-step.current {{
        background: var(--teal2);
        color: var(--teal-dark);
        border: 1px solid #99f6e4;
        font-weight: 800;
      }}
      .stitch-step.done {{
        background: #ecfdf5;
        color: #065f46;
        border: 1px solid #a7f3d0;
        font-weight: 600;
      }}

      /* Pills */
      .stitch-pill {{
        display: inline-block;
        border-radius: 30px;
        padding: 5px 12px;
        background: #f1f5f9;
        color: #334155;
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.02em;
      }}
      .stitch-pill.warn {{
        background: var(--amberbg);
        color: var(--amber);
        border: 1px solid var(--amber-border);
      }}
      .stitch-pill.good {{
        background: var(--teal2);
        color: var(--teal-dark);
        border: 1px solid #99f6e4;
      }}
      .stitch-pill.bad {{
        background: var(--rose);
        color: var(--red);
        border: 1px solid #fecaca;
      }}

      /* Inputs and Form Controls */
      .stTextInput input, .stSelectbox select, .stNumberInput input {{
        background-color: var(--white) !important;
        color: var(--ink) !important;
        border-color: #cbd5e1 !important;
        border-radius: 9px !important;
      }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_disclaimer_banner() -> None:
    """Render Stitch design notice banner with high contrast."""
    st.markdown(
        f'<div class="stitch-notice"><strong>⚠️ Research use only:</strong> {RESEARCH_DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )


def render_colon_illustration() -> str:
    """Return polished anatomical SVG illustration of the colorectal tract."""
    return """
    <div class="hero-art-container">
      <svg width="220" height="175" viewBox="0 0 240 190" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- Shadow backdrop -->
        <path d="M 50 145 C 40 145 35 130 35 110 L 35 60 C 35 38 52 28 80 28 L 160 28 C 188 28 205 38 205 60 L 205 130 C 205 150 185 160 165 160 L 140 160 C 130 160 125 168 125 180" 
              stroke="#ccfbf1" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" />
        
        <!-- Main Colorectal Tract Path with clinical teal gradient -->
        <defs>
          <linearGradient id="colonGradient" x1="30" y1="30" x2="210" y2="180" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stop-color="#0d9488" />
            <stop offset="50%" stop-color="#14b8a6" />
            <stop offset="100%" stop-color="#0f766e" />
          </linearGradient>
        </defs>
        
        <path d="M 50 145 C 40 145 35 130 35 110 L 35 60 C 35 38 52 28 80 28 L 160 28 C 188 28 205 38 205 60 L 205 130 C 205 150 185 160 165 160 L 140 160 C 130 160 125 168 125 180" 
              stroke="url(#colonGradient)" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" />
        
        <!-- Cecum Accent -->
        <circle cx="50" cy="145" r="7" fill="#0d9488" stroke="#ffffff" stroke-width="2.5" />
        
        <!-- Hepatic Flexure Accent -->
        <circle cx="48" cy="38" r="5" fill="#14b8a6" stroke="#ffffff" stroke-width="2" />
        
        <!-- Splenic Flexure Accent -->
        <circle cx="192" cy="38" r="5" fill="#14b8a6" stroke="#ffffff" stroke-width="2" />
        
        <!-- Sigmoid & Rectum Terminal Accent -->
        <circle cx="125" cy="180" r="7" fill="#0f766e" stroke="#ffffff" stroke-width="2.5" />
      </svg>
      <div style="display:flex; justify-content:space-between; width:100%; max-width:200px; margin-top:8px; font-size:11px; font-weight:700; color:#0f766e;">
        <span>Cecum</span>
        <span>Transverse</span>
        <span>Rectum</span>
      </div>
      <div style="font-size:10.5px; color:#64748b; margin-top:2px;">Anatomical Colorectal Mapping</div>
    </div>
    """
