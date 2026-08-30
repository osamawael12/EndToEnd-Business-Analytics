"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 05 Stores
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

from apps.sql_dashboard.queries.stores import (
    get_monthly_store_performance,
    get_store_concentration,
    get_store_emirate_performance,
    get_store_kpis,
    get_store_matrix,
    get_store_performance,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Store Analytics",
    page_icon="🏬",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Store Analytics",
    subtitle=(
        "Physical retail network performance, productivity, "
        "profitability, geographic mix and store benchmarking."
    ),
    section="EMIRATES RETAIL GROUP • STORES",
)


# =============================================================================
# Global Filters
# =============================================================================

filters = render_global_filters()


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading store performance..."
    ):

        kpi_data = get_store_kpis(
            **filters
        )

except Exception as error:

    st.error(
        "Unable to load Store Analytics data."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if kpi_data.empty:

    st.info(
        "No physical-store sales available "
        "for the selected filters."
    )

    st.stop()


kpi = kpi_data.iloc[0]


# =============================================================================
# KPI Row 1
# =============================================================================

row1 = st.columns(4)


row1[0].metric(
    "Selling Stores",
    format_count(
        kpi["ActiveSellingStores"]
    ),
)


row1[1].metric(
    "Store Revenue",
    format_aed(
        kpi["TotalRevenue"]
    ),
)


row1[2].metric(
    "Gross Profit",
    format_aed(
        kpi["TotalGrossProfit"]
    ),
)


row1[3].metric(
    "Gross Margin",
    format_pct(
        kpi["GrossMarginPct"]
    ),
)


# =============================================================================
# KPI Row 2
# =============================================================================

row2 = st.columns(4)


row2[0].metric(
    "Store Orders",
    format_count(
        kpi["TotalOrders"]
    ),
)


row2[1].metric(
    "Store Customers",
    format_count(
        kpi["TotalCustomers"]
    ),
)


row2[2].metric(
    "Units Sold",
    format_count(
        kpi["TotalUnitsSold"]
    ),
)


row2[3].metric(
    "Average Order Value",
    format_aed(
        kpi["AverageOrderValue"]
    ),
)


st.caption(
    "Store analytics include only completed orders "
    "explicitly associated with a physical StoreID."
)


# =============================================================================
# Store Ranking
# =============================================================================

st.divider()

st.subheader(
    "Store Performance"
)


try:
    stores = get_store_performance(
        **filters
    )
except Exception as error:

    stores = None

    st.warning(
        f"Unable to load store ranking: {error}"
    )


if (
    stores is not None
    and not stores.empty
):

    ranking_metric = st.selectbox(
        "Rank stores by",
        options=[
            "TotalRevenue",
            "TotalGrossProfit",
            "RevenuePerSquareMeter",
        ],
        format_func=lambda value: {
            "TotalRevenue":
                "Revenue",
            "TotalGrossProfit":
                "Gross Profit",
            "RevenuePerSquareMeter":
                "Revenue / m²",
        }[value],
    )


    ranked = (
        stores
        .sort_values(
            ranking_metric,
            ascending=True,
        )
    )


    figure = px.bar(
        ranked,
        x=ranking_metric,
        y="StoreName",
        orientation="h",
        color="GrossMarginPct",
        hover_data=[
            "EmirateName",
            "StoreType",
            "TotalOrders",
            "TotalRevenue",
            "RevenuePerSquareMeter",
        ],
        title=(
            "Physical Store Ranking"
        ),
        color_continuous_scale=[
            ERG_RED,
            ERG_GOLD,
            ERG_GREEN,
        ],
    )


    figure.update_layout(
        yaxis_title="Store",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Geographic Performance
# =============================================================================

st.divider()

st.subheader(
    "Retail Network Geography"
)


try:
    emirates = (
        get_store_emirate_performance(
            **filters
        )
    )
except Exception:
    emirates = None


if (
    emirates is not None
    and not emirates.empty
):

    geo_left, geo_right = (
        st.columns(2)
    )


    with geo_left:

        figure = px.bar(
            emirates,
            x="EmirateName",
            y="TotalRevenue",
            color="GrossMarginPct",
            title=(
                "Store Revenue by Emirate"
            ),
            color_continuous_scale=[
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Emirate",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with geo_right:

        figure = px.bar(
            emirates,
            x="EmirateName",
            y="SellingStores",
            title=(
                "Selling Stores by Emirate"
            ),
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="Emirate",
            yaxis_title="Stores",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Store Performance Matrix
# =============================================================================

st.divider()

st.subheader(
    "Store Productivity Matrix"
)


try:
    matrix = get_store_matrix(
        **filters
    )
except Exception as error:

    matrix = None

    st.warning(
        f"Unable to load productivity matrix: {error}"
    )


if (
    matrix is not None
    and not matrix.empty
):

    figure = px.scatter(
        matrix,
        x="TotalRevenue",
        y="RevenuePerSquareMeter",
        size="TotalOrders",
        color="StoreClassification",
        hover_name="StoreName",
        hover_data=[
            "EmirateName",
            "StoreSizeSqM",
            "GrossMarginPct",
            "TotalGrossProfit",
        ],
        title=(
            "Revenue vs Space Productivity"
        ),
        color_discrete_map={
            "Top Performer":
                ERG_GREEN,

            "High Revenue / Productivity Opportunity":
                ERG_GOLD,

            "Efficient Store":
                "#2E90FA",

            "Performance Opportunity":
                ERG_RED,
        },
    )


    average_revenue = float(
        matrix[
            "AverageStoreRevenue"
        ].iloc[0]
        or 0
    )


    average_productivity = float(
        matrix[
            "AverageRevenuePerSquareMeter"
        ].iloc[0]
        or 0
    )


    figure.add_vline(
        x=average_revenue,
        line_dash="dash",
        line_color="#667085",
    )


    figure.add_hline(
        y=average_productivity,
        line_dash="dash",
        line_color="#667085",
    )


    figure.update_layout(
        xaxis_title="Store Revenue (AED)",
        yaxis_title="Revenue per m² (AED)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    classification = (
        matrix
        .groupby(
            "StoreClassification",
            as_index=False,
        )
        .agg(
            Stores=(
                "StoreID",
                "count",
            ),
            TotalRevenue=(
                "TotalRevenue",
                "sum",
            ),
            TotalGrossProfit=(
                "TotalGrossProfit",
                "sum",
            ),
        )
    )


    with st.expander(
        "View Store Classification"
    ):

        st.dataframe(
            classification,
            use_container_width=True,
            hide_index=True,
        )


# =============================================================================
# Monthly Trend
# =============================================================================

st.divider()

st.subheader(
    "Store Trend"
)


try:
    monthly = (
        get_monthly_store_performance(
            **filters
        )
    )
except Exception:
    monthly = None


if (
    monthly is not None
    and not monthly.empty
):

    available_stores = (
        monthly["StoreName"]
        .dropna()
        .unique()
        .tolist()
    )


    selected_stores = (
        st.multiselect(
            "Stores to compare",
            options=available_stores,
            default=available_stores[:5],
        )
    )


    if selected_stores:

        trend_data = (
            monthly[
                monthly[
                    "StoreName"
                ].isin(
                    selected_stores
                )
            ]
        )


        figure = px.line(
            trend_data,
            x="SalesYearMonth",
            y="TotalRevenue",
            color="StoreName",
            markers=True,
            title=(
                "Monthly Revenue by Store"
            ),
        )


        figure.update_layout(
            xaxis_title="Month",
            yaxis_title="Revenue (AED)",
            legend_title_text="Store",
            hovermode="x unified",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    else:

        st.info(
            "Select at least one store "
            "to display the trend."
        )


# =============================================================================
# Revenue Concentration
# =============================================================================

st.divider()

st.subheader(
    "Store Revenue Concentration"
)


try:
    concentration = (
        get_store_concentration(
            **filters
        )
    )
except Exception:
    concentration = None


if (
    concentration is not None
    and not concentration.empty
):

    figure = px.line(
        concentration,
        x="RevenueRank",
        y="CumulativeRevenuePct",
        markers=True,
        title=(
            "Cumulative Store Revenue"
        ),
        hover_data=[
            "StoreName",
            "TotalRevenue",
            "RevenueContributionPct",
        ],
        color_discrete_sequence=[
            ERG_GREEN
        ],
    )


    figure.add_hline(
        y=80,
        line_dash="dash",
        line_color=ERG_RED,
    )


    figure.update_layout(
        xaxis_title="Store Revenue Rank",
        yaxis_title="Cumulative Revenue (%)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Performance Table
# =============================================================================

if (
    stores is not None
    and not stores.empty
):

    st.divider()

    st.subheader(
        "Store Performance Detail"
    )


    st.dataframe(
        stores,
        use_container_width=True,
        hide_index=True,
    )


    csv_data = (
        stores
        .to_csv(
            index=False
        )
        .encode(
            "utf-8-sig"
        )
    )


    st.download_button(
        label=(
            "Download Store Performance CSV"
        ),
        data=csv_data,
        file_name=(
            "erg_store_performance.csv"
        ),
        mime="text/csv",
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "dbo.vw_SalesDetail / dbo.Stores • "
    "Completed physical-store orders only • "
    "Revenue and gross profit before returns."
)