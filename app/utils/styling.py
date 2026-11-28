"""Design system styles, tokens, and WCAG AA CSS injection from Stitch design (Prompt 13)."""

import streamlit as st

# High-contrast design tokens based on Stitch clinical design system
NAVY = "#0f1e36"    # Deep rich navy for headings and primary accents
INK = "#0f172a"     # Slate-900 crisp dark body text (17:1 contrast on white)
MUTED = "#334155"   # Slate-700 high-contrast secondary text (9.5:1 contrast)
TEAL = "#0d9488"    # Vibrant clinical teal
TEAL2 = "#ccfbf1"   # Crisp teal background tint
RED = "#991b1b"     # Deep crimson alert
ROSE = "#fee2e2"    # Soft rose warning background
BG = "#f8fafc"      # Clean clinical slate background
LINE = "#cbd5e1"    # Slate-300 clear structural border
WHITE = "#ffffff"   # Pure white
AMBER = "#92400e"   # Deep amber-800
AMBERBG = "#fef3c7" # Warm amber warning background

RESEARCH_DISCLAIMER_TEXT = (
    "Research use only. This prototype is not a diagnostic, screening, or treatment tool. "
    "It cannot determine whether a person has cancer or will develop cancer. A healthy-like result never rules out colorectal cancer."
)


def apply_custom_styling() -> None:
    """Inject high-contrast, large-font Stitch design CSS into Streamlit page."""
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
        --shadow: 0 4px 20px rgba(15, 30, 54, 0.08);
      }}

      /* Base app font & background */
      .stApp {{
        background: var(--bg);
        color: var(--ink);
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
        font-size: 16px;
      }}

      /* Headings with clear hierarchy and deep contrast */
      h1 {{
        font-size: clamp(34px, 4vw, 48px) !important;
        line-height: 1.15 !important;
        letter-spacing: -0.035em !important;
        color: var(--navy) !important;
        font-weight: 850 !important;
        margin-bottom: 12px !important;
      }}

      h2 {{
        font-size: 26px !important;
        line-height: 1.25 !important;
        color: var(--navy) !important;
        letter-spacing: -0.02em !important;
        font-weight: 800 !important;
        margin-top: 16px !important;
        margin-bottom: 12px !important;
      }}

      h3 {{
        font-size: 20px !important;
        line-height: 1.3 !important;
        color: var(--navy) !important;
        font-weight: 750 !important;
        margin-bottom: 8px !important;
      }}

      /* Body paragraph & general text: crisp, larger font */
      [data-testid="stMain"] p,
      .stMain p,
      p {{
        font-size: 17px !important;
        line-height: 1.65 !important;
        color: var(--ink) !important;
      }}

      [data-testid="stMain"] label,
      .stMain label {{
        font-size: 16px !important;
        font-weight: 600 !important;
        color: var(--ink) !important;
      }}

      /* Eyebrow badge */
      .stitch-eyebrow {{
        color: var(--red) !important;
        font-size: 13px !important;
        font-weight: 800 !important;
        letter-spacing: 0.12em !important;
        text-transform: uppercase !important;
        margin-bottom: 8px !important;
      }}

      /* ========================================================= */
      /* SIDEBAR STYLING — High Contrast Pure White & Teal Accents  */
      /* ========================================================= */
      [data-testid="stSidebar"],
      [data-testid="stSidebar"] > div,
      section[data-testid="stSidebar"],
      section[data-testid="stSidebar"] > div {{
        background-color: #0f1e36 !important;
      }}

      /* All sidebar text forced to bright white */
      [data-testid="stSidebar"] *,
      [data-testid="stSidebar"] p,
      [data-testid="stSidebar"] span,
      [data-testid="stSidebar"] div,
      [data-testid="stSidebar"] label,
      [data-testid="stSidebar"] a,
      [data-testid="stSidebarNav"] *,
      [data-testid="stSidebarNavItems"] *,
      [data-testid="stSidebarNavLink"],
      [data-testid="stSidebarNavLink"] *,
      [data-testid="stSidebarNavLink"] span,
      [data-testid="stSidebarNavLink"] p {{
        color: #ffffff !important;
        font-size: 16px !important;
        font-weight: 600 !important;
      }}

      /* Navigation links container */
      [data-testid="stSidebarNavLink"],
      [data-testid="stSidebarNav"] a {{
        border-radius: 9px !important;
        margin-bottom: 4px !important;
        padding: 8px 14px !important;
        transition: all 0.15s ease-in-out !important;
        background-color: transparent !important;
      }}

      /* Active page in navigation */
      [data-testid="stSidebarNavLink"][aria-current="page"],
      [data-testid="stSidebarNav"] a[aria-current="page"],
      [data-testid="stSidebarNavItems"] a[aria-current="page"],
      [data-testid="stSidebarNav"] li[aria-current="page"] a {{
        background-color: #168c88 !important;
        border-left: 4px solid #38bdf8 !important;
      }}

      [data-testid="stSidebarNavLink"][aria-current="page"] *,
      [data-testid="stSidebarNav"] a[aria-current="page"] * {{
        color: #ffffff !important;
        font-weight: 750 !important;
      }}

      /* Hover state on inactive pages */
      [data-testid="stSidebarNavLink"]:hover,
      [data-testid="stSidebarNav"] a:hover {{
        background-color: rgba(255, 255, 255, 0.16) !important;
      }}

      [data-testid="stSidebarNavLink"]:hover * {{
        color: #ffffff !important;
      }}

      /* ========================================================= */
      /* BUTTONS — High Contrast & High Visibility Text            */
      /* ========================================================= */
      /* Primary Button */
      button[data-testid="stBaseButton-primary"],
      button[kind="primary"],
      div.stButton > button[kind="primary"],
      div.stButton > button[data-testid="stBaseButton-primary"] {{
        background-color: #0f1e36 !important;
        border: 2px solid #0f1e36 !important;
        border-radius: 10px !important;
        padding: 10px 22px !important;
        box-shadow: 0 4px 14px rgba(15, 30, 54, 0.2) !important;
        transition: all 0.15s ease-in-out !important;
      }}

      button[data-testid="stBaseButton-primary"] *,
      button[data-testid="stBaseButton-primary"] p,
      button[data-testid="stBaseButton-primary"] div,
      button[data-testid="stBaseButton-primary"] span,
      button[kind="primary"] *,
      button[kind="primary"] p,
      button[kind="primary"] div,
      button[kind="primary"] span {{
        color: #ffffff !important;
        font-size: 16px !important;
        font-weight: 700 !important;
      }}

      button[data-testid="stBaseButton-primary"]:hover,
      button[kind="primary"]:hover {{
        background-color: #1a365d !important;
        border-color: #1a365d !important;
      }}

      /* Secondary Button */
      button[data-testid="stBaseButton-secondary"],
      button[kind="secondary"],
      div.stButton > button[kind="secondary"],
      div.stButton > button[data-testid="stBaseButton-secondary"] {{
        background-color: #ffffff !important;
        border: 2px solid #0f1e36 !important;
        border-radius: 10px !important;
        padding: 10px 22px !important;
        transition: all 0.15s ease-in-out !important;
      }}

      button[data-testid="stBaseButton-secondary"] *,
      button[data-testid="stBaseButton-secondary"] p,
      button[data-testid="stBaseButton-secondary"] div,
      button[data-testid="stBaseButton-secondary"] span,
      button[kind="secondary"] *,
      button[kind="secondary"] p,
      button[kind="secondary"] div,
      button[kind="secondary"] span {{
        color: #0f1e36 !important;
        font-size: 16px !important;
        font-weight: 700 !important;
      }}

      button[data-testid="stBaseButton-secondary"]:hover,
      button[kind="secondary"]:hover {{
        background-color: #f1f5f9 !important;
        border-color: #0f1e36 !important;
      }}

      /* ========================================================= */
      /* NOTICE & DISCLAIMER BOXES                                 */
      /* ========================================================= */
      .stitch-notice {{
        border: 2px solid #f59e0b !important;
        border-left: 6px solid #d97706 !important;
        background: #fffbeb !important;
        color: #78350f !important;
        padding: 14px 18px !important;
        border-radius: 12px !important;
        font-size: 15px !important;
        line-height: 1.6 !important;
        margin: 16px 0 !important;
        font-weight: 500 !important;
      }}
      .stitch-notice strong {{
        color: #451a03 !important;
        font-weight: 800 !important;
      }}
      .stitch-notice.good {{
        border-color: #10b981 !important;
        border-left-color: #059669 !important;
        background: #ecfdf5 !important;
        color: #064e3b !important;
      }}
      .stitch-notice.bad {{
        border-color: #f43f5e !important;
        border-left-color: #e11d48 !important;
        background: #fff1f2 !important;
        color: #881337 !important;
      }}

      /* ========================================================= */
      /* HERO CONTAINER & ART                                      */
      /* ========================================================= */
      .stitch-hero {{
        background: linear-gradient(115deg, #ffffff 0%, #ffffff 65%, #edf7f7 100%) !important;
        border: 1.5px solid var(--line) !important;
        border-radius: 20px !important;
        padding: 36px !important;
        box-shadow: var(--shadow) !important;
        margin-bottom: 24px !important;
      }}

      .hero-art-container {{
        background: #e6f4f4 !important;
        border-radius: 16px !important;
        min-height: 200px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 24px !important;
        border: 1px solid #cce8e6 !important;
      }}
      .colon {{
        width: 190px;
        height: 150px;
        position: relative;
        border: 14px solid #168c88;
        border-radius: 46px 46px 32px 32px;
        border-bottom-color: transparent;
        filter: drop-shadow(0 6px 0 #a7dcd9);
      }}
      .colon:before {{
        content: "";
        position: absolute;
        left: -14px;
        bottom: -9px;
        width: 14px;
        height: 48px;
        background: #168c88;
        border-radius: 10px;
      }}
      .colon:after {{
        content: "";
        position: absolute;
        right: 28px;
        bottom: -14px;
        width: 46px;
        height: 14px;
        background: #168c88;
        border-radius: 10px;
      }}
      .colon span {{
        position: absolute;
        right: 17px;
        bottom: -28px;
        width: 16px;
        height: 28px;
        background: #168c88;
        border-radius: 0 0 9px 9px;
      }}

      /* ========================================================= */
      /* CARDS & PANELS                                            */
      /* ========================================================= */
      .stitch-card {{
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 14px !important;
        padding: 24px !important;
        box-shadow: var(--shadow) !important;
        height: 100% !important;
      }}
      .stitch-card h3 {{
        font-size: 19px !important;
        color: var(--navy) !important;
        font-weight: 750 !important;
        margin-bottom: 8px !important;
      }}
      .stitch-card p {{
        font-size: 16px !important;
        color: var(--muted) !important;
        line-height: 1.6 !important;
        margin-bottom: 10px !important;
      }}
      .stitch-card small {{
        font-size: 14px !important;
        color: #475569 !important;
        font-weight: 550 !important;
      }}
      .stitch-card .icon {{
        width: 42px !important;
        height: 42px !important;
        border-radius: 12px !important;
        background: #ccfbf1 !important;
        color: #0f766e !important;
        display: grid !important;
        place-items: center !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        margin-bottom: 14px !important;
      }}

      .stitch-panel {{
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 14px !important;
        padding: 24px !important;
        margin-top: 16px !important;
        box-shadow: var(--shadow) !important;
      }}
      .stitch-panel p {{
        font-size: 16px !important;
        color: var(--muted) !important;
        line-height: 1.6 !important;
      }}

      /* Stats display */
      .stitch-stat {{
        padding: 16px !important;
        background: #f8fafc !important;
        border-radius: 12px !important;
        border: 1.5px solid var(--line) !important;
        text-align: center !important;
      }}
      .stitch-stat b {{
        display: block !important;
        font-size: 28px !important;
        color: var(--navy) !important;
        font-weight: 850 !important;
      }}
      .stitch-stat span {{
        font-size: 14px !important;
        color: var(--muted) !important;
        font-weight: 600 !important;
      }}

      /* Step badges */
      .stitch-steps {{
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        margin: 16px 0;
      }}
      .stitch-step {{
        font-size: 13px !important;
        padding: 6px 14px !important;
        border-radius: 20px !important;
        background: #e2e8f0 !important;
        color: #334155 !important;
        font-weight: 600 !important;
      }}
      .stitch-step.current {{
        background: #ccfbf1 !important;
        color: #0f766e !important;
        font-weight: 800 !important;
      }}
      .stitch-step.done {{
        background: #dcfce7 !important;
        color: #166534 !important;
        font-weight: 700 !important;
      }}

      /* Status Pills */
      .stitch-pill {{
        display: inline-block !important;
        border-radius: 30px !important;
        padding: 6px 14px !important;
        background: #e2e8f0 !important;
        color: #1e293b !important;
        font-size: 13px !important;
        font-weight: 700 !important;
      }}
      .stitch-pill.warn {{
        background: #fef3c7 !important;
        color: #92400e !important;
        border: 1px solid #fcd34d !important;
      }}
      .stitch-pill.good {{
        background: #dcfce7 !important;
        color: #166534 !important;
        border: 1px solid #86efac !important;
      }}
      .stitch-pill.bad {{
        background: #fee2e2 !important;
        color: #991b1b !important;
        border: 1px solid #fca5a5 !important;
      }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_disclaimer_banner() -> None:
    """Render Stitch design notice banner with high contrast."""
    st.markdown(
        f'<div class="stitch-notice"><strong>Research use only.</strong> {RESEARCH_DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )


def render_colon_illustration() -> str:
    """Return HTML for the Stitch abstract colon illustration."""
    return '<div class="hero-art-container"><div class="colon"><span></span></div></div>'
