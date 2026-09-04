"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Component   : Dashboard Theme
Purpose     : UAE-inspired corporate visual identity
===============================================================================
"""

from __future__ import annotations

from html import escape
from textwrap import dedent

import streamlit as st


# =============================================================================
# ERG Brand Colors
# =============================================================================

ERG_RED = "#C8102E"
ERG_GREEN = "#006C35"
ERG_DARK = "#17202A"
ERG_GOLD = "#C9A227"
ERG_BACKGROUND = "#EEF2F1"
ERG_CARD = "#FFFFFF"
ERG_MUTED = "#475467"
ERG_TEXT = "#1D2939"


# =============================================================================
# Global Theme
# =============================================================================

def apply_erg_theme() -> None:
    """Apply the ERG corporate dashboard theme."""

    st.markdown(
        dedent(
            f"""
            <style>

            /* ============================================================
               APP
            ============================================================ */

            .stApp {{
                background:
                    linear-gradient(
                        180deg,
                        #F8FAF9 0px,
                        {ERG_BACKGROUND} 520px
                    );
                color: {ERG_TEXT};
            }}

            .stApp p,
            .stApp label,
            .stApp [data-testid="stMarkdownContainer"],
            .stApp [data-testid="stCaptionContainer"] {{
                color: {ERG_TEXT};
            }}

            .stApp input,
            .stApp textarea,
            .stApp [data-baseweb="select"] > div,
            .stApp [data-baseweb="input"] > div {{
                color: {ERG_TEXT};
                background-color: #FFFFFF;
            }}

            .stApp input::placeholder,
            .stApp textarea::placeholder {{
                color: {ERG_MUTED};
            }}


            /* ============================================================
               MAIN CONTAINER
            ============================================================ */

            .block-container {{
                max-width: 1450px;
                padding-top: 1.5rem;
                padding-bottom: 3rem;
            }}


            /* ============================================================
               UAE TOP STRIPE
            ============================================================ */

            .erg-uae-stripe {{
                display: grid;
                grid-template-columns: 10% 30% 30% 30%;
                height: 7px;
                border-radius: 6px;
                overflow: hidden;
                margin-bottom: 22px;

                box-shadow:
                    0 2px 8px
                    rgba(16, 24, 40, 0.08);
            }}

            .erg-stripe-red {{
                background: {ERG_RED};
            }}

            .erg-stripe-green {{
                background: {ERG_GREEN};
            }}

            .erg-stripe-white {{
                background: #FFFFFF;
                border-top: 1px solid #EAECF0;
                border-bottom: 1px solid #EAECF0;
            }}

            .erg-stripe-black {{
                background: #111111;
            }}


            /* ============================================================
               HEADER
            ============================================================ */

            .erg-header {{
                background:
                    linear-gradient(
                        135deg,
                        {ERG_DARK} 0%,
                        #243746 68%,
                        {ERG_GREEN} 145%
                    );

                border-radius: 18px;
                padding: 30px 34px;
                margin-bottom: 24px;
                color: white;

                position: relative;
                overflow: hidden;

                box-shadow:
                    0 14px 34px
                    rgba(16, 24, 40, 0.13);
            }}

            .erg-header::after {{
                content: "";
                position: absolute;
                width: 260px;
                height: 260px;
                border-radius: 50%;
                right: -100px;
                top: -130px;

                background:
                    rgba(255, 255, 255, 0.055);
            }}

            .stApp .erg-eyebrow {{
                color: #D0D5DD;
                font-size: 0.78rem;
                font-weight: 700;
                letter-spacing: 0.16em;
                text-transform: uppercase;
                margin-bottom: 8px;

                position: relative;
                z-index: 1;
            }}

            .stApp .erg-header h1 {{
                color: #FFFFFF !important;
                margin: 0 !important;
                padding: 0 !important;

                font-size: 2.15rem;
                font-weight: 750;
                letter-spacing: -0.02em;

                position: relative;
                z-index: 1;
            }}

            .stApp .erg-header p {{
                margin: 8px 0 0 0 !important;
                padding: 0 !important;

                color: #EAECF0 !important;
                font-size: 1rem;
                max-width: 850px;

                position: relative;
                z-index: 1;
            }}

            .erg-header-accent {{
                width: 72px;
                height: 4px;
                border-radius: 4px;
                background: {ERG_GOLD};
                margin-top: 17px;

                position: relative;
                z-index: 1;
            }}


            /* ============================================================
               HEADINGS
            ============================================================ */

            h1,
            h2,
            h3 {{
                color: {ERG_DARK};
                letter-spacing: -0.015em;
            }}

            h2 {{
                font-weight: 700 !important;
            }}

            h3 {{
                font-weight: 650 !important;
            }}


            /* ============================================================
               METRIC CARDS
            ============================================================ */

            [data-testid="stMetric"] {{
                background: {ERG_CARD};
                border: 1px solid #E4E7EC;
                border-top: 3px solid {ERG_GREEN};
                border-radius: 14px;

                padding: 18px 20px;
                min-height: 128px;

                box-shadow:
                    0 5px 18px
                    rgba(16, 24, 40, 0.055);

                transition:
                    transform 0.15s ease,
                    box-shadow 0.15s ease;
            }}

            [data-testid="stMetric"]:hover {{
                transform: translateY(-2px);

                box-shadow:
                    0 10px 25px
                    rgba(16, 24, 40, 0.09);
            }}

            [data-testid="stMetricLabel"] {{
                color: {ERG_MUTED};
                font-weight: 600;
            }}

            [data-testid="stMetricValue"] {{
                color: {ERG_DARK};
                font-weight: 750;
                letter-spacing: -0.025em;
            }}


            /* ============================================================
               SIDEBAR
            ============================================================ */

            [data-testid="stSidebar"] {{
                background: #F8FAF9;
                border-right: 1px solid #EAECF0;
            }}

            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3 {{
                color: {ERG_DARK};
            }}

            [data-testid="stSidebar"] hr {{
                border-color: #EAECF0;
            }}


            /* ============================================================
               BUTTONS
            ============================================================ */

            .stButton > button,
            .stDownloadButton > button {{
                border: none;
                border-radius: 9px;

                background: {ERG_GREEN};
                color: white;

                font-weight: 650;
                padding: 0.55rem 1rem;

                transition: all 0.15s ease;
            }}

            .stButton > button:hover,
            .stDownloadButton > button:hover {{
                background: #00572B;
                color: white;
                border: none;

                box-shadow:
                    0 5px 12px
                    rgba(0, 108, 53, 0.2);
            }}


            /* ============================================================
               DATAFRAMES
            ============================================================ */

            [data-testid="stDataFrame"] {{
                border: 1px solid #E4E7EC;
                border-radius: 12px;
                overflow: hidden;

                box-shadow:
                    0 4px 12px
                    rgba(16, 24, 40, 0.04);
            }}


            /* ============================================================
               EXPANDERS
            ============================================================ */

            [data-testid="stExpander"] {{
                background: {ERG_CARD};
                border: 1px solid #E4E7EC;
                border-radius: 10px;
            }}


            /* ============================================================
               ALERTS
            ============================================================ */

            [data-testid="stAlert"] {{
                border-radius: 10px;
            }}


            /* ============================================================
               DIVIDERS
            ============================================================ */

            hr {{
                border: none;
                border-top: 1px solid #E4E7EC;
                margin: 1.6rem 0;
            }}


            /* ============================================================
               FOOTER
            ============================================================ */

            .erg-footer {{
                color: {ERG_MUTED};
                font-size: 0.82rem;
                margin-top: 28px;
                padding-top: 16px;

                border-top:
                    1px solid #E4E7EC;
            }}


            /* ============================================================
               SMALL BADGE
            ============================================================ */

            .erg-badge {{
                display: inline-block;

                background:
                    rgba(0, 108, 53, 0.09);

                color: {ERG_GREEN};

                border:
                    1px solid
                    rgba(0, 108, 53, 0.15);

                border-radius: 999px;

                padding: 5px 10px;

                font-size: 0.78rem;
                font-weight: 700;

                margin-bottom: 12px;
            }}

            </style>
            """
        ).strip(),
        unsafe_allow_html=True,
    )


# =============================================================================
# UAE Stripe
# =============================================================================

def render_uae_stripe() -> None:
    """Render the UAE-inspired brand stripe."""

    html = dedent(
        """
        <div class="erg-uae-stripe"><div class="erg-stripe-red"></div><div class="erg-stripe-green"></div><div class="erg-stripe-white"></div><div class="erg-stripe-black"></div></div>
        """
    ).strip()

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


# =============================================================================
# Page Header
# =============================================================================

def render_page_header(
    title: str,
    subtitle: str,
    section: str = "ERG ANALYTICS",
) -> None:
    """Render the standard ERG dashboard page header."""

    render_uae_stripe()

    # Escape dynamic text so it cannot accidentally break the HTML.
    safe_title = escape(str(title))
    safe_subtitle = escape(str(subtitle))
    safe_section = escape(str(section))

    # Keep the HTML flush-left after dedent so Streamlit does not
    # interpret indented HTML as a Markdown code block.
    html = dedent(
        f"""
        <div class="erg-header">
        <div class="erg-eyebrow">{safe_section}</div>
        <h1>{safe_title}</h1>
        <p>{safe_subtitle}</p>
        <div class="erg-header-accent"></div>
        </div>
        """
    ).strip()

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


# =============================================================================
# Footer
# =============================================================================

def render_footer(
    text: str = "Emirates Retail Group | Analytics Dashboard",
) -> None:
    """Render the standard ERG dashboard footer."""

    safe_text = escape(str(text))

    html = (
        f'<div class="erg-footer">{safe_text}</div>'
    )

    st.markdown(
        html,
        unsafe_allow_html=True,
    )