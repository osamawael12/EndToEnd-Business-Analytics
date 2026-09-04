"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
===============================================================================
"""

from __future__ import annotations

import sys
from pathlib import Path


# =============================================================================
# PROJECT PATH
# =============================================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[2]


if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


# =============================================================================
# Imports
# =============================================================================

import streamlit as st

from python.database.connection import (
    test_database_connection,
)

from apps.sql_dashboard.components.theme import (
    apply_erg_theme,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG SQL Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# Theme
# =============================================================================

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

st.title(
    "Emirates Retail Group"
)

st.subheader(
    "SQL Analytics Dashboard"
)

st.caption(
    "Interactive business analytics powered directly "
    "by the validated SQL Server analytical layer."
)

st.divider()


# =============================================================================
# Database Connection
# =============================================================================

try:

    connection_status = (
        test_database_connection()
    )

    st.success(
        "Connected to the ERG analytical database."
    )


    column1, column2, column3 = (
        st.columns(3)
    )


    column1.metric(
        "Database",
        connection_status["database"],
    )


    column2.metric(
        "Data Source",
        "SQL Server",
    )


    column3.metric(
        "Status",
        "Online",
    )


except Exception as error:

    st.error(
        "Unable to connect to SQL Server. "
        "Check SQL Server and the .env configuration."
    )


    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )


    st.stop()


# =============================================================================
# Application Introduction
# =============================================================================

st.divider()


st.markdown(
    """
    ### Analytics Areas

    Use the page navigation to explore:

    - Executive Overview
    - Sales Explorer
    - Customer Explorer
    - Product Explorer
    - Store Explorer
    - Marketing
    - Returns
    - Inventory
    - Suppliers
    - Fulfillment
    - Data Explorer
    """
)


st.info(
    "ERG is a synthetic portfolio project. "
    "All customer and commercial records are simulated."
)


st.markdown(
    """
    ### Application Architecture

    User Filters → Parameterized SQL → Trusted SQL Views →
    pandas → Streamlit / Plotly

    Core KPIs are calculated in SQL rather than being
    unnecessarily recreated in Python.
    """
)