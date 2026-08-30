"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 01 Executive Overview
===============================================================================
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from apps.sql_dashboard.components.filters import (
    render_global_filters,
)

from apps.sql_dashboard.components.formatting import (
    format_aed,
    format_count,
    format_pct,
)

from apps.sql_dashboard.components.theme import (
    ERG_GOLD,
    ERG_GREEN,
    ERG_RED,
    apply_erg_theme,
    render_footer,
    render_page_header,
)

from apps.sql_dashboard.queries.executive import (
    get_channel_performance,
    get_executive_kpis,
    get_monthly_trend,
    get_revenue_by_emirate,
    get_top_categories,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Executive Overview",
    page_icon="🇦🇪",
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
    title="Executive Overview",
    subtitle=(
        "Commercial performance across revenue, profitability, "
        "customers, sales channels and the UAE retail network."
    ),
    section="EMIRATES RETAIL GROUP • EXECUTIVE",
)


# =============================================================================
# Global Filters
# =============================================================================

filters = (
    render_global_filters()
)


# =============================================================================
# KPI Query
# =============================================================================

try:

    with st.spinner(
        "Loading executive performance..."
    ):

        kpi_data = get_executive_kpis(
            **filters
        )


except Exception as error:

    st.error(
        "Unable to load Executive Overview data."
    )

    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )

    st.stop()


if kpi_data.empty:

    st.info(
        "No data available for the selected filters."
    )

    st.stop()


kpi = kpi_data.iloc[0]


# =============================================================================
# KPI Row 1
# =============================================================================

column1, column2, column3, column4 = (
    st.columns(4)
)


column1.metric(
    label="Net Revenue",
    value=format_aed(
        kpi["TotalRevenue"]
    ),
)


column2.metric(
    label="Gross Profit",
    value=format_aed(
        kpi["TotalGrossProfit"]
    ),
)


column3.metric(
    label="Gross Margin",
    value=format_pct(
        kpi["GrossMarginPct"]
    ),
)


column4.metric(
    label="Average Order Value",
    value=format_aed(
        kpi["AverageOrderValue"]
    ),
)


# =============================================================================
# KPI Row 2
# =============================================================================

column5, column6, column7, column8 = (
    st.columns(4)
)


column5.metric(
    label="Completed Orders",
    value=format_count(
        kpi["TotalOrders"]
    ),
)


column6.metric(
    label="Purchasing Customers",
    value=format_count(
        kpi["TotalCustomers"]
    ),
)


column7.metric(
    label="Units Sold",
    value=format_count(
        kpi["TotalUnitsSold"]
    ),
)


gross_sales = float(
    kpi["TotalGrossSales"]
    or 0
)

discount_amount = float(
    kpi["TotalDiscountAmount"]
    or 0
)


if gross_sales != 0:

    effective_discount_rate = (
        100.0
        * discount_amount
        / gross_sales
    )

else:

    effective_discount_rate = 0.0


column8.metric(
    label="Effective Discount",
    value=format_pct(
        effective_discount_rate
    ),
)


# =============================================================================
# Trend
# =============================================================================

st.divider()


st.subheader(
    "Commercial Trend"
)


try:

    monthly_trend = (
        get_monthly_trend(
            **filters
        )
    )


except Exception as error:

    monthly_trend = None

    st.warning(
        "Unable to load monthly trend."
    )


if (
    monthly_trend is not None
    and not monthly_trend.empty
):

    trend_figure = px.line(
        monthly_trend,

        x="SalesYearMonth",

        y=[
            "TotalRevenue",
            "TotalGrossProfit",
        ],

        markers=True,

        title=(
            "Monthly Revenue and Gross Profit"
        ),

        color_discrete_sequence=[
            ERG_GREEN,
            ERG_GOLD,
        ],
    )


    trend_figure.update_layout(
        xaxis_title="Month",
        yaxis_title="AED",
        legend_title_text="Metric",
        hovermode="x unified",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        trend_figure,
        use_container_width=True,
    )


else:

    st.info(
        "No monthly trend data available "
        "for the selected filters."
    )


# =============================================================================
# Emirate + Channel
# =============================================================================

left_column, right_column = (
    st.columns(2)
)


with left_column:

    st.subheader(
        "Revenue by Emirate"
    )


    try:

        emirate_data = (
            get_revenue_by_emirate(
                start_date=filters[
                    "start_date"
                ],

                end_date=filters[
                    "end_date"
                ],
            )
        )


    except Exception:

        emirate_data = None


    if (
        emirate_data is not None
        and not emirate_data.empty
    ):

        emirate_figure = px.bar(
            emirate_data,

            x="EmirateName",
            y="TotalRevenue",

            title=(
                "Revenue by Billing Emirate"
            ),

            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        emirate_figure.update_layout(
            xaxis_title="Emirate",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            emirate_figure,
            use_container_width=True,
        )


    else:

        st.info(
            "No emirate data available."
        )


with right_column:

    st.subheader(
        "Channel Performance"
    )


    try:

        channel_data = (
            get_channel_performance(
                start_date=filters[
                    "start_date"
                ],

                end_date=filters[
                    "end_date"
                ],
            )
        )


    except Exception:

        channel_data = None


    if (
        channel_data is not None
        and not channel_data.empty
    ):

        channel_figure = px.bar(
            channel_data,

            x="ChannelName",
            y="TotalRevenue",

            color="ChannelName",

            title=(
                "Revenue by Sales Channel"
            ),

            color_discrete_sequence=[
                ERG_GREEN,
                ERG_RED,
                ERG_GOLD,
                "#344054",
                "#2E90FA",
            ],
        )


        channel_figure.update_layout(
            showlegend=False,
            xaxis_title="Sales Channel",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            channel_figure,
            use_container_width=True,
        )


    else:

        st.info(
            "No channel data available."
        )


# =============================================================================
# Top Categories
# =============================================================================

st.divider()


st.subheader(
    "Top Categories"
)


try:

    category_data = (
        get_top_categories(
            start_date=filters[
                "start_date"
            ],

            end_date=filters[
                "end_date"
            ],

            top_n=10,
        )
    )


except Exception:

    category_data = None


if (
    category_data is not None
    and not category_data.empty
):

    category_chart_data = (
        category_data
        .sort_values(
            "TotalRevenue",
            ascending=True,
        )
    )


    category_figure = px.bar(
        category_chart_data,

        x="TotalRevenue",
        y="CategoryName",

        orientation="h",

        title=(
            "Top 10 Categories by Revenue"
        ),

        color_discrete_sequence=[
            ERG_GREEN
        ],
    )


    category_figure.update_layout(
        xaxis_title="Revenue (AED)",
        yaxis_title="Category",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        category_figure,
        use_container_width=True,
    )


    with st.expander(
        "View Category Data"
    ):

        st.dataframe(
            category_data,
            use_container_width=True,
            hide_index=True,
        )


    csv_data = (
        category_data
        .to_csv(
            index=False
        )
        .encode(
            "utf-8"
        )
    )


    st.download_button(
        label="Download Top Categories CSV",

        data=csv_data,

        file_name=(
            "erg_top_categories.csv"
        ),

        mime="text/csv",
    )


else:

    st.info(
        "No category data available "
        "for the selected period."
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "Completed orders only • "
    "Revenue before returns unless explicitly stated."
)