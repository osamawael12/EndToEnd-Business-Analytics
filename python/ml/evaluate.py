"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : python/ml/evaluate.py
Purpose : Threshold selection and final Customer Inactivity model evaluation
===============================================================================

Workflow
--------
1. Load the selected model pipeline.
2. Load Validation and Test snapshots.
3. Select threshold using Validation only.
4. Freeze the selected threshold.
5. Evaluate the Test set once.
6. Calculate:
   - Accuracy
   - Precision
   - Recall
   - F1
   - ROC-AUC
   - PR-AUC
   - Brier Score
   - Confusion Matrix
7. Create calibration and threshold analysis.
8. Extract Logistic Regression coefficients.
9. Create customer risk bands.
10. Save test predictions, metrics and updated metadata.

Important
---------
The Test set is never used for threshold selection.
===============================================================================
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from sklearn.calibration import calibration_curve


# =============================================================================
# 1. PATHS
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

ARTIFACT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


VALIDATION_PATH = (
    DATA_DIR
    / "customer_inactivity_validation.csv"
)

TEST_PATH = (
    DATA_DIR
    / "customer_inactivity_test.csv"
)

MODEL_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_pipeline.joblib"
)

METADATA_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_metadata.json"
)


THRESHOLD_ANALYSIS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_threshold_analysis.csv"
)

TEST_METRICS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_test_metrics.json"
)

TEST_PREDICTIONS_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_test_predictions.csv"
)

FEATURE_IMPORTANCE_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_feature_importance.csv"
)

CALIBRATION_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_calibration.csv"
)

RISK_BAND_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_risk_band_summary.csv"
)


# =============================================================================
# 2. CONFIG
# =============================================================================

TARGET_COLUMN = "InactiveTarget"

IDENTIFIER_COLUMNS = [
    "CustomerID",
    "CutoffDate",
    "OutcomeEndDate",
]

THRESHOLD_SELECTION_STRATEGY = (
    "Maximum Validation F1"
)


# =============================================================================
# 3. LOGGING
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),
)

logger = logging.getLogger(__name__)


# =============================================================================
# 4. LOAD ARTIFACTS
# =============================================================================

def load_artifacts():
    """Load trained pipeline and metadata."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_PATH}\n"
            "Run train.py first."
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

    return model, metadata


# =============================================================================
# 5. LOAD DATA
# =============================================================================

def load_dataset(
    path: Path,
    dataset_name: str,
    model_features: list[str],
) -> pd.DataFrame:
    """Load and validate evaluation dataset."""

    if not path.exists():
        raise FileNotFoundError(
            f"{dataset_name} dataset not found: {path}"
        )

    dataframe = pd.read_csv(path)

    required_columns = (
        set(model_features)
        | set(IDENTIFIER_COLUMNS)
        | {TARGET_COLUMN}
    )

    missing_columns = (
        required_columns
        - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            f"{dataset_name} missing columns: "
            f"{sorted(missing_columns)}"
        )

    dataframe[TARGET_COLUMN] = pd.to_numeric(
        dataframe[TARGET_COLUMN],
        errors="raise",
    ).astype(int)

    return dataframe


# =============================================================================
# 6. METRICS
# =============================================================================

def calculate_metrics(
    y_true,
    probabilities,
    threshold: float,
) -> dict:
    """Calculate classification metrics."""

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        predictions,
        labels=[0, 1],
    ).ravel()

    return {
        "threshold": float(threshold),

        "accuracy": float(
            accuracy_score(
                y_true,
                predictions,
            )
        ),

        "precision": float(
            precision_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "recall": float(
            recall_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "f1": float(
            f1_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "roc_auc": float(
            roc_auc_score(
                y_true,
                probabilities,
            )
        ),

        "pr_auc": float(
            average_precision_score(
                y_true,
                probabilities,
            )
        ),

        "brier_score": float(
            brier_score_loss(
                y_true,
                probabilities,
            )
        ),

        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp),
    }


# =============================================================================
# 7. THRESHOLD ANALYSIS
# =============================================================================

def analyze_thresholds(
    y_true,
    probabilities,
) -> pd.DataFrame:
    """
    Evaluate many thresholds using Validation only.

    Threshold range:
        0.05 -> 0.95
    """

    rows = []

    thresholds = np.arange(
        0.05,
        0.951,
        0.01,
    )

    for threshold in thresholds:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_true,
            predictions,
            labels=[0, 1],
        ).ravel()

        precision = precision_score(
            y_true,
            predictions,
            zero_division=0,
        )

        recall = recall_score(
            y_true,
            predictions,
            zero_division=0,
        )

        f1 = f1_score(
            y_true,
            predictions,
            zero_division=0,
        )

        rows.append(
            {
                "Threshold": round(
                    float(threshold),
                    2,
                ),

                "Precision": float(
                    precision
                ),

                "Recall": float(
                    recall
                ),

                "F1": float(
                    f1
                ),

                "TrueNegative": int(tn),
                "FalsePositive": int(fp),
                "FalseNegative": int(fn),
                "TruePositive": int(tp),

                "CustomersFlagged": int(
                    predictions.sum()
                ),

                "FlaggedCustomerPct": float(
                    predictions.mean()
                ),
            }
        )

    return pd.DataFrame(rows)


def select_threshold(
    threshold_analysis: pd.DataFrame,
) -> float:
    """
    Select threshold that maximizes Validation F1.

    Tie-breakers:
    1. Higher Recall
    2. Higher Precision
    3. Higher threshold
    """

    ranked = (
        threshold_analysis
        .sort_values(
            by=[
                "F1",
                "Recall",
                "Precision",
                "Threshold",
            ],
            ascending=[
                False,
                False,
                False,
                False,
            ],
        )
        .reset_index(drop=True)
    )

    return float(
        ranked.loc[
            0,
            "Threshold",
        ]
    )


# =============================================================================
# 8. CALIBRATION
# =============================================================================

def build_calibration_table(
    y_true,
    probabilities,
) -> pd.DataFrame:
    """Build calibration-curve data."""

    observed_rate, predicted_rate = (
        calibration_curve(
            y_true,
            probabilities,
            n_bins=10,
            strategy="quantile",
        )
    )

    return pd.DataFrame(
        {
            "MeanPredictedRisk": (
                predicted_rate
            ),

            "ObservedInactiveRate": (
                observed_rate
            ),
        }
    )


# =============================================================================
# 9. LOGISTIC REGRESSION INTERPRETATION
# =============================================================================

def extract_feature_importance(
    model_pipeline,
) -> pd.DataFrame:
    """
    Extract Logistic Regression coefficients.

    Positive coefficient:
        Higher transformed feature value is associated with higher
        predicted inactivity risk.

    Negative coefficient:
        Associated with lower predicted inactivity risk.

    These are predictive associations, not causal effects.
    """

    preprocessor = (
        model_pipeline
        .named_steps["preprocessor"]
    )

    estimator = (
        model_pipeline
        .named_steps["model"]
    )

    feature_names = (
        preprocessor
        .get_feature_names_out()
    )

    if not hasattr(
        estimator,
        "coef_",
    ):
        logger.warning(
            "Selected model has no coef_; "
            "feature coefficient extraction skipped."
        )

        return pd.DataFrame()


    coefficients = (
        estimator.coef_[0]
    )


    importance = pd.DataFrame(
        {
            "Feature": feature_names,
            "Coefficient": coefficients,
        }
    )


    importance[
        "AbsoluteCoefficient"
    ] = (
        importance[
            "Coefficient"
        ].abs()
    )


    importance[
        "Direction"
    ] = np.where(
        importance["Coefficient"] > 0,
        "Higher Inactivity Risk",
        "Lower Inactivity Risk",
    )


    importance = (
        importance
        .sort_values(
            "AbsoluteCoefficient",
            ascending=False,
        )
        .reset_index(drop=True)
    )

    return importance


# =============================================================================
# 10. RISK BANDS
# =============================================================================

def assign_risk_bands(
    probabilities: pd.Series,
) -> pd.Series:
    """
    Create relative risk bands based on TEST risk ranking.

    Top 20% risk:
        High Risk

    Next 30%:
        Medium Risk

    Bottom 50%:
        Low Risk

    These are prioritization bands, not causal or clinical thresholds.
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
# 11. RISK BAND SUMMARY
# =============================================================================

def build_risk_band_summary(
    predictions: pd.DataFrame,
) -> pd.DataFrame:
    """Summarize predicted and observed risk by band."""

    summary = (
        predictions
        .groupby(
            "RiskBand",
            observed=True,
        )
        .agg(
            Customers=(
                "CustomerID",
                "count",
            ),

            AveragePredictedRisk=(
                "InactivityRiskProbability",
                "mean",
            ),

            ObservedInactiveRate=(
                "InactiveTarget",
                "mean",
            ),

            ActualInactiveCustomers=(
                "InactiveTarget",
                "sum",
            ),
        )
        .reset_index()
    )


    risk_order = {
        "High Risk": 1,
        "Medium Risk": 2,
        "Low Risk": 3,
    }


    summary[
        "RiskOrder"
    ] = (
        summary[
            "RiskBand"
        ]
        .map(risk_order)
    )


    summary = (
        summary
        .sort_values(
            "RiskOrder"
        )
        .drop(
            columns=[
                "RiskOrder"
            ]
        )
        .reset_index(drop=True)
    )


    return summary


# =============================================================================
# 12. UPDATE METADATA
# =============================================================================

def update_metadata(
    metadata: dict,
    threshold: float,
    test_metrics: dict,
) -> None:
    """Store final threshold and test performance."""

    metadata[
        "selected_threshold"
    ] = float(threshold)

    metadata[
        "threshold_selection_strategy"
    ] = THRESHOLD_SELECTION_STRATEGY

    metadata[
        "final_test_metrics"
    ] = test_metrics

    metadata[
        "test_evaluated"
    ] = True


    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
        )


# =============================================================================
# 13. MAIN
# =============================================================================

def main() -> None:

    # -------------------------------------------------------------------------
    # Load model + metadata
    # -------------------------------------------------------------------------

    model, metadata = (
        load_artifacts()
    )


    model_features = metadata[
        "all_model_features"
    ]


    logger.info(
        "Loaded model: %s",
        metadata["model_name"],
    )

    logger.info(
        "Model version: %s",
        metadata["model_version"],
    )


    # -------------------------------------------------------------------------
    # Load datasets
    # -------------------------------------------------------------------------

    validation = load_dataset(
        VALIDATION_PATH,
        "Validation",
        model_features,
    )

    test = load_dataset(
        TEST_PATH,
        "Test",
        model_features,
    )


    # -------------------------------------------------------------------------
    # Validation probabilities
    # -------------------------------------------------------------------------

    X_validation = validation[
        model_features
    ]

    y_validation = validation[
        TARGET_COLUMN
    ]


    validation_probabilities = (
        model.predict_proba(
            X_validation
        )[:, 1]
    )


    # -------------------------------------------------------------------------
    # Select threshold on VALIDATION ONLY
    # -------------------------------------------------------------------------

    threshold_analysis = (
        analyze_thresholds(
            y_true=y_validation,
            probabilities=validation_probabilities,
        )
    )


    threshold_analysis.to_csv(
        THRESHOLD_ANALYSIS_PATH,
        index=False,
    )


    selected_threshold = (
        select_threshold(
            threshold_analysis
        )
    )


    validation_metrics = (
        calculate_metrics(
            y_true=y_validation,
            probabilities=validation_probabilities,
            threshold=selected_threshold,
        )
    )


    logger.info(
        "Selected threshold using Validation F1: %.2f",
        selected_threshold,
    )


    # -------------------------------------------------------------------------
    # NOW OPEN TEST
    # -------------------------------------------------------------------------

    X_test = test[
        model_features
    ]

    y_test = test[
        TARGET_COLUMN
    ]


    test_probabilities = (
        model.predict_proba(
            X_test
        )[:, 1]
    )


    test_metrics = (
        calculate_metrics(
            y_true=y_test,
            probabilities=test_probabilities,
            threshold=selected_threshold,
        )
    )


    test_predictions_binary = (
        test_probabilities
        >= selected_threshold
    ).astype(int)


    # -------------------------------------------------------------------------
    # Test prediction dataset
    # -------------------------------------------------------------------------

    predictions = pd.DataFrame(
        {
            "CustomerID": (
                test["CustomerID"]
            ),

            "CutoffDate": (
                test["CutoffDate"]
            ),

            "OutcomeEndDate": (
                test["OutcomeEndDate"]
            ),

            "InactiveTarget": (
                y_test
            ),

            "InactivityRiskProbability": (
                test_probabilities
            ),

            "PredictedInactive": (
                test_predictions_binary
            ),
        }
    )


    predictions[
        "RiskBand"
    ] = assign_risk_bands(
        predictions[
            "InactivityRiskProbability"
        ]
    )


    predictions[
        "PredictionCorrect"
    ] = (
        predictions[
            "InactiveTarget"
        ]
        ==
        predictions[
            "PredictedInactive"
        ]
    ).astype(int)


    predictions[
        "ErrorType"
    ] = np.select(
        [
            (
                predictions[
                    "InactiveTarget"
                ] == 1
            )
            &
            (
                predictions[
                    "PredictedInactive"
                ] == 1
            ),

            (
                predictions[
                    "InactiveTarget"
                ] == 0
            )
            &
            (
                predictions[
                    "PredictedInactive"
                ] == 0
            ),

            (
                predictions[
                    "InactiveTarget"
                ] == 0
            )
            &
            (
                predictions[
                    "PredictedInactive"
                ] == 1
            ),

            (
                predictions[
                    "InactiveTarget"
                ] == 1
            )
            &
            (
                predictions[
                    "PredictedInactive"
                ] == 0
            ),
        ],

        [
            "True Positive",
            "True Negative",
            "False Positive",
            "False Negative",
        ],

        default="Unknown",
    )


    predictions.to_csv(
        TEST_PREDICTIONS_PATH,
        index=False,
    )


    # -------------------------------------------------------------------------
    # Calibration
    # -------------------------------------------------------------------------

    calibration = (
        build_calibration_table(
            y_true=y_test,
            probabilities=test_probabilities,
        )
    )


    calibration.to_csv(
        CALIBRATION_PATH,
        index=False,
    )


    # -------------------------------------------------------------------------
    # Feature coefficients
    # -------------------------------------------------------------------------

    feature_importance = (
        extract_feature_importance(
            model
        )
    )


    if not feature_importance.empty:

        feature_importance.to_csv(
            FEATURE_IMPORTANCE_PATH,
            index=False,
        )


    # -------------------------------------------------------------------------
    # Risk bands
    # -------------------------------------------------------------------------

    risk_band_summary = (
        build_risk_band_summary(
            predictions
        )
    )


    risk_band_summary.to_csv(
        RISK_BAND_PATH,
        index=False,
    )


    # -------------------------------------------------------------------------
    # Save metrics
    # -------------------------------------------------------------------------

    output_metrics = {
        "model_version": (
            metadata[
                "model_version"
            ]
        ),

        "model_name": (
            metadata[
                "model_name"
            ]
        ),

        "threshold_selection_strategy": (
            THRESHOLD_SELECTION_STRATEGY
        ),

        "selected_threshold": (
            selected_threshold
        ),

        "validation_metrics_at_selected_threshold": (
            validation_metrics
        ),

        "test_metrics": (
            test_metrics
        ),

        "test_positive_rate": float(
            y_test.mean()
        ),
    }


    with open(
        TEST_METRICS_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            output_metrics,
            file,
            indent=4,
        )


    update_metadata(
        metadata=metadata,
        threshold=selected_threshold,
        test_metrics=test_metrics,
    )


    # -------------------------------------------------------------------------
    # Print final evaluation
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 90)
    print("CUSTOMER INACTIVITY MODEL - FINAL EVALUATION")
    print("=" * 90)

    print(
        f"Model                  : "
        f"{metadata['model_name']}"
    )

    print(
        f"Model Version          : "
        f"{metadata['model_version']}"
    )

    print(
        f"Selected Threshold     : "
        f"{selected_threshold:.2f}"
    )

    print(
        f"Threshold Strategy     : "
        f"{THRESHOLD_SELECTION_STRATEGY}"
    )


    print("\nVALIDATION AT SELECTED THRESHOLD")
    print("-" * 90)

    print(
        f"Precision              : "
        f"{validation_metrics['precision']:.4f}"
    )

    print(
        f"Recall                 : "
        f"{validation_metrics['recall']:.4f}"
    )

    print(
        f"F1                     : "
        f"{validation_metrics['f1']:.4f}"
    )


    print("\nFINAL TEST PERFORMANCE")
    print("-" * 90)

    print(
        f"Accuracy               : "
        f"{test_metrics['accuracy']:.4f}"
    )

    print(
        f"Precision              : "
        f"{test_metrics['precision']:.4f}"
    )

    print(
        f"Recall                 : "
        f"{test_metrics['recall']:.4f}"
    )

    print(
        f"F1                     : "
        f"{test_metrics['f1']:.4f}"
    )

    print(
        f"ROC-AUC                : "
        f"{test_metrics['roc_auc']:.4f}"
    )

    print(
        f"PR-AUC                 : "
        f"{test_metrics['pr_auc']:.4f}"
    )

    print(
        f"Brier Score            : "
        f"{test_metrics['brier_score']:.4f}"
    )


    print("\nCONFUSION MATRIX")
    print("-" * 90)

    print(
        f"True Negative          : "
        f"{test_metrics['true_negative']:,}"
    )

    print(
        f"False Positive         : "
        f"{test_metrics['false_positive']:,}"
    )

    print(
        f"False Negative         : "
        f"{test_metrics['false_negative']:,}"
    )

    print(
        f"True Positive          : "
        f"{test_metrics['true_positive']:,}"
    )


    print("\nRISK BAND SUMMARY")
    print("-" * 90)

    print(
        risk_band_summary.to_string(
            index=False,
            float_format=lambda value: (
                f"{value:.4f}"
            ),
        )
    )


    if not feature_importance.empty:

        print("\nTOP 15 PREDICTIVE FEATURES")
        print("-" * 90)

        print(
            feature_importance
            .head(15)
            .to_string(
                index=False,
                float_format=lambda value: (
                    f"{value:.4f}"
                ),
            )
        )


    print("\nARTIFACTS")
    print("-" * 90)

    print(
        f"Test Metrics           : "
        f"{TEST_METRICS_PATH}"
    )

    print(
        f"Test Predictions       : "
        f"{TEST_PREDICTIONS_PATH}"
    )

    print(
        f"Threshold Analysis     : "
        f"{THRESHOLD_ANALYSIS_PATH}"
    )

    print(
        f"Calibration            : "
        f"{CALIBRATION_PATH}"
    )

    print(
        f"Feature Importance     : "
        f"{FEATURE_IMPORTANCE_PATH}"
    )

    print(
        f"Risk Band Summary      : "
        f"{RISK_BAND_PATH}"
    )

    print("=" * 90)


if __name__ == "__main__":
    main()