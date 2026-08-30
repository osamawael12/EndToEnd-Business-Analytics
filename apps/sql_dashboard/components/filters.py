"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : components/filters.py
Purpose     : Reusable global dashboard filters
===============================================================================
"""

from __future__ import annotations

import streamlit as st

from apps.sql_dashboard.queries.common import (
    get_brands,
    get_categories,
    get_channels,
    get_departments,
    get_emirates,
    get_sales_date_range,
    get_stores,
)


# =============================================================================
# Reference Data
# =============================================================================

@st.cache_data(
    ttl=600,
    show_spinner=False,
)
def load_reference_data() -> dict:
    """
    Load relatively static dimension values used by dashboard filters.

    Cache:
        10 minutes.
    """

    minimum_date, maximum_date = (
        get_sales_date_range()
    )

    return {
        "minimum_date": minimum_date,
        "maximum_date": maximum_date,
        "emirates": get_emirates(),
        "channels": get_channels(),
        "stores": get_stores(),
        "departments": get_departments(),
        "brands": get_brands(),
    }


# =============================================================================
# Selection Helper
# =============================================================================

def get_selected_id(
    dataframe,
    label_column: str,
    id_column: str,
    selected_label: str,
):
    """
    Convert a user-friendly selected label into its database ID.

    'All' returns None so parameterized SQL can ignore the filter.
    """

    if selected_label == "All":
        return None

    selected_row = dataframe[
        dataframe[label_column]
        == selected_label
    ]

    if selected_row.empty:
        return None

    return int(
        selected_row.iloc[0][id_column]
    )


# =============================================================================
# Global Filters
# =============================================================================

def render_global_filters() -> dict:
    """
    Render common commercial filters in the Streamlit sidebar.

    Returns:
        Dictionary that can be passed directly into analytical query functions.
    """

    reference = load_reference_data()


    st.sidebar.header(
        "Global Filters"
    )


    # =========================================================================
    # Date Range
    # =========================================================================

    st.sidebar.subheader(
        "Period"
    )


    start_date = st.sidebar.date_input(
        "Start Date",
        value=reference["minimum_date"],
        min_value=reference["minimum_date"],
        max_value=reference["maximum_date"],
        key="global_start_date",
    )


    end_date = st.sidebar.date_input(
        "End Date",
        value=reference["maximum_date"],
        min_value=reference["minimum_date"],
        max_value=reference["maximum_date"],
        key="global_end_date",
    )


    if start_date > end_date:

        st.sidebar.error(
            "Start Date cannot be after End Date."
        )

        st.stop()


    st.sidebar.divider()


    # =========================================================================
    # Geography
    # =========================================================================

    st.sidebar.subheader(
        "Geography"
    )


    emirates = (
        reference["emirates"]
        .copy()
    )


    selected_emirate = (
        st.sidebar.selectbox(
            "Billing Emirate",
            options=[
                "All",
                *emirates[
                    "EmirateName"
                ].tolist(),
            ],
            key="global_emirate",
        )
    )


    emirate_id = get_selected_id(
        dataframe=emirates,
        label_column="EmirateName",
        id_column="EmirateID",
        selected_label=selected_emirate,
    )


    # =========================================================================
    # Store
    # =========================================================================

    stores = (
        reference["stores"]
        .copy()
    )


    # Store options react to Emirate selection.
    if emirate_id is not None:

        stores = stores[
            stores["EmirateID"]
            == emirate_id
        ].copy()


    selected_store = (
        st.sidebar.selectbox(
            "Store",
            options=[
                "All",
                *stores[
                    "StoreName"
                ].tolist(),
            ],
            key="global_store",
        )
    )


    store_id = get_selected_id(
        dataframe=stores,
        label_column="StoreName",
        id_column="StoreID",
        selected_label=selected_store,
    )


    st.sidebar.divider()


    # =========================================================================
    # Sales Channel
    # =========================================================================

    st.sidebar.subheader(
        "Commercial"
    )


    channels = (
        reference["channels"]
        .copy()
    )


    selected_channel = (
        st.sidebar.selectbox(
            "Sales Channel",
            options=[
                "All",
                *channels[
                    "ChannelName"
                ].tolist(),
            ],
            key="global_channel",
        )
    )


    channel_id = get_selected_id(
        dataframe=channels,
        label_column="ChannelName",
        id_column="ChannelID",
        selected_label=selected_channel,
    )


    # =========================================================================
    # Department
    # =========================================================================

    departments = (
        reference["departments"]
        .copy()
    )


    selected_department = (
        st.sidebar.selectbox(
            "Department",
            options=[
                "All",
                *departments[
                    "DepartmentName"
                ].tolist(),
            ],
            key="global_department",
        )
    )


    department_id = get_selected_id(
        dataframe=departments,
        label_column="DepartmentName",
        id_column="DepartmentID",
        selected_label=selected_department,
    )


    # =========================================================================
    # Category
    # =========================================================================

    # Category options react to Department.
    categories = get_categories(
        department_id=department_id,
    )


    selected_category = (
        st.sidebar.selectbox(
            "Category",
            options=[
                "All",
                *categories[
                    "CategoryName"
                ].tolist(),
            ],
            key="global_category",
        )
    )


    category_id = get_selected_id(
        dataframe=categories,
        label_column="CategoryName",
        id_column="CategoryID",
        selected_label=selected_category,
    )


    # =========================================================================
    # Brand
    # =========================================================================

    brands = (
        reference["brands"]
        .copy()
    )


    selected_brand = (
        st.sidebar.selectbox(
            "Brand",
            options=[
                "All",
                *brands[
                    "BrandName"
                ].tolist(),
            ],
            key="global_brand",
        )
    )


    brand_id = get_selected_id(
        dataframe=brands,
        label_column="BrandName",
        id_column="BrandID",
        selected_label=selected_brand,
    )


    st.sidebar.divider()


    # =========================================================================
    # Filter Context
    # =========================================================================

    with st.sidebar.expander(
        "Current Filter Context"
    ):

        st.write(
            f"Period: {start_date} → {end_date}"
        )

        st.write(
            f"Emirate: {selected_emirate}"
        )

        st.write(
            f"Store: {selected_store}"
        )

        st.write(
            f"Channel: {selected_channel}"
        )

        st.write(
            f"Department: {selected_department}"
        )

        st.write(
            f"Category: {selected_category}"
        )

        st.write(
            f"Brand: {selected_brand}"
        )


    # =========================================================================
    # SQL Parameters
    # =========================================================================

    return {
        "start_date": start_date,
        "end_date": end_date,
        "emirate_id": emirate_id,
        "store_id": store_id,
        "channel_id": channel_id,
        "department_id": department_id,
        "category_id": category_id,
        "brand_id": brand_id,
    }