"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : python/ml/predict.py
Purpose : Customer Inactivity Risk Scoring
===============================================================================

Loads:
- Approved preprocessing + model pipeline
- Model metadata
- Selected business threshold

Outputs:
- Inactivity risk probability
- Predicted inactivity flag
- Risk rank
- Risk band
- Customer value
- Risk x Value priority score

Important:
Predictions indicate predictive association, not guaranteed future behavior.
===============================================================================
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


# =============================================================================
# Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
)

ARTIFACT_DIR = (
    PROJECT_ROOT
    / "models"
    / "artifacts"
)

MODEL_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_pipeline.joblib"
)

METADATA_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_metadata.json"
)

DEFAULT_INPUT_PATH = (
    DATA_DIR
    / "customer_inactivity_test.csv"
)

OUTPUT_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_scored_customers.csv"
)


# =============================================================================
# Load Model
# =============================================================================

def load_model():
    """Load approved model and metadata."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Metadata not found: {METADATA_PATH}"
        )

    model = joblib.load(
        MODEL_PATH
    )

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        metadata = json.load(file)

    threshold = metadata.get(
        "selected_threshold"
    )

    if threshold is None:
        raise ValueError(
            "No selected threshold found in metadata. "
            "Run evaluate.py first."
        )

    return (
        model,
        metadata,
        float(threshold),
    )


# =============================================================================
# Risk Bands
# =============================================================================

def assign_risk_bands(
    probabilities: pd.Series,
) -> pd.Series:
    """
    Relative portfolio risk bands.

    Top 20%    -> High Risk
    Next 30%   -> Medium Risk
    Bottom 50% -> Low Risk

    These are prioritization bands rather than causal thresholds.
    """

    percentile_rank = probabilities.rank(
        pct=True,
        method="average",
    )

    return pd.Series(
        np.select(
            [
                percentile_rank > 0.80,
                percentile_rank > 0.50,
            ],
            [
                "High Risk",
                "Medium Risk",
            ],
            default="Low Risk",
        ),
        index=probabilities.index,
    )


# =============================================================================
# Priority Bands
# =============================================================================

def assign_priority_band(
    priority_percentile: pd.Series,
) -> pd.Series:
    """CRM prioritization based on risk x value."""

    return pd.Series(
        np.select(
            [
                priority_percentile > 0.90,
                priority_percentile > 0.70,
            ],
            [
                "Critical Priority",
                "High Priority",
            ],
            default="Standard Priority",
        ),
        index=priority_percentile.index,
    )


# =============================================================================
# Score Customers
# =============================================================================

def score_customers(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Score a temporally valid customer feature dataset."""

    (
        model,
        metadata,
        threshold,
    ) = load_model()

    model_features = metadata[
        "all_model_features"
    ]

    missing_features = (
        set(model_features)
        - set(dataframe.columns)
    )

    if missing_features:
        raise ValueError(
            "Input data is missing model features: "
            f"{sorted(missing_features)}"
        )

    features = dataframe[
        model_features
    ].copy()

    probabilities = (
        model.predict_proba(
            features
        )[:, 1]
    )

    output = dataframe.copy()

    output[
        "InactivityRiskProbability"
    ] = probabilities

    output[
        "PredictedInactive"
    ] = (
        probabilities >= threshold
    ).astype(int)

    output[
        "SelectedThreshold"
    ] = threshold

    output[
        "RiskPercentile"
    ] = (
        pd.Series(
            probabilities,
            index=output.index,
        )
        .rank(
            pct=True,
            method="average",
        )
    )

    output[
        "RiskBand"
    ] = assign_risk_bands(
        output[
            "InactivityRiskProbability"
        ]
    )

    # -------------------------------------------------------------------------
    # Economic value
    # -------------------------------------------------------------------------

    if "LifetimeRevenue" in output.columns:

        max_value = (
            output[
                "LifetimeRevenue"
            ]
            .max()
        )

        if max_value > 0:

            output[
                "CustomerValueScore"
            ] = (
                output[
                    "LifetimeRevenue"
                ]
                / max_value
            )

        else:

            output[
                "CustomerValueScore"
            ] = 0.0

    else:

        output[
            "CustomerValueScore"
        ] = 1.0

    # -------------------------------------------------------------------------
    # Risk × Value prioritization
    # -------------------------------------------------------------------------

    output[
        "PriorityScore"
    ] = (
        output[
            "InactivityRiskProbability"
        ]
        *
        output[
            "CustomerValueScore"
        ]
    )

    output[
        "PriorityPercentile"
    ] = (
        output[
            "PriorityScore"
        ]
        .rank(
            pct=True,
            method="average",
        )
    )

    output[
        "PriorityBand"
    ] = assign_priority_band(
        output[
            "PriorityPercentile"
        ]
    )

    output[
        "ModelVersion"
    ] = metadata[
        "model_version"
    ]

    output[
        "ModelName"
    ] = metadata[
        "model_name"
    ]

    return output


# =============================================================================
# Main
# =============================================================================

def main() -> None:
    """Batch scoring example."""

    if not DEFAULT_INPUT_PATH.exists():

        raise FileNotFoundError(
            f"Input file not found: "
            f"{DEFAULT_INPUT_PATH}"
        )

    dataframe = pd.read_csv(
        DEFAULT_INPUT_PATH
    )

    scored = score_customers(
        dataframe
    )

    scored = scored.sort_values(
        by=[
            "PriorityScore",
            "InactivityRiskProbability",
        ],
        ascending=False,
    )

    scored.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    (
        model,
        metadata,
        threshold,
    ) = load_model()

    print("\n")
    print("=" * 90)
    print("CUSTOMER INACTIVITY SCORING")
    print("=" * 90)

    print(
        f"Model Version       : "
        f"{metadata['model_version']}"
    )

    print(
        f"Model               : "
        f"{metadata['model_name']}"
    )

    print(
        f"Threshold           : "
        f"{threshold:.2f}"
    )

    print(
        f"Customers Scored    : "
        f"{len(scored):,}"
    )

    print(
        f"Predicted Inactive  : "
        f"{scored['PredictedInactive'].sum():,}"
    )

    print(
        f"Average Risk        : "
        f"{scored['InactivityRiskProbability'].mean():.2%}"
    )


    print("\nRISK BAND DISTRIBUTION")
    print("-" * 90)

    risk_summary = (
        scored[
            "RiskBand"
        ]
        .value_counts()
        .reindex(
            [
                "High Risk",
                "Medium Risk",
                "Low Risk",
            ]
        )
    )

    print(
        risk_summary.to_string()
    )


    print("\nTOP 20 CRM PRIORITIES")
    print("-" * 90)

    display_columns = [
        "CustomerID",
        "InactivityRiskProbability",
        "RiskBand",
        "LifetimeRevenue",
        "PriorityScore",
        "PriorityBand",
    ]

    available_columns = [
        column
        for column in display_columns
        if column in scored.columns
    ]

    print(
        scored[
            available_columns
        ]
        .head(20)
        .to_string(
            index=False,
            float_format=lambda value: (
                f"{value:.4f}"
            ),
        )
    )


    print("\nOutput:")
    print(OUTPUT_PATH)

    print("=" * 90)


if __name__ == "__main__":
    main()