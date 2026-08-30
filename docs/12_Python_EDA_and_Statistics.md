# Python EDA & Statistical Analysis

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the Python analytical workflow for the ERG project.

After synthetic data has been generated, validated, loaded into SQL Server, and reconciled, Python will be used for deeper analytical work.

The Python workstream will cover:

- SQL Server data ingestion
- Data profiling
- Exploratory Data Analysis (EDA)
- Distribution analysis
- Missing-value analysis
- Outlier analysis
- Relationship analysis
- Feature engineering
- Statistical hypothesis testing
- Effect-size estimation
- Customer behavioral analysis
- Analytical visualization
- Reproducible analytical outputs

Machine learning is documented separately.


# 2. Architecture

The primary analytical flow is:

```text
Python Synthetic Generator
        ↓
Validation
        ↓
SQL Server
        ↓
SQL Quality Checks
        ↓
Reconciliation
        ↓
Python Analytical Queries
        ↓
EDA + Statistics
```

Python analytics should normally read validated data back from SQL Server.

This ensures Python analysis uses the same trusted data source as Excel, Power BI, and Streamlit.


# 3. Main Python Libraries

Core libraries:

- pandas
- NumPy
- SQLAlchemy
- pyodbc
- matplotlib
- seaborn
- Plotly
- SciPy
- statsmodels

Additional libraries may be added only when analytically justified.


# 4. Project Files

Primary reusable modules:

```text
python/analytics/data_quality.py
python/analytics/eda.py
python/analytics/statistics.py
python/analytics/ab_testing.py
python/analytics/segmentation.py
```

Supporting notebooks:

```text
notebooks/01_EDA.ipynb
notebooks/02_Statistical_Analysis.ipynb
notebooks/03_AB_Testing.ipynb
notebooks/04_Segmentation.ipynb
notebooks/05_ML_Experiments.ipynb
```


# 5. Scripts vs Notebooks

Reusable logic should be implemented in Python modules.

Notebooks should primarily be used for:

- Exploration
- Explanation
- Visualization
- Interpretation
- Portfolio presentation

Important transformations and calculations should not exist only inside notebooks.


# 6. Data Access

Python should connect to SQL Server through the shared database connection module:

```text
python/database/connection.py
```

Connection strings must not be duplicated across analytical scripts.


# 7. Data Extraction Strategy

Do not automatically load all SQL tables into memory.

The final database may contain millions of rows.

Instead use:

- SQL filtering
- SQL aggregation
- Analytical views
- Selected columns
- Date ranges
- Appropriate samples where justified

Python should receive data at the grain required for each analysis.


# 8. Initial Data Profiling

For each analytical dataset inspect:

- Number of rows
- Number of columns
- Data types
- Missing values
- Unique values
- Duplicate observations
- Numeric summaries
- Categorical distributions
- Date ranges

Typical pandas operations may include:

```python
df.shape
df.info()
df.describe()
df.isna().sum()
df.nunique()
```


# 9. Missing Value Analysis

Missingness should be analyzed rather than automatically removed.

For each relevant column determine:

- Missing count
- Missing percentage
- Business meaning
- Whether missingness is expected
- Whether treatment is required

Examples:

Customer DateOfBirth may legitimately be missing.

OrderID must not be missing.


# 10. Duplicate Analysis

Duplicates must be evaluated according to dataset grain.

Example:

Two identical-looking product purchases may be valid transactions.

Therefore duplicate detection should consider:

- Primary key
- Business key
- Analytical grain

Do not use `drop_duplicates()` without understanding why the records are duplicated.


# 11. Distribution Analysis

Analyze distributions for variables such as:

- Order value
- Quantity
- Product price
- Discount rate
- Gross margin
- Customer spend
- Purchase frequency
- Delivery time
- Return behavior
- Supplier lead time

Questions include:

- Is the distribution symmetric or skewed?
- Are there multiple groups?
- Are extreme values present?
- Is transformation useful for statistical modeling?


# 12. Customer Spend Distribution

Customer spend is expected to be right-skewed.

Most customers should generate moderate or low value.

A smaller number of customers should generate substantially higher value.

This pattern should be examined through:

- Histogram
- Box plot
- Quantiles
- Log-scale visualization where useful


# 13. Outlier Analysis

Outliers should be classified as:

## Valid Business Outlier

Example:

High-value customer.

Keep and analyze.


## Suspicious Observation

Example:

Unusually large discount.

Investigate.


## Invalid Observation

Example:

Impossible transaction quantity.

Should already have been rejected by the quality pipeline.


Potential methods:

- IQR
- Z-score where distributionally appropriate
- Percentiles
- Business thresholds
- Visual inspection


# 14. Univariate Analysis

Analyze individual variables independently.

Examples:

Customer:

- Age
- Acquisition channel
- Loyalty status

Products:

- Price
- Cost
- Margin
- Department

Orders:

- Order value
- Basket size
- Channel

Operations:

- Delivery time
- Return reason


# 15. Bivariate Analysis

Analyze relationships between two variables.

Examples:

- Discount vs units
- Discount vs margin
- Price vs demand
- Delivery time vs return rate
- Customer tenure vs spend
- Loyalty membership vs purchase frequency


Potential visuals:

- Scatter plots
- Box plots
- Grouped bar charts
- Violin plots where useful


# 16. Multivariate Analysis

Investigate interactions between multiple business dimensions.

Examples:

Revenue by:

Channel × Department

Margin by:

Category × Discount Band

Return rate by:

Channel × Category

Customer value by:

Loyalty × Acquisition Channel


# 17. Time-Series EDA

Explore:

- Daily sales
- Weekly patterns
- Monthly trends
- Annual trends
- Seasonality
- Promotional peaks
- Channel mix over time

Potential techniques:

- Rolling averages
- Resampling
- Seasonal comparison
- Year-over-year overlays


# 18. UAE Retail Seasonality

The analysis should investigate the synthetic seasonal patterns intentionally embedded in the generated data.

Examples may include:

- Ramadan-related patterns
- Eid periods
- Back-to-school
- November promotions
- UAE National Day period
- Year-end shopping

All findings must be described as synthetic-project findings, not claims about actual UAE retail behavior.


# 19. Geographic EDA

Compare:

- Dubai
- Abu Dhabi
- Sharjah
- Ajman
- Ras Al Khaimah
- Fujairah
- Umm Al Quwain

Metrics may include:

- Revenue
- Profit
- Customers
- AOV
- Category mix
- E-commerce usage
- Return rate
- Delivery time


# 20. Channel Analysis

Compare:

Physical Store

vs

E-commerce

Across:

- Revenue
- Growth
- AOV
- Product mix
- Margin
- Customer behavior
- Discounts
- Returns

Statistical testing should be used where a formal comparison is meaningful.


# 21. Product Analysis

Analyze:

- Revenue distribution
- Unit demand
- Profitability
- Margin
- Discount usage
- Returns
- Product growth
- Product contribution

Investigate whether:

High Revenue

necessarily implies:

High Profit.

It may not.


# 22. Customer Analysis

Customer-level analytical datasets may contain:

- Recency
- Frequency
- Monetary value
- Total orders
- Total units
- Revenue
- Profit
- AOV
- Tenure
- Discount behavior
- Return rate
- Channel mix
- Category diversity
- Loyalty membership

These features will support:

- RFM
- Segmentation
- Statistical analysis
- ML


# 23. Correlation Analysis

Potential numeric relationships:

- Price vs units
- Discount vs units
- Discount vs margin
- Order value vs returns
- Delivery time vs return outcome
- Frequency vs customer value

Methods may include:

Pearson correlation

for suitable linear continuous relationships.

Spearman correlation

for monotonic relationships or non-normal/skewed data.


# 24. Correlation Interpretation

Correlation coefficients must not be interpreted mechanically.

Analysis should consider:

- Direction
- Magnitude
- Statistical uncertainty
- Sample size
- Confounding
- Business relevance

Correlation does not establish causality.


# 25. Hypothesis Testing Framework

Every statistical test should follow:

1. Define business question.
2. Define population / sample.
3. Define metric.
4. State H0.
5. State H1.
6. Check assumptions.
7. Select test.
8. Choose significance level.
9. Calculate test statistic.
10. Calculate p-value.
11. Calculate confidence interval where appropriate.
12. Calculate effect size where appropriate.
13. Make statistical conclusion.
14. Translate into business interpretation.
15. Document limitations.


# 26. Significance Level

Default:

```text
alpha = 0.05
```

This should not be treated as a universal rule.

Business context and multiple-testing considerations may require different interpretation.


# 27. Confidence Intervals

Confidence intervals should be reported where meaningful.

A confidence interval communicates plausible effect magnitude more effectively than reporting only a p-value.

Typical level:

95%


# 28. Effect Size

Statistical significance alone is insufficient.

Effect size should be calculated where appropriate.

Potential measures:

- Cohen's d
- Difference in means
- Difference in proportions
- Relative lift
- Cramér's V

The choice depends on the test and variables.


# 29. Large Sample Warning

The final dataset may be very large.

With very large samples, very small effects may become statistically significant.

Therefore analysis must distinguish:

Statistical significance

from:

Practical business significance.


# 30. Candidate Hypothesis 1 — Channel AOV

Business Question:

Does average order value differ between e-commerce and physical stores?

H0:

Mean AOV is equal across channels.

H1:

Mean AOV differs across channels.

Potential methods:

- Independent-samples t-test
- Welch's t-test
- Non-parametric alternative if appropriate

Also report:

- Difference in means
- Confidence interval
- Effect size


# 31. Candidate Hypothesis 2 — Loyalty Behavior

Business Question:

Do loyalty members purchase more frequently than non-members?

H0:

Purchase frequency does not differ between the groups.

H1:

Purchase frequency differs.

Important:

An observed difference does not prove loyalty membership caused the behavior.


# 32. Candidate Hypothesis 3 — Return Rate by Channel

Business Question:

Is return behavior associated with sales channel?

Potential methods:

- Chi-square test
- Two-proportion test where appropriate

Variables:

Channel

Return outcome


# 33. Candidate Hypothesis 4 — Discount and Demand

Business Question:

Is discount level associated with higher quantity demand?

Possible approaches:

- Spearman correlation
- Regression
- Comparison across discount groups

Confounding factors such as:

- Product
- Category
- Promotion period

should be considered.


# 34. Candidate Hypothesis 5 — Delivery Delay and Returns

Business Question:

Are delayed deliveries associated with increased return probability?

Possible methods:

- Chi-square
- Two-proportion comparison
- Logistic regression later

Important:

Association does not automatically imply causation.


# 35. Candidate Hypothesis 6 — Supplier Differences

Business Question:

Do supplier lead times differ significantly?

Potential method:

ANOVA

If assumptions are unsuitable:

Appropriate non-parametric alternative.

Post-hoc testing may be required if comparing multiple suppliers/groups.


# 36. t-Test

Use where the research question involves comparing means between two groups and assumptions are sufficiently appropriate.

Before testing, inspect:

- Independence
- Distribution
- Variance behavior
- Outliers

Welch's t-test may be preferred when equal variance cannot be assumed.


# 37. ANOVA

Use when comparing a continuous outcome across more than two groups.

Example:

Delivery time across carrier groups.

If the overall test is significant, post-hoc analysis may be required to identify which groups differ.


# 38. Chi-Square Testing

Use for relationships between categorical variables.

Examples:

Channel × Return Outcome

Payment Method × Channel

Loyalty Status × Repeat Customer Status

Check expected cell counts before interpreting results.


# 39. Non-Parametric Testing

When assumptions for common parametric tests are poor, potential alternatives include:

- Mann–Whitney U
- Kruskal–Wallis

Tests should be selected based on the business question and data, not merely normality-test results.


# 40. Normality

With very large samples, formal normality tests can flag trivial deviations.

Therefore normality assessment may consider:

- Histogram
- Q-Q plot
- Skewness
- Sample size
- Robustness of selected method

Do not rely on a single normality p-value.


# 41. Multiple Comparisons

If many hypotheses are tested simultaneously, false-positive risk increases.

Where relevant, consider corrections such as:

- Bonferroni
- Holm

The project should avoid searching hundreds of hypotheses only for significant p-values.


# 42. Statistical Power

For key analyses, especially A/B testing, consider:

- Sample size
- Baseline rate
- Minimum detectable effect
- Significance level
- Statistical power

Detailed A/B methodology is documented separately.


# 43. Feature Engineering

Python may create reusable analytical features.

Customer examples:

- Recency
- Frequency
- Monetary
- TenureDays
- AvgOrderValue
- AvgDiscountRate
- ReturnRate
- EcommerceShare
- CategoryDiversity
- Recent90DayOrders
- Recent90DaySpend


Product examples:

- SalesVelocity
- RevenueContribution
- MarginRate
- ReturnRate
- DiscountDependency


# 44. Temporal Feature Engineering

For predictive analysis, features must be calculated relative to a defined cutoff date.

Example:

```text
Feature Window:
2024-01-01 → 2025-06-30

Prediction Window:
2025-07-01 → 2025-12-31
```

No prediction-window data may enter feature calculations.


# 45. Data Leakage Prevention

Prohibited examples:

- Using future orders to predict earlier customer inactivity.
- Using future returns in historical prediction features.
- Scaling or imputing using the complete dataset before train/test separation.
- Using target-derived fields as predictors.

Leakage checks should be explicit.


# 46. Visualization Standards

Charts should answer analytical questions.

Potential Python visuals:

- Histograms
- Box plots
- Violin plots
- Scatter plots
- Correlation heatmaps
- Time-series plots
- Cohort heatmaps
- Pareto charts
- Segment plots
- Distribution comparisons

Avoid unnecessary decorative visuals.


# 47. Chart Requirements

Important charts should include:

- Clear title
- Axis labels
- Units
- Legend where needed
- Appropriate number formatting
- Analytical context

AED should be clearly identified for monetary values.


# 48. Cohort Visualization

SQL may calculate the cohort-retention table.

Python can visualize it as a heatmap.

Example structure:

```text
Cohort    M0    M1    M2    M3
2024-01  100%   42%   31%   26%
2024-02  100%   44%   33%   28%
```

Values shown are illustrative only.


# 49. Pareto Visualization

Python should visualize customer and product concentration.

Typical axes:

X:

Cumulative entity percentage

Y:

Cumulative revenue/profit percentage

This helps identify concentration risk.


# 50. Statistical Result Format

Each formal test should produce a structured result containing:

- Analysis ID
- Business question
- Metric
- Groups
- Sample sizes
- H0
- H1
- Statistical test
- Test statistic
- P-value
- Confidence interval
- Effect size
- Statistical conclusion
- Business interpretation
- Limitations


# 51. Reconciliation with SQL

Python analytical totals must be checked against SQL control totals.

At minimum:

- Customers
- Orders
- Units
- Revenue
- COGS
- Profit
- Returns

Any material difference must be explained before proceeding.


# 52. Reproducibility

Analysis scripts should:

- Use deterministic random states where randomness exists.
- Read configuration from documented sources.
- Avoid hidden manual steps.
- Use reusable functions.
- Record analytical cutoffs.
- Record relevant package versions where useful.


# 53. Analytical Outputs

Reusable outputs may be exported to:

```text
data/reports/
```

Examples:

```text
customer_summary.csv
rfm_segments.csv
cohort_retention.csv
statistical_test_results.csv
product_analysis.csv
```

These are analytical exports.

SQL Server remains the primary source of trusted relational data.


# 54. Performance

Large tables should be filtered or aggregated in SQL before loading into pandas where appropriate.

Avoid:

```python
SELECT *
FROM dbo.OrderItems
```

for multi-million-row analysis when only a small aggregation or feature set is required.


# 55. EDA Deliverables

The EDA workstream should ultimately provide:

- Dataset profile
- Missing-value report
- Distribution analysis
- Outlier analysis
- Sales EDA
- Customer EDA
- Product EDA
- Channel EDA
- Geographic EDA
- Return EDA
- Operational EDA
- Time-series EDA
- Documented findings


# 56. Statistical Deliverables

The statistical workstream should include:

- Clearly defined hypotheses
- Assumption checks
- Appropriate tests
- Confidence intervals
- Effect sizes
- Practical interpretation
- Limitations

At least several tests should cover different statistical problem types rather than repeating the same test unnecessarily.


# 57. Relationship with A/B Testing

General statistical analysis is defined here.

The simulated experiment receives a dedicated document:

`13_AB_Testing_Report.md`

That document will specify:

- Experiment design
- Random assignment
- Primary metric
- Sample-size considerations
- Control and treatment
- Statistical test
- Effect estimate
- Business decision framework


# 58. Relationship with Segmentation

Customer feature exploration begins here.

Formal segmentation is documented separately in:

`14_Customer_Segmentation_Report.md`


# 59. Relationship with Machine Learning

EDA and statistics should inform ML rather than being skipped.

Examples:

EDA identifies:

- Skewed variables
- Important missingness
- Outliers
- Potential relationships
- Leakage risks

These findings influence:

- Feature engineering
- Model choice
- Evaluation design


# 60. Definition of Done

Python EDA and statistics are complete when:

- Data is primarily sourced from validated SQL outputs.
- Python and SQL control totals reconcile.
- Major distributions are understood.
- Outliers are investigated rather than blindly removed.
- Major business relationships are explored.
- Statistical tests begin with business hypotheses.
- Assumptions are checked.
- Confidence intervals are reported where useful.
- Effect sizes are considered.
- Statistical and practical significance are distinguished.
- Results are reproducible.
- Limitations are documented.


# 61. Next Step

The next document is:

`13_AB_Testing_Report.md`

It will define the synthetic experiment in detail, including:

- Business hypothesis
- Experimental unit
- Eligibility
- Randomization
- Control
- Treatment
- Primary metric
- Guardrail metrics
- Sample-size logic
- Statistical test
- Confidence intervals
- Effect size
- Decision rule
- Synthetic experiment limitations