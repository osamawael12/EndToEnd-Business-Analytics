"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 03 Customers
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
from apps.sql_dashboard.queries.customers import (
    get_acquisition_channel_performance,
    get_cohort_retention,
    get_customer_kpis,
    get_high_value_at_risk,
    get_inactivity_summary,
    get_loyalty_comparison,
    get_repeat_purchase_distribution,
    get_retention_curve,
    get_rfm_segments,
    get_top_customers,
)


# =============================================================================
# Page
# =============================================================================

st.set_page_config(
    page_title="ERG | Customer Analytics",
    page_icon="👥",
    layout="wide",
)

apply_erg_theme()


render_page_header(
    title="Customer Analytics",
    subtitle=(
        "Customer value, repeat purchasing, loyalty, behavioral "
        "segmentation, inactivity and cohort retention."
    ),
    section="EMIRATES RETAIL GROUP • CUSTOMERS",
)


filters = render_global_filters()


# =============================================================================
# Period KPIs
# =============================================================================

st.subheader("Customer Performance")


try:
    customer_kpis = get_customer_kpis(
        **filters
    )
except Exception as error:
    st.error(
        "Unable to load customer performance."
    )

    with st.expander("Technical Details"):
        st.code(str(error))

    st.stop()


if customer_kpis.empty:
    st.info(
        "No customer data available for the selected filters."
    )
    st.stop()


kpi = customer_kpis.iloc[0]


row1 = st.columns(4)

row1[0].metric(
    "Purchasing Customers",
    format_count(kpi["PurchasingCustomers"]),
)

row1[1].metric(
    "Customer Revenue",
    format_aed(kpi["TotalRevenue"]),
)

row1[2].metric(
    "Revenue / Customer",
    format_aed(
        kpi["AverageRevenuePerCustomer"]
    ),
)

row1[3].metric(
    "Orders / Customer",
    f'{float(kpi["AverageOrdersPerCustomer"] or 0):,.2f}',
)


row2 = st.columns(4)

row2[0].metric(
    "Completed Orders",
    format_count(kpi["TotalOrders"]),
)

row2[1].metric(
    "Average Order Value",
    format_aed(kpi["AverageOrderValue"]),
)

row2[2].metric(
    "Gross Profit",
    format_aed(kpi["TotalGrossProfit"]),
)

row2[3].metric(
    "Gross Margin",
    format_pct(kpi["GrossMarginPct"]),
)


st.caption(
    "KPIs above respect the selected Global Filters. "
    "Lifecycle analyses below use full customer purchase history."
)


# =============================================================================
# Repeat Purchase + Loyalty
# =============================================================================

st.divider()
st.subheader("Customer Value & Loyalty")

left, right = st.columns(2)


with left:

    try:
        frequency = (
            get_repeat_purchase_distribution()
        )
    except Exception:
        frequency = None

    if frequency is not None and not frequency.empty:

        figure = px.bar(
            frequency,
            x="PurchaseFrequencyBand",
            y="TotalCustomers",
            title="Repeat Purchase Distribution",
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )

        figure.update_layout(
            xaxis_title="Purchase Frequency",
            yaxis_title="Customers",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


with right:

    try:
        loyalty = get_loyalty_comparison()
    except Exception:
        loyalty = None

    if loyalty is not None and not loyalty.empty:

        figure = px.bar(
            loyalty,
            x="LoyaltyStatus",
            y="AverageRevenuePerCustomer",
            color="LoyaltyStatus",
            title="Average Customer Revenue by Loyalty Status",
            color_discrete_sequence=[
                ERG_GREEN,
                ERG_GOLD,
            ],
        )

        figure.update_layout(
            showlegend=False,
            xaxis_title="",
            yaxis_title="Average Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )

        st.caption(
            "Loyalty comparison shows association, "
            "not causal program impact."
        )


# =============================================================================
# Acquisition
# =============================================================================

try:
    acquisition = (
        get_acquisition_channel_performance()
    )
except Exception:
    acquisition = None


if acquisition is not None and not acquisition.empty:

    figure = px.bar(
        acquisition,
        x="AcquisitionChannel",
        y="TotalRevenue",
        color="AverageRevenuePerCustomer",
        title="Customer Value by Acquisition Channel",
        color_continuous_scale=[
            ERG_GOLD,
            ERG_GREEN,
        ],
    )

    figure.update_layout(
        xaxis_title="Acquisition Channel",
        yaxis_title="Lifetime Revenue (AED)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# RFM
# =============================================================================

st.divider()
st.subheader("RFM Customer Segmentation")


try:
    rfm = get_rfm_segments()
except Exception as error:
    rfm = None
    st.warning(
        f"Unable to load RFM analysis: {error}"
    )


if rfm is not None and not rfm.empty:

    rfm_left, rfm_right = st.columns(2)


    with rfm_left:

        customer_figure = px.bar(
            rfm.sort_values(
                "TotalCustomers",
                ascending=True,
            ),
            x="TotalCustomers",
            y="RFMSegment",
            orientation="h",
            title="Customers by RFM Segment",
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )

        customer_figure.update_layout(
            xaxis_title="Customers",
            yaxis_title="",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            customer_figure,
            use_container_width=True,
        )


    with rfm_right:

        revenue_figure = px.bar(
            rfm.sort_values(
                "TotalRevenue",
                ascending=True,
            ),
            x="TotalRevenue",
            y="RFMSegment",
            orientation="h",
            title="Revenue by RFM Segment",
            color_discrete_sequence=[
                ERG_GOLD
            ],
        )

        revenue_figure.update_layout(
            xaxis_title="Lifetime Revenue (AED)",
            yaxis_title="",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            revenue_figure,
            use_container_width=True,
        )


    with st.expander(
        "View RFM Segment Metrics"
    ):

        st.dataframe(
            rfm,
            use_container_width=True,
            hide_index=True,
        )


# =============================================================================
# Customer Activity
# =============================================================================

st.divider()
st.subheader("Customer Activity & Reactivation")


try:
    inactivity = get_inactivity_summary()
except Exception:
    inactivity = None


if inactivity is not None and not inactivity.empty:

    activity_order = [
        "Recently Active",
        "Active",
        "Cooling",
        "At Risk",
        "Inactive",
    ]

    figure = px.bar(
        inactivity,
        x="ActivityStatus",
        y="TotalCustomers",
        color="ActivityStatus",
        category_orders={
            "ActivityStatus": activity_order
        },
        title="Customer Inactivity Profile",
        color_discrete_map={
            "Recently Active": ERG_GREEN,
            "Active": "#2E90FA",
            "Cooling": ERG_GOLD,
            "At Risk": "#F79009",
            "Inactive": ERG_RED,
        },
    )

    figure.update_layout(
        showlegend=False,
        xaxis_title="Activity Status",
        yaxis_title="Customers",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# High Value At-Risk
# =============================================================================

try:
    watchlist = get_high_value_at_risk(
        top_n=50
    )
except Exception:
    watchlist = None


if watchlist is not None and not watchlist.empty:

    st.markdown("#### High-Value At-Risk Watchlist")

    critical_count = (
        watchlist[
            watchlist["ReactivationPriority"]
            == "Critical"
        ]
        .shape[0]
    )

    watch1, watch2, watch3 = st.columns(3)

    watch1.metric(
        "Customers on Watchlist",
        format_count(len(watchlist)),
    )

    watch2.metric(
        "Critical Priority",
        format_count(critical_count),
    )

    watch3.metric(
        "Watchlist Lifetime Revenue",
        format_aed(
            watchlist[
                "LifetimeRevenue"
            ].sum()
        ),
    )

    st.dataframe(
        watchlist,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download Reactivation Watchlist",
        data=(
            watchlist
            .to_csv(index=False)
            .encode("utf-8-sig")
        ),
        file_name=(
            "erg_high_value_at_risk_customers.csv"
        ),
        mime="text/csv",
    )


# =============================================================================
# Cohort Retention
# =============================================================================

st.divider()
st.subheader("Cohort Retention")

max_month = st.slider(
    "Retention horizon (months)",
    min_value=3,
    max_value=24,
    value=12,
)


try:
    retention = get_cohort_retention(
        max_month=max_month
    )

    retention_curve = get_retention_curve(
        max_month=max_month
    )

except Exception as error:
    retention = None
    retention_curve = None

    st.warning(
        f"Unable to load retention analysis: {error}"
    )


if (
    retention_curve is not None
    and not retention_curve.empty
):

    figure = px.line(
        retention_curve,
        x="CohortIndex",
        y="WeightedRetentionPct",
        markers=True,
        title="Weighted Customer Retention Curve",
        color_discrete_sequence=[
            ERG_GREEN
        ],
    )

    figure.update_layout(
        xaxis_title="Months Since First Purchase",
        yaxis_title="Retention (%)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Retention Heatmap
# =============================================================================

if retention is not None and not retention.empty:

    heatmap_data = (
        retention
        .pivot(
            index="CohortYearMonth",
            columns="CohortIndex",
            values="RetentionPct",
        )
        .sort_index()
    )

    # Keep recent cohorts lower in the matrix.
    heatmap_data.columns = [
        f"M{int(column)}"
        for column in heatmap_data.columns
    ]

    figure = px.imshow(
        heatmap_data,
        aspect="auto",
        text_auto=".1f",
        color_continuous_scale=[
            "#F2F4F7",
            "#A6D8B7",
            ERG_GREEN,
        ],
        labels={
            "x": "Months Since Acquisition",
            "y": "Customer Cohort",
            "color": "Retention %",
        },
        title="Customer Cohort Retention Heatmap",
    )

    figure.update_layout(
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )

    st.caption(
        "M0 is the first-purchase month and should be 100%. "
        "Later months measure customers returning for another completed purchase."
    )


# =============================================================================
# Top Customers - Selected Period
# =============================================================================

st.divider()
st.subheader("Top Customers — Selected Period")


try:
    top_customers = get_top_customers(
        **filters,
        top_n=25,
    )
except Exception:
    top_customers = None


if (
    top_customers is not None
    and not top_customers.empty
):

    figure_data = (
        top_customers
        .head(15)
        .sort_values(
            "TotalRevenue",
            ascending=True,
        )
    )

    figure = px.bar(
        figure_data,
        x="TotalRevenue",
        y="CustomerNumber",
        orientation="h",
        title="Top Customers by Revenue",
        color_discrete_sequence=[
            ERG_GREEN
        ],
    )

    figure.update_layout(
        xaxis_title="Revenue (AED)",
        yaxis_title="Customer",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )

    with st.expander(
        "View Customer Performance Data"
    ):
        st.dataframe(
            top_customers,
            use_container_width=True,
            hide_index=True,
        )


# =============================================================================
# Footer
# =============================================================================

st.divider()

render_footer(
    "Source: BusinessAnalyticsDB • "
    "vw_SalesDetail / vw_CustomerSummary • "
    "Completed orders only • "
    "RFM and cohort metrics use customer lifetime history • "
    "Revenue before returns unless stated otherwise."
)