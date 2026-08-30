# Machine Learning Model Card

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the primary predictive machine-learning model for the ERG analytics project.

Primary use case:

Customer Inactivity Risk Prediction

The model will estimate the probability that an eligible existing customer becomes inactive during a future observation period.

The goal is to help CRM and Marketing prioritize retention activity toward valuable customers with elevated inactivity risk.

All training data is synthetic.


# 2. Business Problem

ERG cannot treat every customer as equally likely to disengage.

Some customers may show early warning signals such as:

- Increasing recency
- Lower recent purchase frequency
- Declining recent spend
- Reduced engagement
- High return behavior
- Poor delivery experiences

Management wants to identify these customers before inactivity is fully observed.


# 3. Business Question

Which currently eligible customers have the highest probability of becoming inactive during the defined future period?


# 4. Intended Business Use

Model outputs may support:

- Retention prioritization
- Reactivation targeting
- CRM resource allocation
- Customer-risk monitoring
- What-if analysis

The model should support a decision.

It should not automatically determine customer treatment without business rules.


# 5. Prediction Unit

One row represents:

One eligible customer at a defined prediction cutoff date.


# 6. Temporal Design

The model must use a temporal design.

Conceptual structure:

```text
Historical Feature Window
          |
          v
Prediction Cutoff
          |
          v
Future Outcome Window
```

Example:

```text
Feature Window:
2024-01-01 → 2025-06-30

Cutoff:
2025-06-30

Outcome Window:
2025-07-01 → 2025-12-31
```

Final dates will be determined during implementation.


# 7. Target Definition

Candidate binary target:

```text
Inactive = 1
```

if the customer makes no qualifying completed purchase during the defined future outcome window.

Otherwise:

```text
Inactive = 0
```

The exact outcome-window length will be selected based on purchase-frequency behavior.


# 8. Target Must Be Derived

The generator should not directly create a random ChurnFlag.

Instead:

```text
Generate customer behavior over time
        ↓
Choose prediction cutoff
        ↓
Observe future behavior
        ↓
Derive target
```

This produces a more realistic predictive problem.


# 9. Eligible Population

Potential eligibility requirements:

- Customer exists before cutoff.
- Customer has at least one historical completed purchase.
- Customer has enough historical observation time.
- Customer record passes critical data-quality rules.

Customers without meaningful purchase history may require a separate new-customer model.


# 10. Candidate Features

All features must be available on or before the prediction cutoff.

Potential features:

## Recency

- RecencyDays
- DaysSincePreviousOrder


## Frequency

- LifetimeOrders
- OrdersLast30Days
- OrdersLast90Days
- OrdersLast180Days


## Monetary

- LifetimeRevenue
- RevenueLast90Days
- RevenueLast180Days
- AverageOrderValue


## Profitability

- LifetimeGrossProfit
- AverageGrossMargin


## Customer History

- CustomerTenureDays
- LoyaltyMembership
- LoyaltyTenureDays


## Discount Behavior

- AverageDiscountRate
- DiscountedOrderShare


## Return Behavior

- HistoricalReturnRate
- HistoricalReturnedValue


## Channel Behavior

- EcommerceOrderShare
- StoreOrderShare
- OmnichannelFlag


## Product Behavior

- CategoryDiversity
- DepartmentDiversity
- PremiumProductShare


## Service Experience

- HistoricalDelayedDeliveryRate
- AverageDeliveryTime


# 11. Leakage Prevention

No feature may contain information occurring after the prediction cutoff.

Forbidden examples:

- Future orders
- Future returns
- Future campaign responses
- Future delivery outcomes
- Target-derived flags

Feature calculations must use explicit date filters.


# 12. Data Source

Primary data source:

SQL Server

Potential customer feature source:

```text
dbo.vw_CustomerSummary
```

A dedicated ML extraction query may also be created to guarantee temporal feature calculation.


# 13. Train / Validation / Test Strategy

Because this is a temporal customer problem, random splitting may produce unrealistic evaluation.

Preferred approach:

```text
Earlier Period
→ Training

Later Period
→ Validation

Latest Period
→ Test
```

The exact split will be finalized based on generated history.


# 14. Why Temporal Splitting

In production, the model predicts future customers using past information.

Evaluation should simulate that situation.

Random splitting can mix different time periods and make performance appear stronger than it would be prospectively.


# 15. Baseline Model

Before advanced models, create a simple baseline.

Potential baselines:

- Predict majority class
- Recency-based business rule
- Logistic Regression

Advanced models must improve meaningfully over the baseline.


# 16. Candidate Models

Primary candidates:

- Logistic Regression
- Decision Tree
- Random Forest

Additional models may be evaluated only when they provide clear value.


# 17. Logistic Regression

Advantages:

- Strong baseline
- Interpretable
- Probability output
- Easy to explain to business users

It will provide an important benchmark even if another model eventually performs better.


# 18. Decision Tree

Advantages:

- Easy rule interpretation
- Captures non-linear relationships

Risks:

- Overfitting
- Instability

Tree depth and complexity must be controlled.


# 19. Random Forest

Advantages:

- Handles non-linear relationships
- Captures interactions
- Often robust

Trade-offs:

- Less directly interpretable than Logistic Regression
- Requires additional interpretation tools


# 20. Preprocessing

Potential preprocessing steps:

- Missing-value treatment
- Numeric transformation
- Scaling where required
- Categorical encoding

Preprocessing must be fitted using training data only.


# 21. Pipeline

Where appropriate, scikit-learn Pipeline / ColumnTransformer should combine:

```text
Preprocessing
→ Model
```

This reduces training-serving inconsistency.


# 22. Class Balance

Before training, inspect:

```text
Inactive = 1
vs
Inactive = 0
```

Accuracy can be misleading when classes are imbalanced.

Class weighting or other methods may be evaluated if justified.


# 23. Primary Evaluation Metrics

Candidate classification metrics:

- Precision
- Recall
- F1
- ROC-AUC
- PR-AUC
- Confusion Matrix

Accuracy may be reported but should not be the only metric.


# 24. Recall

Business interpretation:

Of customers who actually became inactive, what percentage did the model identify?

Higher recall reduces missed at-risk customers.


# 25. Precision

Business interpretation:

Of customers flagged as high risk, what percentage actually became inactive?

Higher precision reduces wasted retention effort.


# 26. Business Trade-Off

The final threshold depends on the relative cost of:

False Negative:

Failing to identify a valuable customer who becomes inactive.

False Positive:

Spending retention resources on a customer who would remain active anyway.


# 27. ROC-AUC

ROC-AUC measures ranking ability across thresholds.

It is useful for model comparison, but does not itself determine the correct business operating threshold.


# 28. PR-AUC

Precision-Recall AUC may be especially useful when the positive class is relatively uncommon.


# 29. Confusion Matrix

Report:

```text
True Positive
False Positive
True Negative
False Negative
```

The matrix should be translated into business consequences.


# 30. Probability Calibration

If model probabilities are presented as risk probabilities, calibration should be evaluated.

Potential methods:

- Calibration curve
- Brier score

A customer with predicted risk 0.70 should ideally belong to a group with roughly comparable observed risk.


# 31. Threshold Selection

Default 0.50 should not automatically be used.

Potential threshold strategies:

- Maximize F1
- Achieve target recall
- Achieve target precision
- Maximize expected business value
- Fit CRM campaign capacity


# 32. Business Capacity

Example:

If CRM can contact only:

10,000 customers

the model may rank customers by risk and prioritize the highest-risk valuable customers rather than applying a fixed probability threshold.


# 33. Risk + Value Prioritization

Risk alone may not be sufficient.

Potential prioritization framework:

```text
Priority Score
=
Inactivity Risk
×
Customer Economic Value
```

A high-risk, high-value customer may deserve greater intervention priority than a high-risk, very-low-value customer.

The exact decision rule must be documented.


# 34. Cross-Validation

Standard random k-fold cross-validation may not be appropriate for temporal data.

Where cross-validation is used, time-aware approaches should be considered.


# 35. Hyperparameter Tuning

Tuning may be performed for models such as Random Forest.

The test set must remain untouched during model selection.

Workflow:

```text
Train
→ Tune / Validate
→ Select Model
→ Final Test Evaluation
```


# 36. Overfitting Checks

Compare:

- Training performance
- Validation performance
- Test performance

Large performance gaps may indicate overfitting.


# 37. Feature Importance

Depending on selected model:

Logistic Regression:

- Coefficients
- Odds ratios where appropriate

Tree models:

- Feature importance
- Permutation importance

More advanced interpretation may use SHAP if justified.


# 38. Interpretation Caution

Feature importance does not establish causality.

If delayed delivery is predictive of inactivity, that does not automatically prove delivery delay caused inactivity.


# 39. Error Analysis

Investigate:

- False positives
- False negatives
- Performance by customer segment
- Performance by emirate
- Performance by channel preference
- Performance by customer-value level

This helps identify where the model is weak.


# 40. Segment Performance

Evaluate whether model quality differs across meaningful business groups.

The purpose is to identify:

- Stability issues
- Weak subgroups
- Operational limitations

Synthetic demographic attributes should not be used for inappropriate profiling.


# 41. Model Comparison

A model comparison table should ultimately include:

- Model
- Precision
- Recall
- F1
- ROC-AUC
- PR-AUC
- Calibration
- Interpretability
- Training complexity

The best model is not necessarily the one with the highest single metric.


# 42. Model Selection

Final selection should balance:

- Predictive quality
- Stability
- Interpretability
- Business usefulness
- Operational simplicity


# 43. Model Artifact

Final reusable model artifacts should be stored under:

```text
models/artifacts/
```

Potential artifact:

```text
customer_inactivity_pipeline.joblib
```

The artifact should include preprocessing and model logic wherever practical.


# 44. Model Metadata

Store metadata such as:

- Model name
- Version
- Training date
- Random seed
- Feature list
- Target definition
- Cutoff date
- Training period
- Evaluation metrics
- Selected threshold


# 45. Model Versioning

Example:

```text
customer_inactivity_v1
```

Later experiments may become:

```text
customer_inactivity_v2
```

Streamlit should display which model version is being used.


# 46. Streamlit Integration

The ML Streamlit application should load the approved model artifact.

Potential user flow:

```text
Customer / Scenario Inputs
        ↓
Feature Preparation
        ↓
Model
        ↓
Risk Probability
        ↓
Risk Band
        ↓
Business Action
```


# 47. Risk Bands

Potential presentation:

```text
Low Risk
Medium Risk
High Risk
```

Band thresholds must be based on the final model and business decision strategy rather than arbitrary color ranges.


# 48. What-If Prediction

Streamlit may allow selected scenario inputs to change.

Example:

- Recency
- Recent order frequency
- Recent spend
- Return behavior
- Delivery experience

Then compare:

```text
Baseline Risk
vs
Scenario Risk
```

The app must not imply causal effects from purely predictive changes.


# 49. Model Monitoring Concept

The portfolio project will not operate a real production monitoring system.

However, documentation should discuss monitoring concepts such as:

- Feature drift
- Prediction drift
- Performance decay
- Calibration drift
- Data-quality failures


# 50. Retraining Concept

A real deployment could retrain periodically when sufficient new outcome data becomes available.

This project will document the concept but does not require automated production retraining.


# 51. Other ML Workstreams

The primary predictive model is customer inactivity risk.

Other analytical ML components may include:

## Customer Segmentation

K-Means / clustering

Documented separately.


## Forecasting

Sales/demand forecasting.


## Anomaly Detection

Optional investigation of unusual transactions.


## Customer Future Value

May be explored as a secondary regression problem if time permits and data design supports it.


# 52. Why Not Build Every Possible Model

The project prioritizes depth over unnecessary model count.

One well-designed, temporally valid, evaluated and operationalized predictive model is more valuable than many disconnected algorithms.


# 53. Reproducibility

Training must record:

- Dataset version / generation seed
- Feature cutoff
- Target window
- Feature list
- Train/validation/test periods
- Random states
- Model parameters
- Evaluation metrics


# 54. Limitations

The final model has important limitations:

- All customer data is synthetic.
- Generated behavioral relationships affect model performance.
- Predictions do not represent real UAE customers.
- Model performance cannot be assumed to transfer to a real retailer.
- Feature importance does not prove causal relationships.
- Business intervention outcomes are not guaranteed by predicted risk.


# 55. Final Results Template

To be completed after model training.


## Model Version

TBD


## Prediction Cutoff

TBD


## Target Window

TBD


## Eligible Customers

TBD


## Positive Class Rate

TBD


## Baseline Performance

TBD


## Logistic Regression

Precision:

TBD

Recall:

TBD

F1:

TBD

ROC-AUC:

TBD


## Decision Tree

TBD


## Random Forest

TBD


## Selected Model

TBD


## Selected Threshold

TBD


## Test Performance

TBD


## Top Predictive Features

TBD


## Business Interpretation

TBD


# 56. Definition of Done

The model is complete when:

- Target has a precise business definition.
- Target is derived from future behavior.
- Features contain only information available at prediction time.
- Eligible population is documented.
- Temporal splitting is used where appropriate.
- A baseline exists.
- Multiple justified models are compared.
- Evaluation goes beyond accuracy.
- Threshold selection reflects business needs.
- Calibration is considered when probabilities are shown.
- Error analysis is performed.
- Model artifact includes required preprocessing.
- Model metadata is documented.
- Streamlit uses the same preprocessing as training.
- Limitations are documented.


# 57. Next Step

The next document is:

`16_PowerBI_Documentation.md`

It will define:

- SQL Server connectivity
- Semantic model
- Fact and dimension structure
- Relationships
- Date model
- DAX measures
- Time intelligence
- Executive dashboard
- Sales
- Profitability
- Customers
- Products
- Marketing
- Inventory
- Suppliers
- Returns
- A/B testing
- What-If parameters
- Drill-through
- Tooltips
- Bookmarks
- Reconciliation with SQL