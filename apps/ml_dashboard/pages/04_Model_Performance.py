"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : ML Analytics Dashboard
Page        : 04 Model Performance
===============================================================================
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from apps.ml_dashboard.components.data import (
    load_calibration,
    load_feature_importance,
    load_metadata,
    load_model_comparison,
    load_test_metrics,
    load_threshold_analysis,
)

from apps.sql_dashboard.components.formatting import (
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
    page_title="ERG | Model Performance",
    page_icon="📊",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Model Performance",
    subtitle=(
        "Validation, final temporal test performance, threshold analysis, "
        "calibration, and model interpretation."
    ),
    section="EMIRATES RETAIL GROUP • ML MODEL GOVERNANCE",
)


# =============================================================================
# Load Artifacts
# =============================================================================

try:

    metadata = load_metadata()
    metrics_artifact = load_test_metrics()
    comparison = load_model_comparison()
    thresholds = load_threshold_analysis()
    calibration = load_calibration()
    importance = load_feature_importance()

except Exception as error:

    st.error(
        "Unable to load model evaluation artifacts."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


test_metrics = metrics_artifact[
    "test_metrics"
]

validation_metrics = metrics_artifact[
    "validation_metrics_at_selected_threshold"
]

selected_threshold = float(
    metrics_artifact[
        "selected_threshold"
    ]
)


# =============================================================================
# Evaluation Context
# =============================================================================

st.info(
    f"Model: {metadata.get('model_name', 'Unknown')} • "
    f"Version: {metadata.get('model_version', 'Unknown')} • "
    f"Train cutoff: {metadata.get('train_cutoff', 'Unknown')} • "
    f"Validation cutoff: {metadata.get('validation_cutoff', 'Unknown')} • "
    f"Test cutoff: {metadata.get('test_cutoff', 'Unknown')}. "
    "Model selection and threshold tuning were completed before the "
    "final test evaluation."
)


# =============================================================================
# Test Performance KPIs
# =============================================================================

st.subheader(
    "Final Test Performance"
)


k1, k2, k3, k4 = st.columns(4)


k1.metric(
    "ROC-AUC",
    f"{test_metrics['roc_auc']:.3f}",
)


k2.metric(
    "PR-AUC",
    f"{test_metrics['pr_auc']:.3f}",
)


k3.metric(
    "Recall",
    format_pct(
        test_metrics["recall"]
        * 100
    ),
)


k4.metric(
    "Precision",
    format_pct(
        test_metrics["precision"]
        * 100
    ),
)


k5, k6, k7, k8 = st.columns(4)


k5.metric(
    "F1 Score",
    f"{test_metrics['f1']:.3f}",
)


k6.metric(
    "Accuracy",
    format_pct(
        test_metrics["accuracy"]
        * 100
    ),
)


k7.metric(
    "Brier Score",
    f"{test_metrics['brier_score']:.3f}",
)


k8.metric(
    "Selected Threshold",
    f"{selected_threshold:.2f}",
)


# =============================================================================
# Validation vs Test
# =============================================================================

st.divider()

st.subheader(
    "Validation vs Final Test"
)


metric_names = [
    ("Precision", "precision"),
    ("Recall", "recall"),
    ("F1", "f1"),
    ("ROC-AUC", "roc_auc"),
    ("PR-AUC", "pr_auc"),
]


performance_rows = []


for label, key in metric_names:

    performance_rows.append(
        {
            "Metric": label,
            "Dataset": "Validation",
            "Score":
                validation_metrics[key],
        }
    )

    performance_rows.append(
        {
            "Metric": label,
            "Dataset": "Test",
            "Score":
                test_metrics[key],
        }
    )


performance_df = pd.DataFrame(
    performance_rows
)


figure = px.bar(
    performance_df,
    x="Metric",
    y="Score",
    color="Dataset",
    barmode="group",
    text_auto=".2f",
    title=(
        "Validation vs Test Metrics"
    ),
    color_discrete_map={
        "Validation": ERG_GOLD,
        "Test": ERG_GREEN,
    },
)


figure.update_layout(
    yaxis=dict(
        range=[0, 1]
    ),
    yaxis_title="Score",
    xaxis_title="",
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
)


st.plotly_chart(
    figure,
    use_container_width=True,
)


# =============================================================================
# Confusion Matrix
# =============================================================================

st.divider()

st.subheader(
    "Final Test Confusion Matrix"
)


tn = int(
    test_metrics[
        "true_negative"
    ]
)

fp = int(
    test_metrics[
        "false_positive"
    ]
)

fn = int(
    test_metrics[
        "false_negative"
    ]
)

tp = int(
    test_metrics[
        "true_positive"
    ]
)


left, right = st.columns(
    [1.2, 1]
)


with left:

    matrix = [
        [tn, fp],
        [fn, tp],
    ]


    figure = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=[
                "Predicted Active",
                "Predicted Inactive",
            ],
            y=[
                "Actual Active",
                "Actual Inactive",
            ],
            text=[
                [
                    f"{tn:,}",
                    f"{fp:,}",
                ],
                [
                    f"{fn:,}",
                    f"{tp:,}",
                ],
            ],
            texttemplate="%{text}",
            colorscale=[
                [0.0, "#F7F8FA"],
                [1.0, ERG_GREEN],
            ],
            showscale=False,
        )
    )


    figure.update_layout(
        title=(
            "Confusion Matrix"
        ),
        xaxis_title="Prediction",
        yaxis_title="Actual",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


with right:

    cm1, cm2 = st.columns(2)


    cm1.metric(
        "True Positives",
        format_count(tp),
    )


    cm2.metric(
        "True Negatives",
        format_count(tn),
    )


    cm3, cm4 = st.columns(2)


    cm3.metric(
        "False Positives",
        format_count(fp),
    )


    cm4.metric(
        "False Negatives",
        format_count(fn),
    )


    st.info(
        f"The model identified {test_metrics['recall']:.1%} "
        "of customers who actually became inactive. "
        f"Among customers flagged as inactive, "
        f"{test_metrics['precision']:.1%} actually became inactive."
    )


# =============================================================================
# Model Comparison
# =============================================================================

st.divider()

st.subheader(
    "Validation Model Comparison"
)


if not comparison.empty:

    model_metric = st.selectbox(
        "Comparison metric",
        options=[
            "PR_AUC",
            "ROC_AUC",
            "F1",
            "Recall",
            "Precision",
            "Accuracy",
        ],
        index=0,
    )


    comparison_chart = (
        comparison
        .sort_values(
            model_metric,
            ascending=True,
        )
    )


    colors = [
        (
            ERG_GREEN
            if model
            == metadata.get(
                "model_name"
            )
            else ERG_GOLD
        )
        for model
        in comparison_chart[
            "Model"
        ]
    ]


    figure = go.Figure(
        go.Bar(
            x=comparison_chart[
                model_metric
            ],
            y=comparison_chart[
                "Model"
            ],
            orientation="h",
            marker_color=colors,
            text=(
                comparison_chart[
                    model_metric
                ]
                .map(
                    lambda value:
                        f"{value:.3f}"
                )
            ),
            textposition="outside",
        )
    )


    figure.update_layout(
        title=(
            f"Validation {model_metric}"
        ),
        xaxis_title=model_metric,
        yaxis_title="",
        xaxis=dict(
            range=[0, 1]
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# Threshold Analysis
# =============================================================================

st.divider()

st.subheader(
    "Threshold Selection"
)


st.caption(
    "The classification threshold was selected using the validation "
    "dataset only. The final test dataset was not used for threshold tuning."
)


if not thresholds.empty:

    figure = go.Figure()


    figure.add_trace(
        go.Scatter(
            x=thresholds[
                "Threshold"
            ],
            y=thresholds[
                "Precision"
            ],
            mode="lines",
            name="Precision",
            line=dict(
                color=ERG_GOLD,
                width=3,
            ),
        )
    )


    figure.add_trace(
        go.Scatter(
            x=thresholds[
                "Threshold"
            ],
            y=thresholds[
                "Recall"
            ],
            mode="lines",
            name="Recall",
            line=dict(
                color=ERG_RED,
                width=3,
            ),
        )
    )


    figure.add_trace(
        go.Scatter(
            x=thresholds[
                "Threshold"
            ],
            y=thresholds[
                "F1"
            ],
            mode="lines",
            name="F1",
            line=dict(
                color=ERG_GREEN,
                width=3,
            ),
        )
    )


    figure.add_vline(
        x=selected_threshold,
        line_dash="dash",
        line_color="#344054",
        annotation_text=(
            f"Selected = "
            f"{selected_threshold:.2f}"
        ),
    )


    figure.update_layout(
        title=(
            "Validation Threshold Trade-Off"
        ),
        xaxis_title=(
            "Classification Threshold"
        ),
        yaxis_title="Metric",
        yaxis=dict(
            range=[0, 1]
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    selected_row = (
        thresholds.iloc[
            (
                thresholds[
                    "Threshold"
                ]
                - selected_threshold
            )
            .abs()
            .argsort()[:1]
        ]
    )


    if not selected_row.empty:

        row = selected_row.iloc[0]


        t1, t2, t3, t4 = (
            st.columns(4)
        )


        t1.metric(
            "Validation F1",
            f"{row['F1']:.3f}",
        )


        t2.metric(
            "Validation Recall",
            format_pct(
                row["Recall"]
                * 100
            ),
        )


        t3.metric(
            "Validation Precision",
            format_pct(
                row["Precision"]
                * 100
            ),
        )


        t4.metric(
            "Customers Flagged",
            format_count(
                row[
                    "CustomersFlagged"
                ]
            ),
        )


# =============================================================================
# Calibration
# =============================================================================

st.divider()

st.subheader(
    "Probability Calibration"
)


if not calibration.empty:

    figure = go.Figure()


    figure.add_trace(
        go.Scatter(
            x=[
                0,
                1,
            ],
            y=[
                0,
                1,
            ],
            mode="lines",
            name="Perfect Calibration",
            line=dict(
                dash="dash",
                color="#98A2B3",
            ),
        )
    )


    figure.add_trace(
        go.Scatter(
            x=calibration[
                "MeanPredictedRisk"
            ],
            y=calibration[
                "ObservedInactiveRate"
            ],
            mode="lines+markers",
            name="Model",
            line=dict(
                color=ERG_GREEN,
                width=3,
            ),
            marker=dict(
                size=9,
            ),
        )
    )


    figure.update_layout(
        title=(
            "Predicted vs Observed Risk"
        ),
        xaxis_title=(
            "Mean Predicted Inactivity Risk"
        ),
        yaxis_title=(
            "Observed Inactivity Rate"
        ),
        xaxis=dict(
            range=[0, 1]
        ),
        yaxis=dict(
            range=[0, 1]
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    st.caption(
        "Points closer to the diagonal indicate closer agreement between "
        "predicted probabilities and observed inactivity rates."
    )


# =============================================================================
# Feature Importance
# =============================================================================

st.divider()

st.subheader(
    "Model Interpretation"
)


if importance.empty:

    st.info(
        "Feature coefficients are not available "
        "for the selected model."
    )

else:

    top_n = st.slider(
        "Number of features",
        min_value=5,
        max_value=min(
            30,
            len(importance),
        ),
        value=min(
            15,
            len(importance),
        ),
    )


    top_features = (
        importance
        .head(top_n)
        .sort_values(
            "Coefficient"
        )
        .copy()
    )


    top_features[
        "Color"
    ] = top_features[
        "Coefficient"
    ].apply(
        lambda value: (
            ERG_RED
            if value > 0
            else ERG_GREEN
        )
    )


    figure = go.Figure(
        go.Bar(
            x=top_features[
                "Coefficient"
            ],
            y=top_features[
                "Feature"
            ],
            orientation="h",
            marker_color=top_features[
                "Color"
            ],
        )
    )


    figure.add_vline(
        x=0,
        line_color="#667085",
    )


    figure.update_layout(
        title=(
            "Largest Logistic Regression Coefficients"
        ),
        xaxis_title=(
            "Standardized Model Coefficient"
        ),
        yaxis_title="",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        height=max(
            450,
            top_n * 34,
        ),
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    positive, negative = (
        st.columns(2)
    )


    with positive:

        st.markdown(
            "#### Associated with Higher Predicted Risk"
        )


        positive_features = (
            importance[
                importance[
                    "Coefficient"
                ] > 0
            ]
            .head(10)
        )


        st.dataframe(
            positive_features[
                [
                    "Feature",
                    "Coefficient",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )


    with negative:

        st.markdown(
            "#### Associated with Lower Predicted Risk"
        )


        negative_features = (
            importance[
                importance[
                    "Coefficient"
                ] < 0
            ]
            .sort_values(
                "Coefficient"
            )
            .head(10)
        )


        st.dataframe(
            negative_features[
                [
                    "Feature",
                    "Coefficient",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )


    st.warning(
        "Logistic Regression coefficients describe predictive "
        "associations after preprocessing. They should not be interpreted "
        "as causal effects of customer behavior."
    )


# =============================================================================
# Temporal Design
# =============================================================================

st.divider()

st.subheader(
    "Temporal Evaluation Design"
)


d1, d2, d3 = st.columns(3)


d1.metric(
    "Training Snapshot",
    metadata.get(
        "train_cutoff",
        "Unknown",
    ),
    help=(
        f"{metadata.get('train_rows', 0):,} customers"
    ),
)


d2.metric(
    "Validation Snapshot",
    metadata.get(
        "validation_cutoff",
        "Unknown",
    ),
    help=(
        f"{metadata.get('validation_rows', 0):,} customers"
    ),
)


d3.metric(
    "Final Test Snapshot",
    metadata.get(
        "test_cutoff",
        "Unknown",
    ),
    help=(
        f"{metadata.get('test_rows', 0):,} customers"
    ),
)


st.info(
    "Model candidates were trained on the training snapshot and selected "
    "using Validation PR-AUC. The 0.40 classification threshold was then "
    "selected using validation F1. The later temporal test snapshot was "
    "used for the final reported performance."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Sources: model comparison, threshold analysis, calibration, "
    "feature coefficients, and final test artifacts • "
    f"Model: {metadata.get('model_name', 'Unknown')}."
)