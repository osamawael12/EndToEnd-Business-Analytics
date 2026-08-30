"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
File        : app.py
Purpose     : Main entry point for the ERG ML Analytics application
===============================================================================
"""

from __future__ import annotations

import sys
from pathlib import Path


# =============================================================================
# Project Root
# =============================================================================
#
# File location:
#   project_root/apps/ml_dashboard/app.py
#
# parents[2]:
#   project_root
#
# Add the project root to sys.path so imports such as:
#   from apps.sql_dashboard...
#   from apps.ml_dashboard...
#   from python.ml...
# work consistently when Streamlit runs this file directly.
# =============================================================================

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parents[2]
)


if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


# =============================================================================
# Imports
# =============================================================================

import streamlit as st

from apps.sql_dashboard.components.theme import (
    apply_erg_theme,
    render_footer,
    render_page_header,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | ML Analytics",
    page_icon="🤖",
    layout="wide",
)


# =============================================================================
# Theme
# =============================================================================

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="ML Analytics",
    subtitle=(
        "Customer inactivity risk intelligence, individual scoring, "
        "scenario analysis and model performance monitoring."
    ),
    section="EMIRATES RETAIL GROUP • MACHINE LEARNING",
)


# =============================================================================
# Introduction
# =============================================================================

st.subheader(
    "Customer Inactivity Risk Model"
)


st.write(
    "The ML application estimates the probability that an eligible "
    "customer will make no completed purchase during the future "
    "180-day outcome window."
)


# =============================================================================
# Application Sections
# =============================================================================

column1, column2 = st.columns(2)


with column1:

    st.markdown(
        """
        ### 🎯 Risk Dashboard

        Portfolio-level customer inactivity risk, risk bands,
        CRM priority and customer-value exposure.
        """
    )


    st.markdown(
        """
        ### 👤 Customer Scoring

        Inspect an individual customer's model inputs,
        predicted inactivity probability and CRM priority.
        """
    )


with column2:

    st.markdown(
        """
        ### 🧪 What-If Analysis

        Explore how changes in model inputs are associated
        with changes in predicted inactivity risk.
        """
    )


    st.markdown(
        """
        ### 📊 Model Performance

        Review test performance, threshold selection,
        calibration, model comparison and feature coefficients.
        """
    )


# =============================================================================
# Model Scope
# =============================================================================

st.divider()


st.info(
    "Prediction target: no completed purchase during the future "
    "180-day outcome window. Model outputs are predictive estimates "
    "and should not be interpreted as guaranteed customer behavior "
    "or causal effects."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Emirates Retail Group • ML Analytics • "
    "Customer Inactivity Risk Model"
)