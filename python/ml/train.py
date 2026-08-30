"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : python/ml/train.py
Purpose : Train and select the Customer Inactivity Risk model
===============================================================================

Temporal Design
---------------
Train Cutoff:
    2024-06-30

Validation Cutoff:
    2024-12-31

Test Cutoff:
    2025-06-30

Outcome Window:
    180 days

Target
------
InactiveTarget = 1
    Customer makes no completed purchase during the future 180-day window.

InactiveTarget = 0
    Customer makes at least one completed purchase during the future window.

Model Selection
---------------
Models are selected using Validation PR-AUC.

The Test dataset is loaded only for metadata / structural validation.
It is NOT used for model selection or reported performance in this script.
===============================================================================
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    OneHotEncoder,
    StandardScaler,
)
from sklearn.tree import DecisionTreeClassifier


# =============================================================================
# 1. PROJECT PATHS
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


TRAIN_PATH = (
    DATA_DIR
    / "customer_inactivity_train.csv"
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

COMPARISON_PATH = (
    ARTIFACT_DIR
    / "customer_inactivity_model_comparison.csv"
)


# =============================================================================
# 2. LOGGING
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
# 3. REPRODUCIBILITY / MODEL CONFIGURATION
# =============================================================================

RANDOM_STATE = 42

MODEL_VERSION = "customer_inactivity_v1"

MODEL_SELECTION_METRIC = "PR_AUC"

DEFAULT_THRESHOLD = 0.50

OUTCOME_DAYS = 180


# =============================================================================
# 4. TARGET / IDENTIFIERS
# =============================================================================

TARGET_COLUMN = "InactiveTarget"


IDENTIFIER_COLUMNS = [
    "CustomerID",
    "CutoffDate",
    "OutcomeEndDate",
]


# =============================================================================
# 5. FEATURE DEFINITIONS
#
# Important:
# IsLoyaltyMember is a binary numeric feature.
# AcquisitionChannel is the only categorical feature currently used.
# =============================================================================

NUMERIC_FEATURES = [
    # Recency
    "RecencyDays",
    "DaysSincePreviousOrder",

    # Frequency
    "LifetimeOrders",
    "OrdersLast30Days",
    "OrdersLast90Days",
    "OrdersLast180Days",

    # Monetary
    "LifetimeRevenue",
    "RevenueLast90Days",
    "RevenueLast180Days",
    "AverageOrderValue",

    # Profitability
    "LifetimeGrossProfit",
    "AverageGrossMarginPct",

    # Customer history
    "CustomerTenureDays",
    "IsLoyaltyMember",
    "LoyaltyTenureDays",

    # Discount behavior
    "AverageDiscountRatePct",
    "DiscountedOrderShare",

    # Return behavior
    "HistoricalReturnedUnits",
    "HistoricalReturnedValue",
    "HistoricalReturnRate",

    # Channel behavior
    "EcommerceOrderShare",
    "StoreOrderShare",
    "OmnichannelFlag",

    # Product behavior
    "CategoryDiversity",
    "DepartmentDiversity",
    "PremiumProductShare",

    # Service experience
    "AverageDeliveryTimeDays",
    "HistoricalDelayedDeliveryRate",
]


CATEGORICAL_FEATURES = [
    "AcquisitionChannel",
]


MODEL_FEATURES = (
    NUMERIC_FEATURES
    + CATEGORICAL_FEATURES
)


# =============================================================================
# 6. DATA LOADING
# =============================================================================

def load_dataset(
    path: Path,
    dataset_name: str,
) -> pd.DataFrame:
    """
    Load one temporal ML dataset and enforce stable feature dtypes.
    """

    if not path.exists():
        raise FileNotFoundError(
            f"{dataset_name} dataset not found:\n"
            f"{path}\n\n"
            "Run python/ml/feature_engineering.py first."
        )

    dataframe = pd.read_csv(path)

    if dataframe.empty:
        raise ValueError(
            f"{dataset_name} dataset is empty."
        )


    # -------------------------------------------------------------------------
    # Validate required columns
    # -------------------------------------------------------------------------

    required_columns = (
        set(MODEL_FEATURES)
        | set(IDENTIFIER_COLUMNS)
        | {TARGET_COLUMN}
    )

    missing_columns = (
        required_columns
        - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing required columns: "
            f"{sorted(missing_columns)}"
        )


    # -------------------------------------------------------------------------
    # Numeric dtype enforcement
    # -------------------------------------------------------------------------

    for column in NUMERIC_FEATURES:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )


    # -------------------------------------------------------------------------
    # Categorical dtype enforcement
    #
    # This prevents mixed numeric/string dtype problems inside sklearn.
    # -------------------------------------------------------------------------

    for column in CATEGORICAL_FEATURES:
        dataframe[column] = (
            dataframe[column]
            .astype("string")
            .fillna("Missing")
            .astype(str)
        )


    # -------------------------------------------------------------------------
    # Target enforcement
    # -------------------------------------------------------------------------

    dataframe[TARGET_COLUMN] = pd.to_numeric(
        dataframe[TARGET_COLUMN],
        errors="raise",
    ).astype(int)


    if not dataframe[
        TARGET_COLUMN
    ].isin([0, 1]).all():

        raise ValueError(
            f"{dataset_name}: "
            "InactiveTarget contains values other than 0 and 1."
        )


    # -------------------------------------------------------------------------
    # Date parsing
    # -------------------------------------------------------------------------

    for date_column in [
        "CutoffDate",
        "OutcomeEndDate",
    ]:
        dataframe[date_column] = pd.to_datetime(
            dataframe[date_column],
            errors="raise",
        )


    # -------------------------------------------------------------------------
    # Dataset diagnostics
    # -------------------------------------------------------------------------

    logger.info(
        "%s | rows=%s | positive_rate=%.2f%%",
        dataset_name,
        f"{len(dataframe):,}",
        dataframe[TARGET_COLUMN].mean() * 100,
    )

    return dataframe


def load_all_data() -> tuple[
    pd.DataFrame,
    pd.DataFrame,
    pd.DataFrame,
]:
    """Load Train, Validation and Test datasets."""

    train = load_dataset(
        TRAIN_PATH,
        "Train",
    )

    validation = load_dataset(
        VALIDATION_PATH,
        "Validation",
    )

    test = load_dataset(
        TEST_PATH,
        "Test",
    )

    return (
        train,
        validation,
        test,
    )


# =============================================================================
# 7. DATASET INTEGRITY VALIDATION
# =============================================================================

def validate_dataset_integrity(
    dataframe: pd.DataFrame,
    dataset_name: str,
) -> None:
    """Validate customer snapshot integrity."""

    if dataframe["CustomerID"].isna().any():
        raise ValueError(
            f"{dataset_name}: missing CustomerID detected."
        )


    if dataframe["CustomerID"].duplicated().any():
        duplicate_count = int(
            dataframe["CustomerID"]
            .duplicated()
            .sum()
        )

        raise ValueError(
            f"{dataset_name}: "
            f"{duplicate_count} duplicate CustomerID rows detected."
        )


    if (
        dataframe["RecencyDays"]
        .dropna()
        .lt(0)
        .any()
    ):
        raise ValueError(
            f"{dataset_name}: negative RecencyDays detected."
        )


    if (
        dataframe["LifetimeOrders"]
        .dropna()
        .le(0)
        .any()
    ):
        raise ValueError(
            f"{dataset_name}: "
            "customer with zero historical orders detected."
        )


    if not dataframe[
        TARGET_COLUMN
    ].isin([0, 1]).all():

        raise ValueError(
            f"{dataset_name}: invalid target detected."
        )


    if dataframe[
        TARGET_COLUMN
    ].nunique() < 2:

        raise ValueError(
            f"{dataset_name}: "
            "target contains only one class."
        )


# =============================================================================
# 8. TEMPORAL DESIGN VALIDATION
# =============================================================================

def validate_temporal_design(
    train: pd.DataFrame,
    validation: pd.DataFrame,
    test: pd.DataFrame,
) -> None:
    """
    Verify:
        Train cutoff < Validation cutoff < Test cutoff

    Also ensure outcome windows do not extend beyond the dataset design.
    """

    train_cutoffs = (
        train["CutoffDate"]
        .drop_duplicates()
    )

    validation_cutoffs = (
        validation["CutoffDate"]
        .drop_duplicates()
    )

    test_cutoffs = (
        test["CutoffDate"]
        .drop_duplicates()
    )


    if len(train_cutoffs) != 1:
        raise ValueError(
            "Train must contain exactly one CutoffDate."
        )

    if len(validation_cutoffs) != 1:
        raise ValueError(
            "Validation must contain exactly one CutoffDate."
        )

    if len(test_cutoffs) != 1:
        raise ValueError(
            "Test must contain exactly one CutoffDate."
        )


    train_cutoff = train_cutoffs.iloc[0]
    validation_cutoff = validation_cutoffs.iloc[0]
    test_cutoff = test_cutoffs.iloc[0]


    if not (
        train_cutoff
        < validation_cutoff
        < test_cutoff
    ):
        raise ValueError(
            "Temporal split is invalid. "
            "Expected Train < Validation < Test."
        )


    logger.info(
        "Temporal cutoffs | "
        "Train=%s | Validation=%s | Test=%s",
        train_cutoff.date(),
        validation_cutoff.date(),
        test_cutoff.date(),
    )


# =============================================================================
# 9. FEATURE QUALITY REPORT
# =============================================================================

def report_feature_quality(
    train: pd.DataFrame,
) -> None:
    """
    Report missingness and basic feature quality.

    Missing numeric features are handled by the pipeline using median imputation.
    """

    missing_rates = (
        train[MODEL_FEATURES]
        .isna()
        .mean()
        .sort_values(
            ascending=False
        )
    )

    missing_rates = missing_rates[
        missing_rates > 0
    ]

    if len(missing_rates) > 0:
        logger.info(
            "Training feature missing rates:\n%s",
            (
                missing_rates
                .mul(100)
                .round(2)
                .astype(str)
                + "%"
            ),
        )
    else:
        logger.info(
            "No missing values detected "
            "in training model features."
        )


# =============================================================================
# 10. PREPROCESSING
# =============================================================================

def build_preprocessor() -> ColumnTransformer:
    """
    Build train-fitted preprocessing.

    Numeric:
        Median imputation
        Standard scaling

    Categorical:
        Missing-category replacement
        One-Hot Encoding

    Important:
        Preprocessing is included inside each model Pipeline.
    """

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="median",
                ),
            ),
            (
                "scaler",
                StandardScaler(),
            ),
        ]
    )


    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="constant",
                    fill_value="Missing",
                ),
            ),
            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore",
                ),
            ),
        ]
    )


    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_pipeline,
                NUMERIC_FEATURES,
            ),

            (
                "categorical",
                categorical_pipeline,
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )

    return preprocessor


# =============================================================================
# 11. CANDIDATE MODELS
# =============================================================================

def build_models() -> dict[
    str,
    Pipeline,
]:
    """
    Build justified model candidates from the approved Model Card.
    """

    models = {
        # ---------------------------------------------------------------------
        # Logistic Regression
        # ---------------------------------------------------------------------

        "Logistic Regression": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_preprocessor(),
                ),
                (
                    "model",
                    LogisticRegression(
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),


        # ---------------------------------------------------------------------
        # Decision Tree
        # ---------------------------------------------------------------------

        "Decision Tree": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_preprocessor(),
                ),
                (
                    "model",
                    DecisionTreeClassifier(
                        max_depth=6,
                        min_samples_leaf=25,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),


        # ---------------------------------------------------------------------
        # Random Forest
        # ---------------------------------------------------------------------

        "Random Forest": Pipeline(
            steps=[
                (
                    "preprocessor",
                    build_preprocessor(),
                ),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=400,
                        max_depth=12,
                        min_samples_leaf=10,
                        max_features="sqrt",
                        class_weight="balanced",
                        n_jobs=-1,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
    }

    return models


# =============================================================================
# 12. METRIC CALCULATION
# =============================================================================

def calculate_metrics(
    y_true: pd.Series | np.ndarray,
    probabilities: np.ndarray,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, float]:
    """Calculate classification metrics at a supplied threshold."""

    predictions = (
        probabilities >= threshold
    ).astype(int)


    accuracy = accuracy_score(
        y_true,
        predictions,
    )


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


    roc_auc = roc_auc_score(
        y_true,
        probabilities,
    )


    pr_auc = average_precision_score(
        y_true,
        probabilities,
    )


    return {
        "Accuracy": float(accuracy),
        "Precision": float(precision),
        "Recall": float(recall),
        "F1": float(f1),
        "ROC_AUC": float(roc_auc),
        "PR_AUC": float(pr_auc),
    }


# =============================================================================
# 13. MAJORITY-CLASS BASELINE
# =============================================================================

def evaluate_majority_baseline(
    y_train: pd.Series,
    y_validation: pd.Series,
) -> dict[str, float]:
    """
    Baseline 1:
    Always predict the majority training class.
    """

    majority_class = int(
        y_train.mode().iloc[0]
    )


    predictions = np.full(
        shape=len(y_validation),
        fill_value=majority_class,
        dtype=int,
    )


    positive_rate = float(
        y_validation.mean()
    )


    return {
        "Accuracy": float(
            accuracy_score(
                y_validation,
                predictions,
            )
        ),

        "Precision": float(
            precision_score(
                y_validation,
                predictions,
                zero_division=0,
            )
        ),

        "Recall": float(
            recall_score(
                y_validation,
                predictions,
                zero_division=0,
            )
        ),

        "F1": float(
            f1_score(
                y_validation,
                predictions,
                zero_division=0,
            )
        ),

        # Non-informative ranking baseline
        "ROC_AUC": 0.50,

        # Expected AP of random ranking is positive-class prevalence
        "PR_AUC": positive_rate,
    }


# =============================================================================
# 14. RECENCY BUSINESS-RULE BASELINE
# =============================================================================

def evaluate_recency_baseline(
    train: pd.DataFrame,
    validation: pd.DataFrame,
) -> dict[str, float]:
    """
    Baseline 2:
    Higher historical recency implies higher inactivity risk.

    Scaling parameters are derived from TRAIN only to avoid validation leakage.
    """

    training_recency = (
        train["RecencyDays"]
        .astype(float)
    )

    minimum_recency = float(
        training_recency.min()
    )

    maximum_recency = float(
        training_recency.max()
    )


    validation_recency = (
        validation["RecencyDays"]
        .astype(float)
        .to_numpy()
    )


    denominator = (
        maximum_recency
        - minimum_recency
    )


    if denominator <= 0:
        probabilities = np.full(
            len(validation),
            0.5,
            dtype=float,
        )

    else:
        probabilities = (
            validation_recency
            - minimum_recency
        ) / denominator

        probabilities = np.clip(
            probabilities,
            0.0,
            1.0,
        )


    return calculate_metrics(
        y_true=validation[TARGET_COLUMN],
        probabilities=probabilities,
        threshold=DEFAULT_THRESHOLD,
    )


# =============================================================================
# 15. TRAIN CANDIDATE MODELS
# =============================================================================

def train_candidates(
    train: pd.DataFrame,
    validation: pd.DataFrame,
) -> tuple[
    dict[str, Pipeline],
    pd.DataFrame,
]:
    """
    Train ML candidates on Train and evaluate only on Validation.
    """

    X_train = train[
        MODEL_FEATURES
    ].copy()

    y_train = train[
        TARGET_COLUMN
    ].copy()


    X_validation = validation[
        MODEL_FEATURES
    ].copy()

    y_validation = validation[
        TARGET_COLUMN
    ].copy()


    model_results: list[
        dict[str, float | str]
    ] = []


    # =========================================================================
    # Majority Baseline
    # =========================================================================

    logger.info(
        "Evaluating Majority Baseline..."
    )

    majority_metrics = (
        evaluate_majority_baseline(
            y_train=y_train,
            y_validation=y_validation,
        )
    )

    model_results.append(
        {
            "Model": "Majority Baseline",
            **majority_metrics,
        }
    )


    # =========================================================================
    # Recency Business Rule
    # =========================================================================

    logger.info(
        "Evaluating Recency Rule Baseline..."
    )

    recency_metrics = (
        evaluate_recency_baseline(
            train=train,
            validation=validation,
        )
    )

    model_results.append(
        {
            "Model": "Recency Rule Baseline",
            **recency_metrics,
        }
    )


    # =========================================================================
    # Machine Learning Models
    # =========================================================================

    candidate_models = build_models()

    trained_models: dict[
        str,
        Pipeline,
    ] = {}


    for (
        model_name,
        pipeline,
    ) in candidate_models.items():

        logger.info(
            "Training %s...",
            model_name,
        )


        pipeline.fit(
            X_train,
            y_train,
        )


        validation_probabilities = (
            pipeline.predict_proba(
                X_validation
            )[:, 1]
        )


        metrics = calculate_metrics(
            y_true=y_validation,
            probabilities=validation_probabilities,
            threshold=DEFAULT_THRESHOLD,
        )


        model_results.append(
            {
                "Model": model_name,
                **metrics,
            }
        )


        trained_models[
            model_name
        ] = pipeline


        logger.info(
            "%s | "
            "PR-AUC=%.4f | "
            "ROC-AUC=%.4f | "
            "Precision=%.4f | "
            "Recall=%.4f | "
            "F1=%.4f",
            model_name,
            metrics["PR_AUC"],
            metrics["ROC_AUC"],
            metrics["Precision"],
            metrics["Recall"],
            metrics["F1"],
        )


    comparison = pd.DataFrame(
        model_results
    )


    comparison = (
        comparison
        .sort_values(
            by=MODEL_SELECTION_METRIC,
            ascending=False,
        )
        .reset_index(drop=True)
    )


    return (
        trained_models,
        comparison,
    )


# =============================================================================
# 16. SELECT BEST ML MODEL
# =============================================================================

def select_best_model(
    trained_models: dict[
        str,
        Pipeline,
    ],
    comparison: pd.DataFrame,
) -> tuple[
    str,
    Pipeline,
]:
    """
    Select the best trained ML candidate using Validation PR-AUC.

    Baselines are retained for comparison but cannot become the deployable
    pipeline artifact.
    """

    eligible_results = comparison[
        comparison["Model"].isin(
            trained_models.keys()
        )
    ].copy()


    if eligible_results.empty:
        raise RuntimeError(
            "No trained machine-learning models are available."
        )


    eligible_results = (
        eligible_results
        .sort_values(
            MODEL_SELECTION_METRIC,
            ascending=False,
        )
        .reset_index(drop=True)
    )


    best_model_name = str(
        eligible_results.loc[
            0,
            "Model",
        ]
    )


    best_model = trained_models[
        best_model_name
    ]


    logger.info(
        "Selected model using Validation %s: %s",
        MODEL_SELECTION_METRIC,
        best_model_name,
    )


    return (
        best_model_name,
        best_model,
    )


# =============================================================================
# 17. ARTIFACT SAVING
# =============================================================================

def save_artifacts(
    selected_model_name: str,
    selected_model: Pipeline,
    comparison: pd.DataFrame,
    train: pd.DataFrame,
    validation: pd.DataFrame,
    test: pd.DataFrame,
) -> None:
    """
    Persist model pipeline, comparison results and metadata.

    The model artifact contains preprocessing + classifier.
    """

    # -------------------------------------------------------------------------
    # Pipeline
    # -------------------------------------------------------------------------

    joblib.dump(
        selected_model,
        MODEL_PATH,
    )


    # -------------------------------------------------------------------------
    # Validation comparison
    # -------------------------------------------------------------------------

    comparison.to_csv(
        COMPARISON_PATH,
        index=False,
    )


    # -------------------------------------------------------------------------
    # Cutoff metadata
    # -------------------------------------------------------------------------

    train_cutoff = (
        train["CutoffDate"]
        .iloc[0]
    )

    validation_cutoff = (
        validation["CutoffDate"]
        .iloc[0]
    )

    test_cutoff = (
        test["CutoffDate"]
        .iloc[0]
    )


    train_outcome_end = (
        train["OutcomeEndDate"]
        .iloc[0]
    )

    validation_outcome_end = (
        validation["OutcomeEndDate"]
        .iloc[0]
    )

    test_outcome_end = (
        test["OutcomeEndDate"]
        .iloc[0]
    )


    # -------------------------------------------------------------------------
    # Selected model validation metrics
    # -------------------------------------------------------------------------

    selected_row = comparison[
        comparison["Model"]
        == selected_model_name
    ].iloc[0]


    selected_validation_metrics = {
        "accuracy": float(
            selected_row["Accuracy"]
        ),

        "precision": float(
            selected_row["Precision"]
        ),

        "recall": float(
            selected_row["Recall"]
        ),

        "f1": float(
            selected_row["F1"]
        ),

        "roc_auc": float(
            selected_row["ROC_AUC"]
        ),

        "pr_auc": float(
            selected_row["PR_AUC"]
        ),
    }


    metadata = {
        "project": (
            "Emirates Retail Group (ERG)"
        ),

        "model_version": MODEL_VERSION,

        "model_name": (
            selected_model_name
        ),

        "training_timestamp_utc": (
            datetime.now(
                timezone.utc
            ).isoformat()
        ),

        "random_state": RANDOM_STATE,

        "target_column": TARGET_COLUMN,

        "target_definition": (
            "InactiveTarget = 1 when an eligible customer "
            "makes no completed purchase during the future "
            "180-day outcome window."
        ),

        "outcome_days": OUTCOME_DAYS,

        "model_selection_metric": (
            MODEL_SELECTION_METRIC
        ),

        "default_training_threshold": (
            DEFAULT_THRESHOLD
        ),

        "train_cutoff": (
            train_cutoff.date().isoformat()
        ),

        "train_outcome_end": (
            train_outcome_end.date().isoformat()
        ),

        "validation_cutoff": (
            validation_cutoff.date().isoformat()
        ),

        "validation_outcome_end": (
            validation_outcome_end.date().isoformat()
        ),

        "test_cutoff": (
            test_cutoff.date().isoformat()
        ),

        "test_outcome_end": (
            test_outcome_end.date().isoformat()
        ),

        "train_rows": int(
            len(train)
        ),

        "validation_rows": int(
            len(validation)
        ),

        "test_rows": int(
            len(test)
        ),

        "train_positive_rate": float(
            train[
                TARGET_COLUMN
            ].mean()
        ),

        "validation_positive_rate": float(
            validation[
                TARGET_COLUMN
            ].mean()
        ),

        "test_positive_rate": float(
            test[
                TARGET_COLUMN
            ].mean()
        ),

        "numeric_features": (
            NUMERIC_FEATURES
        ),

        "categorical_features": (
            CATEGORICAL_FEATURES
        ),

        "all_model_features": (
            MODEL_FEATURES
        ),

        "selected_model_validation_metrics": (
            selected_validation_metrics
        ),

        "test_used_for_model_selection": False,

        # Filled later by evaluate.py
        "selected_threshold": None,

        "threshold_selection_strategy": None,

        "final_test_metrics": None,
    }


    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8",
    ) as metadata_file:

        json.dump(
            metadata,
            metadata_file,
            indent=4,
        )


    logger.info(
        "Model pipeline saved: %s",
        MODEL_PATH,
    )

    logger.info(
        "Model comparison saved: %s",
        COMPARISON_PATH,
    )

    logger.info(
        "Model metadata saved: %s",
        METADATA_PATH,
    )


# =============================================================================
# 18. PRINT MODEL COMPARISON
# =============================================================================

def print_model_comparison(
    comparison: pd.DataFrame,
) -> None:
    """Print readable validation model comparison."""

    print("\n")
    print("=" * 100)

    print(
        "VALIDATION MODEL COMPARISON"
    )

    print("=" * 100)


    print(
        comparison.to_string(
            index=False,
            float_format=lambda value: (
                f"{value:.4f}"
            ),
        )
    )


    print("=" * 100)


# =============================================================================
# 19. MAIN TRAINING WORKFLOW
# =============================================================================

def main() -> None:
    """Run model training and validation selection."""

    # -------------------------------------------------------------------------
    # Load data
    # -------------------------------------------------------------------------

    train, validation, test = (
        load_all_data()
    )


    # -------------------------------------------------------------------------
    # Validate datasets
    # -------------------------------------------------------------------------

    validate_dataset_integrity(
        train,
        "Train",
    )

    validate_dataset_integrity(
        validation,
        "Validation",
    )

    validate_dataset_integrity(
        test,
        "Test",
    )


    # -------------------------------------------------------------------------
    # Validate temporal design
    # -------------------------------------------------------------------------

    validate_temporal_design(
        train=train,
        validation=validation,
        test=test,
    )


    # -------------------------------------------------------------------------
    # Feature diagnostics
    # -------------------------------------------------------------------------

    report_feature_quality(
        train
    )


    # -------------------------------------------------------------------------
    # Target distribution
    # -------------------------------------------------------------------------

    logger.info(
        "Train target distribution:\n%s",
        (
            train[
                TARGET_COLUMN
            ]
            .value_counts(
                normalize=True
            )
            .sort_index()
        ),
    )


    logger.info(
        "Validation target distribution:\n%s",
        (
            validation[
                TARGET_COLUMN
            ]
            .value_counts(
                normalize=True
            )
            .sort_index()
        ),
    )


    # -------------------------------------------------------------------------
    # Train candidates
    # -------------------------------------------------------------------------

    (
        trained_models,
        comparison,
    ) = train_candidates(
        train=train,
        validation=validation,
    )


    # -------------------------------------------------------------------------
    # Print comparison
    # -------------------------------------------------------------------------

    print_model_comparison(
        comparison
    )


    # -------------------------------------------------------------------------
    # Select best model
    # -------------------------------------------------------------------------

    (
        selected_model_name,
        selected_model,
    ) = select_best_model(
        trained_models=trained_models,
        comparison=comparison,
    )


    print("\nSelected Model")
    print("-" * 50)
    print(selected_model_name)


    print(
        "\nSelection Metric"
    )

    print("-" * 50)
    print(
        f"Validation {MODEL_SELECTION_METRIC}"
    )


    print(
        "\nTest Status"
    )

    print("-" * 50)

    print(
        "Test labels were NOT used for model selection."
    )

    print(
        "Threshold selection and final test evaluation "
        "will be performed in evaluate.py."
    )


    # -------------------------------------------------------------------------
    # Save artifacts
    # -------------------------------------------------------------------------

    save_artifacts(
        selected_model_name=selected_model_name,
        selected_model=selected_model,
        comparison=comparison,
        train=train,
        validation=validation,
        test=test,
    )


    print("\n")
    print("=" * 100)
    print("TRAINING COMPLETE")
    print("=" * 100)

    print(
        f"Selected Model : {selected_model_name}"
    )

    print(
        f"Model Artifact : {MODEL_PATH}"
    )

    print(
        f"Metadata       : {METADATA_PATH}"
    )

    print(
        f"Comparison     : {COMPARISON_PATH}"
    )

    print("=" * 100)


# =============================================================================
# 20. ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main()