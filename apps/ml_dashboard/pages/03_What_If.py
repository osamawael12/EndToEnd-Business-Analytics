"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
Page        : 03 What If
Purpose     : Interactive customer inactivity scenario analysis
===============================================================================
"""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.ml_dashboard.components.data import (
    load_metadata,
    load_scored_customers,
)

from apps.sql_dashboard.components.formatting import (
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
    page_title="ERG | What-If Analysis",
    page_icon="🧪",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Paths
# =============================================================================

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parents[3]
)

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "artifacts"
    / "customer_inactivity_pipeline.joblib"
)


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="What-If Risk Analysis",
    subtitle=(
        "Explore how alternative customer feature values change the "
        "model's predicted 180-day inactivity risk."
    ),
    section="EMIRATES RETAIL GROUP • ML SCENARIO ANALYSIS",
)


# =============================================================================
# Load Model
# =============================================================================

@st.cache_resource(
    show_spinner=False,
)
def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_PATH}"
        )

    return joblib.load(
        MODEL_PATH
    )


# =============================================================================
# Helpers
# =============================================================================

def safe_float(
    value,
    default: float = 0.0,
) -> float:
    """Safely convert dataframe values to float."""

    try:

        if pd.isna(value):
            return default

        return float(value)

    except (
        TypeError,
        ValueError,
    ):

        return default


def safe_int(
    value,
    default: int = 0,
) -> int:
    """Safely convert dataframe values to integer."""

    try:

        if pd.isna(value):
            return default

        return int(float(value))

    except (
        TypeError,
        ValueError,
    ):

        return default


def clamp(
    value: float,
    minimum: float,
    maximum: float,
) -> float:

    return max(
        minimum,
        min(
            maximum,
            value,
        ),
    )


def prepare_model_features(
    dataframe: pd.DataFrame,
    numeric_features: list[str],
    categorical_features: list[str],
) -> pd.DataFrame:
    """
    Enforce feature dtypes expected by the sklearn pipeline.

    Important:
    IsLoyaltyMember may be loaded from CSV as bool.
    The training pipeline treats it as a numeric feature.
    """

    output = dataframe.copy()


    for column in numeric_features:

        if column not in output.columns:
            continue


        if pd.api.types.is_bool_dtype(
            output[column]
        ):

            output[column] = (
                output[column]
                .astype("int64")
            )


        output[column] = (
            pd.to_numeric(
                output[column],
                errors="coerce",
            )
            .astype(float)
        )


    for column in categorical_features:

        if column not in output.columns:
            continue


        output[column] = (
            output[column]
            .astype("string")
            .fillna("Missing")
            .astype(str)
        )


    return output


# =============================================================================
# Load Artifacts
# =============================================================================

try:

    metadata = load_metadata()

    scored = load_scored_customers()

    model = load_model()


except Exception as error:

    st.error(
        "Unable to load the ML scenario-analysis artifacts."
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
# Model Configuration
# =============================================================================

model_features = metadata.get(
    "all_model_features",
    [],
)

numeric_features = metadata.get(
    "numeric_features",
    [],
)

categorical_features = metadata.get(
    "categorical_features",
    [],
)


if not model_features:

    st.error(
        "Model feature metadata is missing."
    )

    st.stop()


missing_features = (
    set(model_features)
    - set(scored.columns)
)


if missing_features:

    st.error(
        "The scored customer artifact is missing "
        "required model features."
    )

    st.code(
        str(
            sorted(
                missing_features
            )
        )
    )

    st.stop()


threshold = float(
    metadata.get(
        "selected_threshold",
        0.50,
    )
)


# =============================================================================
# Historical Snapshot Context
# =============================================================================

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
    f"Classification threshold: {threshold:.2f}. "
    "Scenario predictions use the fitted production pipeline without "
    "retraining the model."
)


# =============================================================================
# Customer Selection
# =============================================================================

st.subheader(
    "Select Customer"
)


customer_ids = (
    scored[
        "CustomerID"
    ]
    .dropna()
    .tolist()
)


selected_customer_id = st.selectbox(
    "Customer ID",
    options=customer_ids,
)


customer = (
    scored.loc[
        scored[
            "CustomerID"
        ]
        == selected_customer_id
    ]
    .iloc[0]
)


# =============================================================================
# Prepare Baseline Features
# =============================================================================

baseline_features = (
    customer[
        model_features
    ]
    .to_frame()
    .T
    .copy()
)


baseline_features = (
    prepare_model_features(
        dataframe=baseline_features,
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )
)


# =============================================================================
# Baseline Prediction
# =============================================================================

try:

    baseline_probability = float(
        model.predict_proba(
            baseline_features[
                model_features
            ]
        )[0, 1]
    )

except Exception as error:

    st.error(
        "Unable to calculate the customer's baseline risk."
    )

    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )

    st.stop()


# =============================================================================
# Current Assessment
# =============================================================================

st.divider()


st.subheader(
    "Current Model Assessment"
)


current_classification = (
    "Predicted Inactive"
    if baseline_probability
    >= threshold
    else "Predicted Active"
)


c1, c2, c3, c4 = (
    st.columns(4)
)


c1.metric(
    "Current Risk",
    format_pct(
        baseline_probability
        * 100
    ),
)


c2.metric(
    "Current Classification",
    current_classification,
)


c3.metric(
    "Risk Band",
    str(
        customer.get(
            "RiskBand",
            "Unknown",
        )
    ),
)


c4.metric(
    "Classification Threshold",
    f"{threshold:.2f}",
)


# =============================================================================
# Current Commercial Context
# =============================================================================

context1, context2, context3, context4 = (
    st.columns(4)
)


context1.metric(
    "Recency",
    (
        f"{safe_int(customer.get('RecencyDays')):,} days"
    ),
)


context2.metric(
    "Lifetime Orders",
    f"{safe_int(customer.get('LifetimeOrders')):,}",
)


context3.metric(
    "Orders Last 180 Days",
    f"{safe_int(customer.get('OrdersLast180Days')):,}",
)


context4.metric(
    "Priority Band",
    str(
        customer.get(
            "PriorityBand",
            "N/A",
        )
    ),
)


# =============================================================================
# Scenario
# =============================================================================

st.divider()


st.subheader(
    "Build Scenario"
)


st.caption(
    "Modify selected customer characteristics. "
    "Features not shown below retain their original historical values."
)


scenario = (
    baseline_features.copy()
)


# =============================================================================
# Purchase Activity Controls
# =============================================================================

st.markdown(
    "#### Purchase Activity"
)


a1, a2, a3, a4 = (
    st.columns(4)
)


recency = a1.number_input(
    "Recency Days",
    min_value=0,
    max_value=2000,
    value=max(
        0,
        safe_int(
            customer.get(
                "RecencyDays"
            )
        ),
    ),
    step=1,
)


days_previous = a2.number_input(
    "Days Since Previous Order",
    min_value=0,
    max_value=2000,
    value=max(
        0,
        safe_int(
            customer.get(
                "DaysSincePreviousOrder"
            )
        ),
    ),
    step=1,
)


orders_30 = a3.number_input(
    "Orders Last 30 Days",
    min_value=0,
    max_value=500,
    value=max(
        0,
        safe_int(
            customer.get(
                "OrdersLast30Days"
            )
        ),
    ),
    step=1,
)


orders_180 = a4.number_input(
    "Orders Last 180 Days",
    min_value=0,
    max_value=2000,
    value=max(
        0,
        safe_int(
            customer.get(
                "OrdersLast180Days"
            )
        ),
    ),
    step=1,
)


scenario[
    "RecencyDays"
] = float(recency)


scenario[
    "DaysSincePreviousOrder"
] = float(
    days_previous
)


scenario[
    "OrdersLast30Days"
] = float(
    orders_30
)


scenario[
    "OrdersLast180Days"
] = float(
    orders_180
)


# =============================================================================
# Commercial Controls
# =============================================================================

st.markdown(
    "#### Commercial Activity"
)


b1, b2, b3, b4 = (
    st.columns(4)
)


lifetime_orders = b1.number_input(
    "Lifetime Orders",
    min_value=1,
    max_value=10000,
    value=max(
        1,
        safe_int(
            customer.get(
                "LifetimeOrders"
            ),
            1,
        ),
    ),
    step=1,
)


revenue_180 = b2.number_input(
    "Revenue Last 180 Days (AED)",
    min_value=0.0,
    max_value=10000000.0,
    value=max(
        0.0,
        safe_float(
            customer.get(
                "RevenueLast180Days"
            )
        ),
    ),
    step=100.0,
)


average_order_value = b3.number_input(
    "Average Order Value (AED)",
    min_value=0.0,
    max_value=1000000.0,
    value=max(
        0.0,
        safe_float(
            customer.get(
                "AverageOrderValue"
            )
        ),
    ),
    step=50.0,
)


discount_share = b4.slider(
    "Discounted Order Share",
    min_value=0.0,
    max_value=1.0,
    value=clamp(
        safe_float(
            customer.get(
                "DiscountedOrderShare"
            )
        ),
        0.0,
        1.0,
    ),
    step=0.01,
)


scenario[
    "LifetimeOrders"
] = float(
    lifetime_orders
)


scenario[
    "RevenueLast180Days"
] = float(
    revenue_180
)


scenario[
    "AverageOrderValue"
] = float(
    average_order_value
)


scenario[
    "DiscountedOrderShare"
] = float(
    discount_share
)


# =============================================================================
# Customer / Channel Controls
# =============================================================================

st.markdown(
    "#### Customer & Channel"
)


d1, d2, d3, d4 = (
    st.columns(4)
)


current_loyalty_value = (
    safe_float(
        customer.get(
            "IsLoyaltyMember"
        )
    )
)


current_loyalty = (
    1
    if current_loyalty_value
    >= 0.5
    else 0
)


loyalty = d1.selectbox(
    "Loyalty Member",
    options=[
        1,
        0,
    ],
    index=(
        0
        if current_loyalty == 1
        else 1
    ),
    format_func=lambda value: (
        "Yes"
        if value == 1
        else "No"
    ),
)


ecommerce_share = d2.slider(
    "E-commerce Order Share",
    min_value=0.0,
    max_value=1.0,
    value=clamp(
        safe_float(
            customer.get(
                "EcommerceOrderShare"
            )
        ),
        0.0,
        1.0,
    ),
    step=0.01,
)


return_rate = d3.slider(
    "Historical Return Rate",
    min_value=0.0,
    max_value=1.0,
    value=clamp(
        safe_float(
            customer.get(
                "HistoricalReturnRate"
            )
        ),
        0.0,
        1.0,
    ),
    step=0.01,
)


delay_rate = d4.slider(
    "Delayed Delivery Rate",
    min_value=0.0,
    max_value=1.0,
    value=clamp(
        safe_float(
            customer.get(
                "HistoricalDelayedDeliveryRate"
            )
        ),
        0.0,
        1.0,
    ),
    step=0.01,
)


scenario[
    "IsLoyaltyMember"
] = float(
    loyalty
)


scenario[
    "EcommerceOrderShare"
] = float(
    ecommerce_share
)


scenario[
    "StoreOrderShare"
] = float(
    1.0
    - ecommerce_share
)


scenario[
    "HistoricalReturnRate"
] = float(
    return_rate
)


scenario[
    "HistoricalDelayedDeliveryRate"
] = float(
    delay_rate
)


# =============================================================================
# Product / Service Controls
# =============================================================================

st.markdown(
    "#### Product & Service Experience"
)


e1, e2, e3, e4 = (
    st.columns(4)
)


category_diversity = e1.number_input(
    "Category Diversity",
    min_value=0,
    max_value=1000,
    value=max(
        0,
        safe_int(
            customer.get(
                "CategoryDiversity"
            )
        ),
    ),
    step=1,
)


department_diversity = e2.number_input(
    "Department Diversity",
    min_value=0,
    max_value=1000,
    value=max(
        0,
        safe_int(
            customer.get(
                "DepartmentDiversity"
            )
        ),
    ),
    step=1,
)


premium_share = e3.slider(
    "Premium Product Share",
    min_value=0.0,
    max_value=1.0,
    value=clamp(
        safe_float(
            customer.get(
                "PremiumProductShare"
            )
        ),
        0.0,
        1.0,
    ),
    step=0.01,
)


delivery_time = e4.number_input(
    "Average Delivery Time (Days)",
    min_value=0.0,
    max_value=365.0,
    value=max(
        0.0,
        safe_float(
            customer.get(
                "AverageDeliveryTimeDays"
            )
        ),
    ),
    step=0.5,
)


scenario[
    "CategoryDiversity"
] = float(
    category_diversity
)


scenario[
    "DepartmentDiversity"
] = float(
    department_diversity
)


scenario[
    "PremiumProductShare"
] = float(
    premium_share
)


scenario[
    "AverageDeliveryTimeDays"
] = float(
    delivery_time
)


# =============================================================================
# Final Type Enforcement
# =============================================================================

scenario = (
    prepare_model_features(
        dataframe=scenario,
        numeric_features=numeric_features,
        categorical_features=categorical_features,
    )
)


# =============================================================================
# Scenario Prediction
# =============================================================================

try:

    scenario_probability = float(
        model.predict_proba(
            scenario[
                model_features
            ]
        )[0, 1]
    )

except Exception as error:

    st.error(
        "Unable to score the What-If scenario."
    )

    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )

    st.stop()


# =============================================================================
# Risk Change
# =============================================================================

risk_change = (
    scenario_probability
    - baseline_probability
)


risk_change_points = (
    risk_change
    * 100
)


baseline_predicted_inactive = (
    baseline_probability
    >= threshold
)


scenario_predicted_inactive = (
    scenario_probability
    >= threshold
)


classification_changed = (
    baseline_predicted_inactive
    != scenario_predicted_inactive
)


# =============================================================================
# Scenario Result
# =============================================================================

st.divider()


st.subheader(
    "Scenario Result"
)


r1, r2, r3, r4 = (
    st.columns(4)
)


r1.metric(
    "Current Risk",
    format_pct(
        baseline_probability
        * 100
    ),
)


r2.metric(
    "Scenario Risk",
    format_pct(
        scenario_probability
        * 100
    ),
    delta=(
        f"{risk_change_points:+.1f} pp"
    ),
    delta_color="inverse",
)


r3.metric(
    "Scenario Classification",
    (
        "Predicted Inactive"
        if scenario_predicted_inactive
        else "Predicted Active"
    ),
)


r4.metric(
    "Classification Changed",
    (
        "Yes"
        if classification_changed
        else "No"
    ),
)


# =============================================================================
# Risk Comparison
# =============================================================================

left, right = (
    st.columns(
        [1.3, 1]
    )
)


with left:

    comparison = pd.DataFrame(
        {
            "Scenario": [
                "Current",
                "What-If",
            ],

            "Risk": [
                baseline_probability
                * 100,

                scenario_probability
                * 100,
            ],
        }
    )


    figure = go.Figure()


    figure.add_trace(
        go.Bar(
            x=comparison[
                "Scenario"
            ],

            y=comparison[
                "Risk"
            ],

            marker_color=[
                ERG_GREEN,
                ERG_GOLD,
            ],

            text=[
                f"{value:.1f}%"
                for value
                in comparison[
                    "Risk"
                ]
            ],

            textposition="outside",
        )
    )


    figure.add_hline(
        y=(
            threshold
            * 100
        ),

        line_dash="dash",

        line_color=ERG_RED,

        annotation_text=(
            f"Threshold "
            f"{threshold:.0%}"
        ),
    )


    figure.update_layout(
        title=(
            "Current vs Scenario Risk"
        ),

        yaxis_title=(
            "Predicted Inactivity Risk (%)"
        ),

        xaxis_title="",

        yaxis=dict(
            range=[
                0,
                100,
            ]
        ),

        showlegend=False,

        plot_bgcolor="#FFFFFF",

        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


with right:

    st.markdown(
        "#### Scenario Interpretation"
    )


    if risk_change_points < -0.05:

        st.success(
            "The hypothetical profile receives a lower "
            "predicted inactivity risk from the model."
        )


    elif risk_change_points > 0.05:

        st.warning(
            "The hypothetical profile receives a higher "
            "predicted inactivity risk from the model."
        )


    else:

        st.info(
            "The hypothetical profile produces little "
            "change in predicted inactivity risk."
        )


    if classification_changed:

        if scenario_predicted_inactive:

            st.warning(
                "The scenario crosses the classification "
                "threshold from Active to Inactive."
            )

        else:

            st.success(
                "The scenario crosses the classification "
                "threshold from Inactive to Active."
            )

    else:

        st.caption(
            "The scenario does not cross the "
            "classification threshold."
        )


# =============================================================================
# Changed Features
# =============================================================================

st.divider()


st.subheader(
    "Scenario Feature Changes"
)


changed_rows = []


for feature in model_features:

    original = (
        baseline_features[
            feature
        ]
        .iloc[0]
    )


    new_value = (
        scenario[
            feature
        ]
        .iloc[0]
    )


    if feature in numeric_features:

        original_numeric = (
            safe_float(
                original
            )
        )

        new_numeric = (
            safe_float(
                new_value
            )
        )


        changed = (
            abs(
                original_numeric
                - new_numeric
            )
            > 1e-9
        )

    else:

        changed = (
            str(original)
            != str(new_value)
        )


    if changed:

        changed_rows.append(
            {
                "Feature":
                    feature,

                "Current Value":
                    original,

                "Scenario Value":
                    new_value,
            }
        )


if changed_rows:

    changed_dataframe = (
        pd.DataFrame(
            changed_rows
        )
    )


    st.dataframe(
        changed_dataframe,
        use_container_width=True,
        hide_index=True,
    )


else:

    st.info(
        "No feature values have been changed from "
        "the selected customer's baseline profile."
    )


# =============================================================================
# Prediction Details
# =============================================================================

st.divider()


st.subheader(
    "Prediction Details"
)


detail1, detail2, detail3 = (
    st.columns(3)
)


detail1.metric(
    "Model",
    metadata.get(
        "model_name",
        "Unknown",
    ),
)


detail2.metric(
    "Model Version",
    metadata.get(
        "model_version",
        "Unknown",
    ),
)


detail3.metric(
    "Prediction Horizon",
    (
        f"{metadata.get('outcome_days', 180)} days"
    ),
)


# =============================================================================
# Methodology
# =============================================================================

st.warning(
    "What-If analysis measures model sensitivity, not causal impact. "
    "The scenario asks how the fitted model scores a hypothetical feature "
    "profile. It does not establish that changing a customer behavior or "
    "business action would cause inactivity risk to change by the displayed "
    "amount."
)


st.caption(
    "Some customer features are logically related. For example, RecencyDays, "
    "recent orders, recent revenue, lifetime activity, and channel shares may "
    "change together in real customer histories. This interface allows selected "
    "features to be adjusted independently for sensitivity analysis, so scenarios "
    "should be interpreted as model experiments rather than reconstructed "
    "customer histories."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Scenario engine: customer_inactivity_pipeline.joblib • "
    f"Model: {metadata.get('model_name', 'Unknown')} • "
    "Predictions represent model sensitivity and predictive association, "
    "not causal effects."
)