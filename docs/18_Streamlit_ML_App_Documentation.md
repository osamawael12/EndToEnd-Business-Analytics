# Streamlit ML Application Documentation

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the second Streamlit application for the ERG project.

Application:

ERG Customer Inactivity Risk Application

The application operationalizes the approved machine-learning model and allows users to:

- Score customer inactivity risk
- Inspect customer behavior
- Understand important predictive drivers
- Compare risk levels
- Test controlled what-if scenarios
- Prioritize retention actions

All predictions are based on synthetic data and are for portfolio demonstration purposes only.


# 2. Primary ML Use Case

Primary model:

Customer Inactivity Risk Prediction

Business question:

Which currently eligible customers have the highest probability of becoming inactive during the future prediction window?


# 3. Application Architecture

```text
User / Customer Selection
          ↓
Streamlit
          ↓
Feature Retrieval / Input Validation
          ↓
Same Preprocessing Used During Training
          ↓
Trained ML Pipeline
          ↓
Risk Probability
          ↓
Risk Band
          ↓
Interpretation
          ↓
Suggested Business Action
```


# 4. Application Location

```text
streamlit/
└── ml_dashboard/
    ├── app.py
    └── pages/
```


# 5. Model Artifact

The application must load the approved trained artifact from:

```text
models/artifacts/
```

Potential artifact:

```text
customer_inactivity_pipeline.joblib
```

The artifact should include preprocessing wherever practical.


# 6. Training / Serving Consistency

The Streamlit application must not manually recreate training transformations differently.

Preferred architecture:

```text
Raw Approved Features
        ↓
Saved Preprocessing Pipeline
        ↓
Saved Model
        ↓
Prediction
```

This prevents training-serving skew.


# 7. Application Modes

The app may support two main modes.


## Existing Customer

Select a synthetic customer already stored in SQL Server.

The app retrieves the approved customer feature set and calculates risk.


## What-If Scenario

Start from an existing customer's baseline features and modify selected business inputs to explore how the model prediction changes.


# 8. Existing Customer Workflow

```text
Select Customer
      ↓
Retrieve Features from SQL
      ↓
Validate Features
      ↓
Model Prediction
      ↓
Risk Probability
      ↓
Risk Band
      ↓
Customer Profile
      ↓
Suggested Action
```


# 9. Customer Selection

The UI should avoid loading 100,000+ customer IDs into an uncontrolled dropdown.

Potential approaches:

- Search by CustomerID
- Search by synthetic customer number
- Filter by segment
- Show prioritized customer list

Queries should remain efficient.


# 10. Input Features

Potential approved model features include:

- RecencyDays
- LifetimeOrders
- OrdersLast90Days
- RevenueLast90Days
- LifetimeRevenue
- AverageOrderValue
- LifetimeGrossProfit
- CustomerTenureDays
- LoyaltyMembership
- AverageDiscountRate
- DiscountedOrderShare
- HistoricalReturnRate
- EcommerceOrderShare
- CategoryDiversity
- HistoricalDelayedDeliveryRate

The final application must use exactly the features required by the selected model version.


# 11. Feature Cutoff

For existing-customer predictions, features must correspond to an approved prediction cutoff.

The app must not accidentally include future information that was unavailable when the prediction would have been made.


# 12. Prediction Output

Primary output:

```text
Probability of Future Inactivity
```

Example display:

```text
Inactivity Risk: 72.4%
```

This is a model estimate, not a certainty.


# 13. Risk Bands

Potential presentation:

```text
Low Risk
Medium Risk
High Risk
```

Exact thresholds will be determined during model evaluation.

They must not be chosen purely for visual convenience.


# 14. Risk Band Example

Illustrative only:

```text
Low:
0% – 30%

Medium:
30% – 60%

High:
60%+
```

These are placeholders until the business threshold is selected.


# 15. Risk + Customer Value

Risk alone should not determine retention priority.

The app may combine:

```text
Predicted Inactivity Risk
+
Customer Economic Value
```

to create a decision-oriented prioritization framework.


# 16. Priority Matrix

Example:

```text
High Value + High Risk
→ Highest Retention Priority

High Value + Low Risk
→ Protect / Maintain

Low Value + High Risk
→ Lower-Cost Reactivation

Low Value + Low Risk
→ Standard Engagement
```

The final rules will be documented.


# 17. Customer Profile

For the selected customer, display useful historical measures such as:

- Customer tenure
- Last purchase recency
- Order frequency
- Recent spend
- Lifetime revenue
- Gross profit
- Average order value
- Return rate
- Discount behavior
- Channel preference
- RFM segment
- ML segment


# 18. Model Interpretation

Where technically appropriate, display factors contributing to model predictions.

Potential methods:

- Logistic regression coefficients
- Permutation importance
- Tree feature importance
- SHAP

The selected method depends on the final model.


# 19. Global vs Local Interpretation

Global interpretation:

What features matter across the model overall?

Local interpretation:

What features are associated with the selected customer's prediction?

The application should clearly distinguish the two.


# 20. Interpretation Warning

Predictive importance does not establish causality.

Example:

If high historical return rate is associated with inactivity risk, the app must not claim:

"Returns caused this customer to churn."

Instead:

"Historical return behavior contributed to the model's risk estimate."


# 21. What-If Mode

The user may adjust selected input features and rerun prediction.

Potential editable variables:

- Recency
- Recent orders
- Recent spend
- Average discount
- Return rate
- Delivery-delay rate

Not every model feature needs to be editable.


# 22. Baseline vs Scenario

The app should display:

```text
Baseline Risk
vs
Scenario Risk
```

Example:

```text
Baseline:
72%

Scenario:
59%

Difference:
-13 percentage points
```


# 23. What-If Limitation

Changing a predictive input does not prove that a real-world intervention changing that variable would cause the same risk reduction.

What-if outputs show:

Model sensitivity

not necessarily:

Causal intervention effects.


# 24. Scenario Validation

User input must respect reasonable ranges.

Examples:

```text
RecencyDays >= 0

OrdersLast90Days >= 0

RevenueLast90Days >= 0

0 <= ReturnRate <= 1

0 <= AverageDiscountRate <= 1
```

Invalid inputs should not reach the model.


# 25. Feature Dependencies

Some features are logically related.

Example:

```text
OrdersLast90Days
<=
LifetimeOrders
```

The app should prevent obviously inconsistent scenario combinations where practical.


# 26. Model Metadata

The application should display model information such as:

- Model version
- Model type
- Prediction target
- Feature cutoff
- Outcome window
- Selected threshold
- Training date

This improves reproducibility.


# 27. Example Model Metadata Panel

```text
Model:
Customer Inactivity Random Forest

Version:
v1

Target:
No qualifying purchase during future observation window

Prediction Cutoff:
TBD

Threshold:
TBD
```


# 28. SQL Server Integration

SQL Server may provide:

- Customer identifiers
- Customer summary
- Feature values
- Segment information
- Historical behavior

The app should retrieve only the required customer-level data.


# 29. Database Connection

Reuse the project connection layer:

```text
python/database/connection.py
```

Do not create a separate hard-coded SQL connection specifically for the ML app.


# 30. Prediction Module

Reusable prediction logic should live in:

```text
python/ml/predict.py
```

Streamlit should call reusable model functions instead of embedding all prediction logic in the UI code.


# 31. Feature Engineering Module

Reusable feature logic should live in:

```text
python/ml/feature_engineering.py
```

This helps maintain consistency across:

- Training
- Evaluation
- Prediction
- Streamlit


# 32. Model Loading

Model loading should be cached where appropriate.

Conceptual example:

```python
@st.cache_resource
def load_model():
    return joblib.load(model_path)
```

The model should not be reloaded from disk after every simple UI interaction.


# 33. Prediction Logging

For the local portfolio project, prediction logging may record:

- Timestamp
- Model version
- Prediction mode
- Risk score

Avoid logging unnecessary synthetic customer profile details.

Production-grade prediction logging is outside the current scope.


# 34. Error Handling

The application must handle:

- Missing model artifact
- Unsupported model version
- SQL Server unavailable
- Customer not found
- Missing model features
- Invalid feature values
- Prediction failure

The UI should show understandable errors instead of raw stack traces where practical.


# 35. Model Compatibility Check

Before predicting, validate that:

- Artifact loads correctly
- Required features exist
- Feature names match
- Feature types are compatible
- Model version metadata is available

This reduces silent prediction errors.


# 36. Single-Customer Prediction

The application should support scoring one customer interactively.

Output may include:

- CustomerID
- Risk probability
- Risk band
- Customer value
- Priority category
- Important drivers
- Suggested action


# 37. Batch Risk View

The application may also show a prioritized customer-risk table.

Potential columns:

```text
CustomerID
RiskProbability
RiskBand
CustomerValue
RFMSegment
MLSegment
Priority
```

This demonstrates an operational CRM use case.


# 38. Batch Filtering

Potential filters:

- Risk band
- RFM segment
- ML segment
- Loyalty status
- Customer value band
- Emirate

This helps CRM identify target populations.


# 39. Batch Download

Users may download a filtered retention-priority list as CSV.

Example:

```text
high_value_high_risk_customers.csv
```

This is an analytical output, not source data.


# 40. Business Recommendations

Recommendations should be rule-based and transparent.

Example:

```text
High Value + High Risk
→ Priority retention review

At Risk RFM + High Model Risk
→ Reactivation candidate

High Return Rate
→ Investigate customer/product experience before offering another discount
```

The app should not imply that the ML model independently decided a treatment.


# 41. Retention Economics

A later section may incorporate:

- Expected customer value
- Intervention cost
- Expected retention benefit

Conceptually:

```text
Expected Benefit
=
Probability of Preventable Loss
×
Customer Value
-
Intervention Cost
```

This requires additional assumptions and must be labeled appropriately.


# 42. Prediction Visualization

Potential visuals:

- Risk gauge/progress display
- Feature contribution chart
- Customer history trend
- Baseline vs scenario comparison
- Risk/value matrix

Avoid misleading precision or overly decorative charts.


# 43. Probability Formatting

Display probabilities with sensible precision.

Example:

```text
72.4%
```

rather than:

```text
72.4382197%
```


# 44. Power BI Relationship

Power BI may display aggregate risk distributions.

Streamlit provides:

- Customer-level interaction
- Prediction
- Scenario testing
- Operational prioritization

The tools should complement each other.


# 45. SQL Streamlit Relationship

SQL Analytics App:

Answers:

```text
What happened?
Where?
Which customers/products?
```

ML App:

Answers:

```text
What is likely to happen?
Which customers should be prioritized for review?
```


# 46. Testing

Application testing should include:

- Model loading
- Feature validation
- Known input prediction
- Probability range
- Risk-band mapping
- Scenario validation
- SQL feature retrieval
- Missing customer handling
- Missing artifact handling


# 47. Prediction Range Test

Every probability prediction must satisfy:

```text
0 <= probability <= 1
```


# 48. Reproducibility Test

The same:

- Model version
- Feature values
- Preprocessing pipeline

should produce the same prediction.


# 49. Training-Serving Test

A sample of customers should be scored:

1. During model evaluation.
2. Through the reusable prediction module.
3. Through Streamlit.

Predictions should match within expected numeric tolerance.


# 50. Performance

For interactive scoring:

- Model should load once.
- SQL should retrieve only required features.
- Expensive explanations should be cached or computed selectively.
- Batch scoring should be vectorized where possible.


# 51. Local Execution

Planned command:

```powershell
streamlit run streamlit/ml_dashboard/app.py
```

The application runs locally and connects to local project resources.


# 52. Suggested Code Structure

```text
streamlit/ml_dashboard/
│
├── app.py
├── pages/
│   ├── 01_Customer_Risk.py
│   ├── 02_Risk_Portfolio.py
│   ├── 03_What_If.py
│   └── 04_Model_Info.py
│
└── components/
    ├── inputs.py
    ├── risk_display.py
    └── explanations.py
```


# 53. UI Pages

## Customer Risk

Single-customer scoring and profile.


## Risk Portfolio

Ranked customer population.


## What-If

Baseline vs modified-feature scenario.


## Model Information

Model definition, metrics, version, limitations.


# 54. Synthetic Data Disclosure

The application must clearly state:

```text
Portfolio Demonstration

This application uses synthetic customer data and a model trained on synthetic outcomes.

Predictions are not intended for real customer decision-making.
```


# 55. Responsible Use

The application should not:

- Make decisions using unnecessary sensitive characteristics.
- Present prediction as certainty.
- Present predictive relationships as causal.
- Hide model limitations.
- Claim production readiness based on synthetic performance.


# 56. Expected Deliverables

The final ML application should demonstrate:

- SQL customer retrieval
- Model artifact loading
- Single-customer prediction
- Probability output
- Risk bands
- Customer value context
- Risk prioritization
- Model interpretation
- What-if analysis
- Batch risk view
- CSV export
- Model metadata
- Limitations


# 57. Definition of Done

The ML Streamlit application is complete when:

- It loads the approved model artifact.
- Training and serving preprocessing are identical.
- SQL features respect the prediction cutoff.
- Inputs are validated.
- Predictions are reproducible.
- Risk probabilities are clearly communicated.
- Risk bands use approved thresholds.
- Customer value is considered alongside risk.
- What-if results are described as predictive sensitivity, not causal effects.
- Model interpretation is available where appropriate.
- Model version and limitations are visible.
- Batch prioritization works.
- Application tests pass.
- Synthetic-data disclosure is clear.


# 58. Next Step

The next document is:

`19_Reconciliation_and_Testing.md`

It will define the project-wide testing framework across:

- Python generation
- Python validation
- SQL Server
- Financial calculations
- Referential integrity
- Excel
- Power BI
- Streamlit
- Machine learning
- Cross-tool KPI reconciliation

This will establish how we prove that the full end-to-end solution is producing consistent results.