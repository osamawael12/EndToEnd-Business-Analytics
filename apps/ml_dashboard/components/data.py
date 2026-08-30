"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
File        : components/data.py
Purpose     : Shared ML artifact loading
===============================================================================
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parents[3]
)


ARTIFACT_DIR = (
    PROJECT_ROOT
    / "models"
    / "artifacts"
)


DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
)


# =============================================================================
# Paths
# =============================================================================

METADATA_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_metadata.json"
)

METRICS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_test_metrics.json"
)

SCORED_CUSTOMERS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_scored_customers.csv"
)

TEST_PREDICTIONS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_test_predictions.csv"
)

RISK_BAND_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_risk_band_summary.csv"
)

FEATURE_IMPORTANCE_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_feature_importance.csv"
)

MODEL_COMPARISON_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_model_comparison.csv"
)

THRESHOLD_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_threshold_analysis.csv"
)

CALIBRATION_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_calibration.csv"
)

TEST_DATA_PATH = (
    DATA_DIR
    / "customer_inactivity_test.csv"
)


# =============================================================================
# JSON
# =============================================================================

@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_metadata() -> dict:

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_test_metrics() -> dict:

    with open(
        METRICS_PATH,
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# =============================================================================
# CSV Artifacts
# =============================================================================

@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_scored_customers() -> pd.DataFrame:

    return pd.read_csv(
        SCORED_CUSTOMERS_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_test_predictions() -> pd.DataFrame:

    return pd.read_csv(
        TEST_PREDICTIONS_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_risk_band_summary() -> pd.DataFrame:

    return pd.read_csv(
        RISK_BAND_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_feature_importance() -> pd.DataFrame:

    return pd.read_csv(
        FEATURE_IMPORTANCE_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_model_comparison() -> pd.DataFrame:

    return pd.read_csv(
        MODEL_COMPARISON_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_threshold_analysis() -> pd.DataFrame:

    return pd.read_csv(
        THRESHOLD_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_calibration() -> pd.DataFrame:

    return pd.read_csv(
        CALIBRATION_PATH
    )


@st.cache_data(
    ttl=300,
    show_spinner=False,
)
def load_test_data() -> pd.DataFrame:

    return pd.read_csv(
        TEST_DATA_PATH
    )