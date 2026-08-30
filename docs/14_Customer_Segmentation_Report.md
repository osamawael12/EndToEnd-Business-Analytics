# Customer Segmentation Report

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the customer segmentation strategy for ERG.

The objective is to convert customer purchasing behavior into actionable groups that can support:

- CRM
- Retention
- Marketing
- Personalization
- Promotions
- Customer value management
- Churn prevention
- Cross-selling

The project will use two complementary approaches:

1. Business-rule segmentation using RFM.
2. Machine-learning segmentation using clustering.


# 2. Business Problem

ERG customers do not behave equally.

Customers differ in:

- Purchase frequency
- Spend
- Recency
- Average order value
- Product preferences
- Channel preference
- Discount sensitivity
- Return behavior
- Loyalty membership
- Customer tenure

Treating every customer identically may result in inefficient marketing and retention decisions.


# 3. Business Questions

The segmentation analysis should answer:

- Who are ERG's highest-value customers?
- Which customers purchase most frequently?
- Which customers are becoming inactive?
- Which customers are highly discount-sensitive?
- Which customers prefer premium products?
- Which customers mainly purchase online?
- Which customers purchase across both channels?
- Which groups have high return behavior?
- Which groups should receive retention campaigns?
- Which groups should receive premium offers?
- Which groups should receive reactivation campaigns?


# 4. Segmentation Architecture

The workflow is:

```text
SQL Server
    ↓
Customer-Level Feature Dataset
    ↓
Python Feature Validation
    ↓
Exploratory Analysis
    ↓
Feature Transformation
    ↓
Scaling
    ↓
Clustering
    ↓
Cluster Evaluation
    ↓
Customer Profiles
    ↓
Business Names
    ↓
Recommended Actions
```


# 5. Segmentation Approaches

## Approach A — RFM

Rule-based and easy to explain.

Uses:

- Recency
- Frequency
- Monetary


## Approach B — Behavioral Clustering

Uses a broader customer feature set and machine learning to discover groups from customer behavior.

The two approaches should be compared rather than assumed to produce identical segments.


# 6. RFM Segmentation

RFM measures:

## Recency

How recently the customer purchased.

Lower Recency is generally better.


## Frequency

How often the customer purchases.

Higher Frequency is generally better.


## Monetary

How much the customer spends.

Higher Monetary is generally better.


# 7. RFM Reference Date

RFM must use an explicit analysis date.

Example:

```text
Analysis Date:
2025-12-31
```

Recency:

```text
Analysis Date - Last Purchase Date
```

The final date will match the analytical dataset.


# 8. RFM Observation Window

Frequency and Monetary may use:

- Full customer history
or
- A defined recent observation window

The final implementation must state which approach is used.

A recent window may better represent current customer behavior.


# 9. RFM Scoring

Candidate approach:

Score each RFM component from:

```text
1 to 5
```

For Frequency and Monetary:

Higher value
→ Higher score

For Recency:

Lower number of days
→ Higher score


Potential SQL/Python technique:

Quantile-based scoring.


# 10. RFM Segments

Potential business segments include:

- Champions
- Loyal Customers
- Potential Loyalists
- Promising
- New Customers
- Need Attention
- At Risk
- Hibernating
- Lost

Exact rules will be documented during implementation.


# 11. Example RFM Interpretation

## Champions

Characteristics:

- Recent purchases
- High frequency
- High spend

Potential action:

- VIP benefits
- Early product access
- Personalized recommendations
- Retention protection


## Loyal Customers

Characteristics:

- Frequent purchasers
- Strong customer value

Potential action:

- Loyalty rewards
- Cross-selling
- Membership engagement


## Potential Loyalists

Characteristics:

- Relatively recent
- Moderate frequency
- Growing value

Potential action:

- Encourage next purchase
- Loyalty enrollment
- Personalized offers


## At Risk

Characteristics:

- Historically valuable
- Purchase frequency was meaningful
- Long time since last purchase

Potential action:

- Reactivation campaigns
- Personalized incentives
- Churn-prevention prioritization


## Lost / Hibernating

Characteristics:

- Long inactivity
- Weak recent engagement

Potential action:

- Lower-cost reactivation
- Suppression if response remains poor


# 12. Why RFM Is Not Enough

RFM does not directly capture:

- Return behavior
- Discount sensitivity
- Channel preference
- Product diversity
- Loyalty status
- Customer tenure
- Category preferences

Therefore a second behavioral segmentation approach will be evaluated.


# 13. Customer Feature Dataset

The clustering dataset should have:

Grain:

One row per eligible customer.

Potential features:

- RecencyDays
- OrderFrequency
- MonetaryValue
- GrossProfit
- AvgOrderValue
- AvgBasketUnits
- AvgDiscountRate
- DiscountedOrderShare
- ReturnRate
- CustomerTenureDays
- EcommerceOrderShare
- StoreOrderShare
- CategoryDiversity
- PremiumProductShare
- Recent90DayOrders
- Recent90DaySpend


# 14. Feature Selection

Features should be selected based on:

- Business relevance
- Data quality
- Redundancy
- Distribution
- Interpretability

More features do not automatically produce better segmentation.


# 15. Avoiding Redundant Features

Highly related variables may over-weight the same customer characteristic.

Example:

If both:

- Total Revenue
- Monetary Value
- Lifetime Spend

represent essentially the same concept, including all three may distort distance calculations.

Correlation and business meaning should be reviewed first.


# 16. Feature Distribution

Customer behavioral variables are likely to be skewed.

Examples:

- Monetary value
- Frequency
- AOV
- Customer profit

Potential transformations:

- `log1p`
- Winsorization where justified
- Robust transformations

Valid high-value customers should not be removed automatically.


# 17. Outlier Treatment

Outliers require careful treatment because K-Means is sensitive to extreme observations.

Potential strategy:

1. Identify extremes.
2. Validate that they are legitimate customers.
3. Compare clustering with and without transformation.
4. Avoid deleting valuable customers simply because they are unusual.


# 18. Missing Values

The clustering feature matrix must not contain unresolved missing values.

Potential strategies:

- Derive meaningful zero where business-correct.
- Median imputation where justified.
- Exclude feature if quality is poor.

Imputation rules must be documented.


# 19. Feature Scaling

Scaling is required because features use different units.

Example:

```text
Recency = days
Revenue = AED
ReturnRate = percentage
Orders = count
```

Without scaling, high-magnitude monetary values may dominate distance calculations.


Potential scalers:

- StandardScaler
- RobustScaler

The choice will depend on final distributions.


# 20. Candidate Clustering Algorithm

Primary candidate:

K-Means

Reasons:

- Easy to explain
- Efficient for portfolio-scale customer data
- Produces practical cluster assignments
- Suitable baseline for behavioral segmentation

Alternative algorithms may be evaluated only where useful.


# 21. Number of Clusters

The number of clusters (`k`) should not be chosen arbitrarily.

Evaluation may include:

- Elbow method
- Silhouette score
- Cluster sizes
- Cluster stability
- Business interpretability


# 22. Elbow Method

Evaluate within-cluster sum of squares across candidate values of `k`.

Example range:

```text
k = 2 through 10
```

The elbow is a diagnostic rather than an automatic decision rule.


# 23. Silhouette Score

Silhouette score measures how well observations fit their assigned cluster compared with neighboring clusters.

Range:

```text
-1 to +1
```

Higher is generally better.

However, the highest mathematical score does not automatically produce the most useful business segmentation.


# 24. Business Interpretability

A cluster solution should be rejected if management cannot meaningfully distinguish or act on the groups.

Final cluster count should balance:

- Statistical quality
- Stability
- Reasonable cluster sizes
- Business meaning


# 25. Cluster Stability

The project should investigate whether clusters remain reasonably stable when:

- Random initialization changes
- Data is resampled
- Small feature changes occur

Highly unstable clusters may not be reliable for business use.


# 26. K-Means Reproducibility

A fixed random state must be used.

Example:

```python
KMeans(
    n_clusters=k,
    random_state=42,
    n_init="auto"
)
```

The exact implementation depends on the installed scikit-learn version.


# 27. Cluster Profiling

After clustering, calculate cluster-level averages/medians for features such as:

- Customers
- Revenue
- Profit
- Orders
- Recency
- Frequency
- AOV
- Discount
- Returns
- E-commerce share
- Category diversity


# 28. Cluster Size

For each cluster report:

```text
Customer Count
Customer %
```

Very small clusters require investigation.

They may represent:

- Important niche group
- Extreme customers
- Poor clustering solution


# 29. Business Naming

Machine-generated labels such as:

```text
Cluster 0
Cluster 1
Cluster 2
```

are not sufficient for final reporting.

After profiling, clusters should receive descriptive business names.

Potential examples:

- High-Value Omnichannel Loyalists
- Digital Growth Customers
- Discount-Driven Regulars
- High-Return Shoppers
- Low-Engagement Customers
- Premium Occasional Buyers

Names must be based on actual cluster characteristics.


# 30. Example Action Framework

## High-Value Loyalists

Possible actions:

- Protect retention
- VIP benefits
- Personalized premium offers


## Digital Growth Customers

Possible actions:

- App engagement
- Cross-selling
- Loyalty conversion


## Discount-Driven Customers

Possible actions:

- Target promotions carefully
- Measure margin impact
- Avoid unnecessary discounts


## High-Return Customers

Possible actions:

- Investigate return reasons
- Improve product recommendations
- Monitor profitability


## Low-Engagement Customers

Possible actions:

- Low-cost reactivation
- Avoid excessive marketing spend


# 31. Cluster Profitability

Customer segments must not be judged on revenue alone.

For each cluster evaluate:

- Revenue
- Gross profit
- Margin
- Discount cost
- Return behavior

A high-revenue segment may not be the most profitable.


# 32. Channel Behavior

Analyze cluster preference across:

- Physical stores
- E-commerce
- Omnichannel

This supports channel-specific marketing strategies.


# 33. Category Preferences

For each cluster investigate:

- Preferred departments
- Preferred categories
- Product diversity
- Premium-product share

These patterns can support personalization.


# 34. Discount Sensitivity

Potential indicators:

- Average discount rate
- Discounted-order share
- Purchase behavior during promotions

This helps distinguish:

Value-driven

from:

Premium / less price-sensitive customers.


# 35. Return Behavior

Return rate should be profiled by cluster.

Questions:

- Which clusters return most frequently?
- Are high-return clusters still profitable?
- Are returns concentrated in certain categories?


# 36. RFM vs ML Clusters

The project should compare the two segmentation methods.

Example questions:

- Do Champions mostly appear in one ML cluster?
- Does clustering split high-value customers by channel preference?
- Does clustering reveal high-return behavior that RFM misses?

The methods are complementary.


# 37. Segment Validation Over Time

Where practical, segment behavior should be tested across time periods.

Questions:

- Do segment profiles remain similar?
- How frequently do customers move between segments?
- Are some segments transitional?


# 38. Segment Migration

A later extension may track movement such as:

```text
Potential Loyalist
        ↓
Loyal
        ↓
Champion
```

or:

```text
Champion
   ↓
At Risk
```

This can strengthen CRM analysis.


# 39. Statistical Comparison

After clusters are created, statistical tests may help evaluate differences across segments.

Examples:

- Spend differences
- Return-rate differences
- Channel-use differences

Statistical significance should not replace business profiling.


# 40. Visualization

Potential segmentation visuals:

- Cluster size bar chart
- Cluster profile heatmap
- Revenue vs frequency scatter
- Recency vs monetary scatter
- PCA visualization
- Radar chart where readable
- RFM segment distribution


# 41. PCA

Principal Component Analysis may be used for visualization of high-dimensional clusters.

PCA is not required to define the clusters.

If used, explained variance should be documented.


# 42. SQL Responsibilities

SQL Server should prepare reliable customer-level aggregates.

Potential source:

```text
dbo.vw_CustomerSummary
```

or dedicated analytical query output.

SQL calculations may include:

- Orders
- Revenue
- Profit
- Recency
- Returns
- Discount behavior
- Channel behavior


# 43. Python Responsibilities

Primary file:

```text
python/analytics/segmentation.py
```

Notebook:

```text
notebooks/04_Segmentation.ipynb
```

Python handles:

- Feature analysis
- Transformation
- Scaling
- Clustering
- Cluster evaluation
- Profiling
- Visualization


# 44. Power BI Responsibilities

Power BI may display:

- RFM segments
- ML customer segments
- Segment revenue
- Segment profit
- Segment size
- Segment behavior
- Recommended actions


# 45. Streamlit Responsibilities

The SQL analytics application may allow users to:

- Select a segment
- View customer profiles
- Compare segments
- Download segment-level outputs

A future application feature may score/assign customers using the approved segmentation pipeline where technically appropriate.


# 46. Reconciliation

Customer counts must reconcile.

Example:

```text
Eligible Customer Population
=
Sum of Customers Across Clusters
```

Unless documented exclusions exist.

Revenue/profit attributed to segments must reconcile with the eligible customer population.


# 47. Segment Exclusions

Potential exclusions from clustering may include:

- Customers with no completed purchases
- Customers without sufficient behavioral history
- Invalid records

Exclusion rules must be explicit.


# 48. Avoiding Leakage

If segments are later used as ML features, cluster assignment must respect the prediction timeframe.

Future customer behavior must not be used to assign a historical customer segment.


# 49. Output Dataset

Potential output:

```text
data/reports/customer_segments.csv
```

Example columns:

```text
CustomerID
RFMScore
RFMSegment
MLCluster
MLSegmentName
AnalysisDate
ModelVersion
```


# 50. Segmentation Artifact

If a clustering model needs to be reused, save:

- Feature list
- Transformations
- Scaler
- Clustering model
- Segment mapping
- Analysis date
- Version

Potential location:

```text
models/artifacts/
```


# 51. Limitations

The final report must acknowledge:

- Data is synthetic.
- Clusters depend on selected features.
- K-Means assumes distance-based structure.
- Business names are analyst interpretations.
- Segments can change over time.
- Clustering does not prove causal behavior.


# 52. Final Results Template

This section will be completed after implementation.

## Selected Features

TBD


## Selected Transformation

TBD


## Selected Scaler

TBD


## Selected Number of Clusters

TBD


## Silhouette Score

TBD


## Final Segments

TBD


## Key Segment Profiles

TBD


## Recommended Actions

TBD


# 53. Definition of Done

Customer segmentation is complete when:

- Customer-level data reconciles with SQL.
- RFM is implemented.
- RFM rules are documented.
- Clustering features have business justification.
- Feature distributions are evaluated.
- Scaling is applied appropriately.
- Multiple candidate cluster counts are considered.
- Cluster quality is evaluated.
- Cluster stability is reviewed.
- Segments receive meaningful business names.
- Revenue and profitability are analyzed by segment.
- Recommended actions are defined.
- RFM and ML segmentation are compared.
- Limitations are documented.


# 54. Next Step

The next document is:

`15_ML_Model_Card.md`

It will define the predictive machine-learning workstream, including:

- Selected business prediction problem
- Prediction target
- Observation window
- Prediction window
- Features
- Leakage prevention
- Train/validation/test design
- Baseline model
- Candidate models
- Evaluation metrics
- Business threshold
- Interpretation
- Model artifact
- Limitations