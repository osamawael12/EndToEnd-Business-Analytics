"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
Page        : 02 Customer Scoring
===============================================================================
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from apps.ml_dashboard.components.data import (
    load_metadata,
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
    page_title="ERG | Customer Scoring",
    page_icon="👤",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Customer Risk Scoring",
    subtitle=(
        "Inspect individual customer inactivity risk, commercial value, "
        "and CRM prioritization."
    ),
    section="EMIRATES RETAIL GROUP • ML CUSTOMER SCORING",
)


# =============================================================================
# Load Data
# =============================================================================

try:

    metadata = load_metadata()
    scored = load_scored_customers()

except Exception as error:

    st.error(
        "Unable to load customer scoring artifacts."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if scored.empty:

    st.info(
        "No scored customers are available."
    )

    st.stop()


# =============================================================================
# Model Context
# =============================================================================

threshold = float(
    metadata.get(
        "selected_threshold",
        0.5,
    )
)

cutoff_date = metadata.get(
    "test_cutoff",
    "Unknown",
)

outcome_end = metadata.get(
    "test_outcome_end",
    "Unknown",
)


st.info(
    f"Historical scoring snapshot: {cutoff_date} • "
    f"Outcome window through {outcome_end} • "
    f"Classification threshold: {threshold:.2f}."
)


# =============================================================================
# Customer Selection
# =============================================================================

st.subheader(
    "Customer Lookup"
)


customer_ids = (
    scored["CustomerID"]
    .dropna()
    .tolist()
)


selected_customer_id = st.selectbox(
    "Select Customer ID",
    options=customer_ids,
)


customer = (
    scored.loc[
        scored["CustomerID"]
        == selected_customer_id
    ]
    .iloc[0]
)


risk_probability = float(
    customer[
        "InactivityRiskProbability"
    ]
)

risk_band = customer.get(
    "RiskBand",
    "Unknown",
)

predicted_inactive = int(
    customer.get(
        "PredictedInactive",
        risk_probability >= threshold,
    )
)

priority_band = customer.get(
    "PriorityBand",
    "Not Available",
)

priority_score = float(
    customer.get(
        "PriorityScore",
        0.0,
    )
)


# =============================================================================
# Main KPIs
# =============================================================================

st.divider()


kpi1, kpi2, kpi3, kpi4 = (
    st.columns(4)
)


kpi1.metric(
    "Inactivity Risk",
    format_pct(
        risk_probability * 100
    ),
)


kpi2.metric(
    "Risk Band",
    str(risk_band),
)


kpi3.metric(
    "Prediction",
    (
        "Predicted Inactive"
        if predicted_inactive
        else "Predicted Active"
    ),
)


kpi4.metric(
    "CRM Priority",
    str(priority_band),
)


# =============================================================================
# Risk Gauge
# =============================================================================

st.divider()

st.subheader(
    "Customer Risk Profile"
)


left, right = st.columns(
    [1.1, 1]
)


with left:

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_probability * 100,
            number={
                "suffix": "%",
                "valueformat": ".1f",
            },
            title={
                "text":
                    "Predicted 180-Day Inactivity Risk"
            },
            gauge={
                "axis": {
                    "range": [0, 100]
                },
                "bar": {
                    "color":
                        ERG_RED
                        if risk_probability >= threshold
                        else ERG_GREEN
                },
                "steps": [
                    {
                        "range": [
                            0,
                            threshold * 100,
                        ],
                        "color": "#EAF4EF",
                    },
                    {
                        "range": [
                            threshold * 100,
                            100,
                        ],
                        "color": "#FDECEC",
                    },
                ],
                "threshold": {
                    "line": {
                        "color": ERG_GOLD,
                        "width": 4,
                    },
                    "thickness": 0.8,
                    "value":
                        threshold * 100,
                },
            },
        )
    )


    gauge.update_layout(
        height=360,
        margin=dict(
            l=30,
            r=30,
            t=70,
            b=20,
        ),
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        gauge,
        use_container_width=True,
    )


with right:

    portfolio_average = float(
        scored[
            "InactivityRiskProbability"
        ].mean()
    )


    customer_percentile = float(
        (
            scored[
                "InactivityRiskProbability"
            ]
            <= risk_probability
        ).mean()
    )


    st.metric(
        "Portfolio Average Risk",
        format_pct(
            portfolio_average * 100
        ),
    )


    st.metric(
        "Customer Risk Percentile",
        format_pct(
            customer_percentile * 100
        ),
    )


    if "PriorityScore" in scored.columns:

        priority_percentile = float(
            (
                scored[
                    "PriorityScore"
                ]
                <= priority_score
            ).mean()
        )


        st.metric(
            "CRM Priority Percentile",
            format_pct(
                priority_percentile * 100
            ),
        )


# =============================================================================
# Customer Commercial Profile
# =============================================================================

st.divider()

st.subheader(
    "Commercial Profile"
)


commercial1, commercial2, commercial3, commercial4 = (
    st.columns(4)
)


commercial1.metric(
    "Recency",
    (
        f"{int(customer['RecencyDays']):,} days"
        if "RecencyDays" in customer
        else "N/A"
    ),
)


commercial2.metric(
    "Lifetime Orders",
    (
        format_count(
            customer["LifetimeOrders"]
        )
        if "LifetimeOrders" in customer
        else "N/A"
    ),
)


commercial3.metric(
    "Lifetime Revenue",
    (
        format_aed(
            customer["LifetimeRevenue"]
        )
        if "LifetimeRevenue" in customer
        else "N/A"
    ),
)


commercial4.metric(
    "Average Order Value",
    (
        format_aed(
            customer["AverageOrderValue"]
        )
        if "AverageOrderValue" in customer
        else "N/A"
    ),
)


commercial5, commercial6, commercial7, commercial8 = (
    st.columns(4)
)


commercial5.metric(
    "Orders — Last 180 Days",
    (
        format_count(
            customer["OrdersLast180Days"]
        )
        if "OrdersLast180Days" in customer
        else "N/A"
    ),
)


commercial6.metric(
    "Revenue — Last 180 Days",
    (
        format_aed(
            customer["RevenueLast180Days"]
        )
        if "RevenueLast180Days" in customer
        else "N/A"
    ),
)


commercial7.metric(
    "Customer Tenure",
    (
        f"{int(customer['CustomerTenureDays']):,} days"
        if "CustomerTenureDays" in customer
        else "N/A"
    ),
)


commercial8.metric(
    "Acquisition Channel",
    str(
        customer.get(
            "AcquisitionChannel",
            "N/A",
        )
    ),
)


# =============================================================================
# Behavioral Profile
# =============================================================================

st.divider()

st.subheader(
    "Behavior & Experience"
)


behavior1, behavior2, behavior3, behavior4 = (
    st.columns(4)
)


behavior1.metric(
    "Discounted Order Share",
    (
        format_pct(
            float(
                customer[
                    "DiscountedOrderShare"
                ]
            ) * 100
        )
        if "DiscountedOrderShare" in customer
        else "N/A"
    ),
)


behavior2.metric(
    "Historical Return Rate",
    (
        format_pct(
            float(
                customer[
                    "HistoricalReturnRate"
                ]
            ) * 100
        )
        if "HistoricalReturnRate" in customer
        else "N/A"
    ),
)


behavior3.metric(
    "E-commerce Share",
    (
        format_pct(
            float(
                customer[
                    "EcommerceOrderShare"
                ]
            ) * 100
        )
        if "EcommerceOrderShare" in customer
        else "N/A"
    ),
)


behavior4.metric(
    "Delayed Delivery Rate",
    (
        format_pct(
            float(
                customer[
                    "HistoricalDelayedDeliveryRate"
                ]
            ) * 100
        )
        if "HistoricalDelayedDeliveryRate" in customer
        else "N/A"
    ),
)


# =============================================================================
# Customer vs Portfolio
# =============================================================================

st.divider()

st.subheader(
    "Customer vs Portfolio"
)


comparison_features = {
    "Recency Days":
        "RecencyDays",

    "Lifetime Orders":
        "LifetimeOrders",

    "Orders Last 180 Days":
        "OrdersLast180Days",

    "Lifetime Revenue":
        "LifetimeRevenue",

    "Average Order Value":
        "AverageOrderValue",

    "Category Diversity":
        "CategoryDiversity",
}


comparison_rows = []


for label, column in comparison_features.items():

    if column not in scored.columns:
        continue

    customer_value = float(
        customer[column]
    )

    portfolio_median = float(
        scored[column].median()
    )

    comparison_rows.append(
        {
            "Metric": label,
            "Customer": customer_value,
            "Portfolio Median":
                portfolio_median,
        }
    )


if comparison_rows:

    import pandas as pd

    comparison_df = pd.DataFrame(
        comparison_rows
    )


    figure = go.Figure()


    figure.add_trace(
        go.Bar(
            name="Customer",
            x=comparison_df["Metric"],
            y=comparison_df["Customer"],
            marker_color=ERG_GOLD,
        )
    )


    figure.add_trace(
        go.Bar(
            name="Portfolio Median",
            x=comparison_df["Metric"],
            y=comparison_df[
                "Portfolio Median"
            ],
            marker_color=ERG_GREEN,
        )
    )


    figure.update_layout(
        barmode="group",
        xaxis_title="",
        yaxis_title="Value",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        legend_title_text="",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Detailed Feature Record
# =============================================================================

st.divider()

st.subheader(
    "Scoring Detail"
)


detail_columns = [
    "CustomerID",
    "CutoffDate",
    "OutcomeEndDate",
    "InactivityRiskProbability",
    "PredictedInactive",
    "SelectedThreshold",
    "RiskPercentile",
    "RiskBand",
    "CustomerValueScore",
    "PriorityScore",
    "PriorityPercentile",
    "PriorityBand",
    "ModelVersion",
    "ModelName",
]


detail_columns = [
    column
    for column in detail_columns
    if column in scored.columns
]


st.dataframe(
    customer[
        detail_columns
    ]
    .to_frame()
    .T,
    use_container_width=True,
    hide_index=True,
)


# =============================================================================
# Interpretation
# =============================================================================

st.info(
    "The inactivity probability is a model estimate based on customer "
    "behavior observed on or before the scoring cutoff. Risk Band is a "
    "relative portfolio ranking, while PredictedInactive uses the model's "
    f"selected classification threshold of {threshold:.2f}. CRM Priority "
    "combines predicted risk with historical customer value."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Source: customer_inactivity_scored_customers.csv • "
    f"Model: {metadata.get('model_name', 'Unknown')} • "
    "Predictions indicate risk associations and do not guarantee future behavior."
)