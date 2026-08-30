"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
Page        : 01 Risk Dashboard
===============================================================================
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from apps.ml_dashboard.components.data import (
    load_metadata,
    load_risk_band_summary,
    load_scored_customers,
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


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Customer Risk",
    page_icon="🎯",
    layout="wide",
)


apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Customer Inactivity Risk",
    subtitle=(
        "Portfolio risk prioritization for customers scored by the "
        "ERG 180-day inactivity prediction model."
    ),
    section="EMIRATES RETAIL GROUP • ML RISK",
)


# =============================================================================
# Load Artifacts
# =============================================================================

try:

    metadata = load_metadata()

    scored = (
        load_scored_customers()
    )

    risk_summary = (
        load_risk_band_summary()
    )


except Exception as error:

    st.error(
        "Unable to load ML scoring artifacts."
    )


    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )


    st.stop()


if scored.empty:

    st.info(
        "No scored customers are available."
    )

    st.stop()


# =============================================================================
# Model Context
# =============================================================================

cutoff_date = metadata.get(
    "test_cutoff",
    "Unknown",
)


outcome_end = metadata.get(
    "test_outcome_end",
    "Unknown",
)


threshold = float(
    metadata.get(
        "selected_threshold",
        0.5,
    )
)


st.info(
    f"Scoring snapshot: {cutoff_date} • "
    f"Outcome window through {outcome_end} • "
    f"Classification threshold: {threshold:.2f}. "
    "This artifact is a historical test snapshot, not a live 2026 score."
)


# =============================================================================
# Portfolio KPIs
# =============================================================================

total_customers = len(
    scored
)


predicted_inactive = int(
    scored[
        "PredictedInactive"
    ].sum()
)


average_risk = float(
    scored[
        "InactivityRiskProbability"
    ].mean()
)


predicted_inactive_rate = (
    100.0
    * predicted_inactive
    / total_customers
    if total_customers
    else 0
)


high_risk_count = int(
    (
        scored[
            "RiskBand"
        ] == "High Risk"
    ).sum()
)


critical_priority_count = (
    int(
        (
            scored[
                "PriorityBand"
            ] == "Critical Priority"
        ).sum()
    )
    if "PriorityBand" in scored.columns
    else 0
)


# =============================================================================
# KPI Row 1
# =============================================================================

row1 = st.columns(4)


row1[0].metric(
    "Customers Scored",
    format_count(
        total_customers
    ),
)


row1[1].metric(
    "Predicted Inactive",
    format_count(
        predicted_inactive
    ),
)


row1[2].metric(
    "Predicted Inactive Rate",
    format_pct(
        predicted_inactive_rate
    ),
)


row1[3].metric(
    "Average Predicted Risk",
    format_pct(
        average_risk * 100
    ),
)


# =============================================================================
# KPI Row 2
# =============================================================================

row2 = st.columns(4)


row2[0].metric(
    "High Risk Customers",
    format_count(
        high_risk_count
    ),
)


row2[1].metric(
    "Critical CRM Priority",
    format_count(
        critical_priority_count
    ),
)


if "LifetimeRevenue" in scored.columns:

    high_risk_revenue = float(
        scored.loc[
            scored["RiskBand"]
            == "High Risk",
            "LifetimeRevenue",
        ].sum()
    )


    total_revenue = float(
        scored[
            "LifetimeRevenue"
        ].sum()
    )


    high_risk_revenue_share = (
        100.0
        * high_risk_revenue
        / total_revenue
        if total_revenue
        else 0
    )


    row2[2].metric(
        "High-Risk Customer Value",
        format_aed(
            high_risk_revenue
        ),
    )


    row2[3].metric(
        "Value in High-Risk Band",
        format_pct(
            high_risk_revenue_share
        ),
    )


# =============================================================================
# Risk Distribution
# =============================================================================

st.divider()


st.subheader(
    "Portfolio Risk Distribution"
)


risk_order = [
    "High Risk",
    "Medium Risk",
    "Low Risk",
]


risk_counts = (
    scored[
        "RiskBand"
    ]
    .value_counts()
    .reindex(
        risk_order,
        fill_value=0,
    )
    .rename_axis(
        "RiskBand"
    )
    .reset_index(
        name="Customers"
    )
)


left, right = st.columns(2)


with left:

    figure = px.bar(
        risk_counts,
        x="RiskBand",
        y="Customers",
        color="RiskBand",
        category_orders={
            "RiskBand":
                risk_order
        },
        title=(
            "Customers by Risk Band"
        ),
        color_discrete_map={
            "High Risk":
                ERG_RED,

            "Medium Risk":
                ERG_GOLD,

            "Low Risk":
                ERG_GREEN,
        },
    )


    figure.update_layout(
        showlegend=False,
        xaxis_title="Risk Band",
        yaxis_title="Customers",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


with right:

    figure = px.histogram(
        scored,
        x="InactivityRiskProbability",
        nbins=30,
        title=(
            "Predicted Risk Distribution"
        ),
        color_discrete_sequence=[
            ERG_GREEN
        ],
    )


    figure.add_vline(
        x=threshold,
        line_dash="dash",
        line_color=ERG_RED,
        annotation_text=(
            f"Threshold {threshold:.2f}"
        ),
    )


    figure.update_layout(
        xaxis_title=(
            "Inactivity Risk Probability"
        ),
        yaxis_title="Customers",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Risk Band Quality
# =============================================================================

st.divider()


st.subheader(
    "Risk Band Validation"
)


if not risk_summary.empty:

    validation_data = (
        risk_summary.copy()
    )


    validation_data[
        "AveragePredictedRiskPct"
    ] = (
        validation_data[
            "AveragePredictedRisk"
        ]
        * 100
    )


    validation_data[
        "ObservedInactiveRatePct"
    ] = (
        validation_data[
            "ObservedInactiveRate"
        ]
        * 100
    )


    figure = px.bar(
        validation_data,
        x="RiskBand",
        y=[
            "AveragePredictedRiskPct",
            "ObservedInactiveRatePct",
        ],
        barmode="group",
        category_orders={
            "RiskBand":
                risk_order
        },
        title=(
            "Predicted vs Observed Inactivity by Risk Band"
        ),
        color_discrete_sequence=[
            ERG_GOLD,
            ERG_GREEN,
        ],
    )


    figure.update_layout(
        xaxis_title="Risk Band",
        yaxis_title="Rate (%)",
        legend_title_text="Metric",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    st.caption(
        "Observed inactivity is available here because this is the "
        "historical test snapshot. Future production scores would not "
        "have an observed outcome at scoring time."
    )


# =============================================================================
# Risk × Value
# =============================================================================

if (
    "LifetimeRevenue"
    in scored.columns
):

    st.divider()


    st.subheader(
        "Risk × Customer Value"
    )


    figure = px.scatter(
        scored,
        x="LifetimeRevenue",
        y="InactivityRiskProbability",
        color="RiskBand",
        size=(
            "LifetimeOrders"
            if "LifetimeOrders"
            in scored.columns
            else None
        ),
        hover_data=[
            column
            for column in [
                "CustomerID",
                "LifetimeOrders",
                "RecencyDays",
                "PriorityBand",
            ]
            if column in scored.columns
        ],
        title=(
            "Customer Value vs Predicted Inactivity Risk"
        ),
        color_discrete_map={
            "High Risk":
                ERG_RED,

            "Medium Risk":
                ERG_GOLD,

            "Low Risk":
                ERG_GREEN,
        },
    )


    figure.add_hline(
        y=threshold,
        line_dash="dash",
        line_color="#667085",
    )


    figure.update_layout(
        xaxis_title=(
            "Lifetime Revenue (AED)"
        ),
        yaxis_title=(
            "Inactivity Risk Probability"
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# CRM Priority
# =============================================================================

st.divider()


st.subheader(
    "CRM Priority Queue"
)


priority_data = (
    scored.copy()
)


if "PriorityScore" in priority_data.columns:

    priority_data = (
        priority_data
        .sort_values(
            [
                "PriorityScore",
                "InactivityRiskProbability",
            ],
            ascending=False,
        )
    )

else:

    priority_data = (
        priority_data
        .sort_values(
            "InactivityRiskProbability",
            ascending=False,
        )
    )


priority_filter = st.multiselect(
    "Risk bands",
    options=risk_order,
    default=[
        "High Risk",
        "Medium Risk",
    ],
)


priority_data = (
    priority_data[
        priority_data[
            "RiskBand"
        ].isin(
            priority_filter
        )
    ]
)


display_columns = [
    "CustomerID",
    "InactivityRiskProbability",
    "RiskBand",
    "PredictedInactive",
    "RecencyDays",
    "LifetimeOrders",
    "LifetimeRevenue",
    "RevenueLast180Days",
    "PriorityScore",
    "PriorityBand",
]


display_columns = [
    column
    for column in display_columns
    if column
    in priority_data.columns
]


st.dataframe(
    priority_data[
        display_columns
    ].head(100),
    use_container_width=True,
    hide_index=True,
)


st.download_button(
    label=(
        "Download CRM Priority Queue CSV"
    ),
    data=(
        priority_data[
            display_columns
        ]
        .to_csv(index=False)
        .encode("utf-8-sig")
    ),
    file_name=(
        "erg_customer_inactivity_priority.csv"
    ),
    mime="text/csv",
)


# =============================================================================
# Model Context
# =============================================================================

st.divider()


model1, model2, model3 = (
    st.columns(3)
)


model1.metric(
    "Model",
    metadata.get(
        "model_name",
        "Unknown",
    ),
)


model2.metric(
    "Model Version",
    metadata.get(
        "model_version",
        "Unknown",
    ),
)


model3.metric(
    "Prediction Horizon",
    (
        f"{metadata.get('outcome_days', 180)} days"
    ),
)


# =============================================================================
# Interpretation
# =============================================================================

st.info(
    "Risk bands are relative portfolio prioritization bands: "
    "the highest-risk 20% are High Risk, the next 30% Medium Risk, "
    "and the remaining 50% Low Risk. They are distinct from the "
    "0.40 classification threshold used for PredictedInactive."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Source: customer_inactivity_scored_customers.csv • "
    "Model: Logistic Regression • "
    "Risk estimates are predictive associations, not guaranteed outcomes."
)