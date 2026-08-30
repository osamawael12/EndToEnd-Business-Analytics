# SQL Analysis Documentation

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the SQL analytical workstream for the ERG project.

SQL Server will be used not only for data storage, but also as a core analytical engine for:

- Data validation
- KPI calculations
- Sales analysis
- Profitability
- Customer analytics
- Product analytics
- Store and geographic analysis
- Marketing
- Promotions
- Returns
- Inventory
- Procurement
- Supplier performance
- Fulfillment
- Reconciliation

The SQL analytical layer will provide trusted outputs for downstream tools such as Power BI and Streamlit.


# 2. SQL Analysis Principles

SQL analysis must follow these principles:

1. Every major query should answer a documented business question.
2. KPI formulas must match `04_KPI_Definitions.md`.
3. Table grain must be respected.
4. Joins must not duplicate commercial values.
5. Returned merchandise must be treated consistently.
6. Cancelled orders must be handled according to KPI definitions.
7. Analytical logic should be reusable where appropriate.
8. Important results must be reconcilable.


# 3. SQL Skill Coverage

The project should demonstrate practical use of:

- SELECT
- WHERE
- GROUP BY
- HAVING
- ORDER BY
- CASE WHEN
- INNER JOIN
- LEFT JOIN
- Self joins where justified
- Subqueries
- Correlated subqueries where appropriate
- CTEs
- Recursive CTEs where justified
- Temporary tables where useful
- Window functions
- Ranking
- LAG
- LEAD
- Running totals
- Moving averages
- Conditional aggregation
- Date functions
- NULL handling
- Set operations
- Views
- Stored procedures
- Parameters
- Index-aware querying


# 4. Data Quality Analysis

SQL Server will independently validate the loaded dataset.

Planned checks include:

- Row counts
- NULL analysis
- Duplicate identifiers
- Referential integrity
- Invalid quantities
- Invalid prices
- Invalid discounts
- Financial reconciliation
- Invalid dates
- Return reconciliation
- Inventory-location validation
- Procurement validation

Main script:

`sql/05_data_quality.sql`


# 5. Commercial Control Totals

Before advanced analysis, SQL must calculate trusted control totals.

Examples:

- Total customers
- Total completed orders
- Total order items
- Total units sold
- Gross sales
- Discount amount
- Net revenue before returns
- COGS
- Gross profit
- Returned units
- Returned sales value
- Net revenue after returns

These values become reference points for other tools.


# 6. Sales Overview Analysis

SQL should answer:

- What is total revenue?
- How many orders were completed?
- How many units were sold?
- How many customers purchased?
- What is average order value?
- What is average selling price?

Results should support filtering or grouping by:

- Date
- Emirate
- Store
- Channel
- Department
- Category
- Brand
- Product


# 7. Time-Based Sales Analysis

Analyze performance by:

- Day
- Week
- Month
- Quarter
- Year

Required calculations include:

- Monthly revenue
- Monthly profit
- Monthly orders
- Monthly customers
- Monthly units
- Average order value


# 8. Growth Analysis

SQL should calculate:

- Month-over-Month growth
- Quarter-over-Quarter growth
- Year-over-Year growth

Candidate technique:

`LAG()`


Conceptual example:

```sql
LAG(Revenue) OVER (
    ORDER BY YearMonth
)
```


Growth formula:

```text
(Current Value - Previous Value)
/
Previous Value
```


# 9. Running Totals

Calculate cumulative metrics such as:

- YTD revenue
- YTD profit
- Cumulative customers where appropriate

Candidate technique:

```sql
SUM(Revenue) OVER (
    PARTITION BY Year
    ORDER BY Date
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
)
```


# 10. Moving Averages

Use moving averages to smooth short-term variation.

Potential metrics:

- 7-day revenue moving average
- 30-day revenue moving average
- 3-month sales moving average

Candidate technique:

Window frames.


# 11. Emirate Analysis

Analyze:

- Revenue by emirate
- Profit by emirate
- Customers by emirate
- Orders by emirate
- AOV by emirate
- Growth by emirate
- Return rate by emirate
- Delivery performance by emirate

Important:

Geographic meaning must be explicit.

Examples:

- Store emirate
- Billing emirate
- Shipping emirate

These must not be mixed without documentation.


# 12. Store Analysis

Analyze physical stores by:

- Revenue
- Gross profit
- Margin
- Orders
- Units
- Customers
- AOV
- Growth
- Return rate

Use ranking to identify:

- Top stores
- Bottom stores
- Fastest-growing stores
- Declining stores


Candidate technique:

```sql
RANK()
DENSE_RANK()
ROW_NUMBER()
```


# 13. Channel Analysis

Compare:

- Physical Store
- E-commerce

Metrics:

- Revenue share
- Order share
- Customer share
- AOV
- Profit
- Margin
- Growth
- Return rate

Analyze how channel mix changes over time.


# 14. Product Hierarchy Analysis

Support analysis through:

Department
→ Category
→ Subcategory
→ Brand
→ Product

Metrics:

- Revenue
- Units
- Profit
- Margin
- Customers
- Orders
- Growth
- Return rate


# 15. Product Ranking

Identify:

- Top products by revenue
- Top products by profit
- Top products by units
- Bottom products
- High-revenue / low-margin products
- High-return products
- Declining products


# 16. Contribution Analysis

Calculate contribution percentages.

Example:

```text
Product Revenue Contribution =
Product Revenue / Total Revenue
```

Apply to:

- Products
- Categories
- Brands
- Stores
- Customers
- Suppliers


Candidate SQL technique:

Window aggregation.


# 17. Pareto Analysis

Determine how concentrated company performance is.

Questions:

- What percentage of products generates 80% of revenue?
- What percentage of customers generates 80% of revenue?
- What percentage of stores generates most profit?

Process:

1. Aggregate entity value.
2. Rank descending.
3. Calculate cumulative value.
4. Calculate cumulative percentage.
5. Identify concentration threshold.

Main scripts may include:

`sql/06_analysis_queries.sql`

and specialized customer/product analysis scripts.


# 18. Customer Overview

Analyze:

- Total purchasing customers
- New customers
- Repeat customers
- One-time customers
- Orders per customer
- Revenue per customer
- Profit per customer
- Customer tenure


# 19. Customer First Purchase

For each customer determine:

- First completed order date
- First channel
- First store where relevant
- First purchase value
- Acquisition relationship where applicable

Candidate techniques:

- MIN()
- ROW_NUMBER()


# 20. Repeat Purchase Analysis

Determine:

- Customers with 1 order
- Customers with 2 orders
- Customers with 3–5 orders
- Customers with 6+ orders

Analyze repeat behavior by:

- Acquisition channel
- Emirate
- Loyalty membership
- First purchase channel


# 21. RFM Analysis

Main script:

`sql/07_rfm_analysis.sql`

For every eligible customer calculate:

## Recency

Days since last completed purchase relative to a defined analysis date.

## Frequency

Number of completed orders during the observation period.

## Monetary

Customer net revenue during the observation period.


Then assign R/F/M scores.

Candidate techniques:

- DATEDIFF
- COUNT DISTINCT
- SUM
- NTILE
- CASE


Potential segments:

- Champions
- Loyal
- Potential Loyalists
- Promising
- Need Attention
- At Risk
- Lost


# 22. Cohort Analysis

Main script:

`sql/08_cohort_retention.sql`

Customers will be grouped by first-purchase cohort.

Example:

```text
Customer first purchased:
2024-03

Cohort:
2024-03
```

Then calculate activity in:

Month 0

Month 1

Month 2

Month 3

...


Outputs should support cohort retention heatmaps in Python, Excel, or Power BI.


# 23. Retention Analysis

Calculate:

- Cohort size
- Returning customers
- Retention %
- Repeat purchase behavior

Analyze retention by:

- Acquisition channel
- First purchase channel
- Loyalty membership
- Customer geography


# 24. Customer Inactivity

At an approved analysis date, calculate:

- Days since last purchase
- Customer historical frequency
- Customer historical spend
- Recent activity trend

This analysis will later help define the ML customer-inactivity target.


# 25. Customer Value Analysis

Main script:

`sql/09_customer_analytics.sql`

Calculate customer-level features such as:

- Lifetime revenue
- Lifetime profit
- Orders
- Units
- AOV
- Recency
- Purchase frequency
- Return rate
- Discount usage
- Channel mix
- Category diversity


These features may later support segmentation and ML.


# 26. Customer Pareto Analysis

Rank customers by revenue and profit.

Calculate:

- Customer contribution %
- Cumulative contribution %
- Customer cumulative population %

Determine how concentrated customer value is.


# 27. Loyalty Analysis

Compare loyalty members vs non-members on:

- Purchase frequency
- AOV
- Revenue
- Profit
- Retention
- Return behavior

Important:

SQL can show association.

It should not automatically claim that loyalty membership caused the difference.


# 28. Basket Analysis Preparation

SQL should prepare order-product combinations for product affinity analysis.

Questions:

- Which products appear together?
- Which categories appear together?
- How often does each pair occur?

SQL may generate product pairs using a self-join at OrderID level.

Advanced association-rule metrics may be calculated in Python.


# 29. Discount Analysis

Analyze:

- Average discount
- Discount distribution
- Revenue by discount band
- Units by discount band
- Profit by discount band
- Margin by discount band
- Return rate by discount band

Possible bands:

- No Discount
- 0–5%
- 5–10%
- 10–20%
- 20–30%
- 30%+


# 30. Promotion Analysis

Analyze:

- Promotion revenue
- Promotion units
- Promotion orders
- Promotion profit
- Promotion margin
- Customer participation

Compare:

Promotional vs non-promotional transactions.

Important:

Simple comparison does not prove causal promotional uplift.


# 31. Marketing Campaign Analysis

Main script:

`sql/11_marketing_analytics.sql`

Calculate:

- Campaign reach
- Exposed customers
- Conversions
- Conversion rate
- Campaign revenue
- Campaign profit
- Campaign cost
- ROMI

Analyze by:

- Campaign
- Marketing channel
- Campaign type
- Time


# 32. A/B Testing SQL Support

SQL prepares the experiment dataset.

For control and treatment calculate:

- Eligible customers
- Exposed customers
- Conversions
- Conversion rate
- Revenue where relevant

Statistical significance testing will primarily be performed in Python.

SQL output must preserve clean group definitions.


# 33. Return Analysis

Analyze:

- Returned units
- Return rate
- Return value
- Return reasons
- Product return rates
- Category return rates
- Brand return rates
- Channel return rates
- Customer return behavior
- Supplier-related quality indicators


Important denominator rule:

Return-rate calculations must use eligible sold units/revenue and avoid duplicated return joins.


# 34. Returns & Profitability

Evaluate:

- Revenue before returns
- Returned value
- Revenue after returns
- Profit before returns
- Profit after returns

Identify products with:

High revenue
+
High returns
+
Weak post-return profitability.


# 35. Inventory Analysis

Analyze:

- On-hand quantity
- Available quantity
- Inventory value
- Low-stock products
- Out-of-stock products
- Safety-stock breaches
- Reorder-point breaches


# 36. Inventory Turnover

Where the required data supports it:

```text
Inventory Turnover =
COGS / Average Inventory Value
```

Analysis may be performed by:

- Product
- Category
- Store
- Warehouse


# 37. Slow-Moving Inventory

Identify products with:

- High inventory
- Low recent sales velocity

Potential measures:

- Units sold in last 30/60/90 days
- Current available stock
- Estimated days of supply

Thresholds must be documented.


# 38. Stockout Analysis

Analyze:

- Number of stockout observations
- Stockout frequency
- Products frequently unavailable
- Locations with frequent stockouts

Connect stockouts with:

- Demand
- Supplier delays
- Reorder settings


# 39. Supplier Analysis

Analyze suppliers by:

- Procurement spend
- Products supplied
- Purchase orders
- Lead time
- On-time performance
- Received quantity
- Rejected quantity

Rank suppliers using appropriate metrics.


# 40. Procurement Analysis

Analyze:

- Purchase order value
- Ordered quantity
- Received quantity
- Partial receipts
- Outstanding quantity
- Supplier concentration
- Procurement trend


# 41. Supplier Lead-Time Analysis

Calculate actual lead time.

Conceptually:

```text
Receipt Date - Purchase Order Date
```

For partial receipts, analysis should distinguish between metrics such as:

- First receipt
- Final receipt
- Weighted receipt performance

where useful.


# 42. Supplier Quality Analysis

Analyze:

- Rejected goods
- Rejection rate
- Product returns linked to supplier-provided products where traceability supports the interpretation

Avoid causal claims unsupported by the data.


# 43. Payment Analysis

Analyze:

- Payment attempts
- Successful attempts
- Failed attempts
- Failure rate
- Refund transactions
- Payment-method mix
- Payment behavior by channel
- Payment behavior by order value

Important:

Payment amount aggregation must account for payment status.


# 44. Fulfillment Analysis

Analyze e-commerce shipments by:

- Shipped orders
- Delivery time
- On-time rate
- Delayed rate
- Carrier
- Emirate
- Period


# 45. Carrier Analysis

Compare carriers on:

- Shipment volume
- Average delivery time
- On-time delivery %
- Delay rate
- Delivery attempts

Identify strong and weak operational performance.


# 46. Delivery & Customer Behavior

Prepare SQL outputs to investigate relationships between:

Delivery delays

and:

- Returns
- Future customer activity
- Repeat purchases

Statistical or predictive analysis may later be performed in Python.


# 47. Anomaly Identification

SQL should identify suspicious patterns such as:

- Extremely large orders
- Extreme discounts
- High-return customers
- Unusual product quantities
- Very long delivery delays
- Unexpected negative margins

These records should be investigated, not automatically deleted.


# 48. CASE WHEN Usage

CASE expressions will be used for business classifications such as:

- Discount bands
- Customer activity groups
- Margin bands
- Inventory status
- Delivery status
- Product performance groups

Example:

```sql
CASE
    WHEN AvailableQuantity = 0 THEN 'Out of Stock'
    WHEN AvailableQuantity <= ReorderPoint THEN 'Reorder'
    ELSE 'Healthy'
END
```


# 49. CTE Usage

CTEs will be used to break complex analyses into understandable stages.

Examples:

```text
SalesBase
→ CustomerMetrics
→ RankedCustomers
→ CumulativeContribution
```

CTEs should improve readability rather than being added only to demonstrate syntax.


# 50. Window Function Coverage

The project should demonstrate:

`ROW_NUMBER()`

For first/last transaction identification.


`RANK()` / `DENSE_RANK()`

For performance rankings.


`LAG()`

For previous-period comparison.


`LEAD()`

Where future/next-event comparison is analytically useful.


`SUM() OVER()`

For running totals and contribution.


`AVG() OVER()`

For moving averages.


`NTILE()`

Potentially for RFM scoring or distribution groups.


# 51. Views

Main script:

`sql/13_views.sql`

Potential reusable views:

- dbo.vw_SalesDetail
- dbo.vw_DailySales
- dbo.vw_MonthlySales
- dbo.vw_CustomerSummary
- dbo.vw_ProductPerformance
- dbo.vw_StorePerformance
- dbo.vw_ReturnAnalysis
- dbo.vw_InventoryStatus
- dbo.vw_SupplierPerformance
- dbo.vw_CampaignPerformance
- dbo.vw_FulfillmentPerformance


# 52. View Grain Documentation

Every analytical view must state its grain.

Example:

`dbo.vw_SalesDetail`

Grain:

One row per OrderItem.


`dbo.vw_CustomerSummary`

Grain:

One row per Customer.


`dbo.vw_ProductPerformance`

Grain:

One row per Product for the defined aggregation period.


This prevents incorrect downstream joins.


# 53. Stored Procedures

Main script:

`sql/14_stored_procedures.sql`

Candidate procedures:

- dbo.usp_GetSalesPerformance
- dbo.usp_GetCustomerProfile
- dbo.usp_GetProductPerformance
- dbo.usp_GetStorePerformance
- dbo.usp_GetInventoryRisk

Potential parameters:

- StartDate
- EndDate
- EmirateID
- StoreID
- ChannelID
- CategoryID


# 54. Streamlit SQL Support

The SQL Streamlit application should primarily consume:

- Trusted views
- Parameterized analytical queries
- Stored procedures where useful

The application should not duplicate major KPI definitions unnecessarily in Python.


# 55. Power BI SQL Support

Power BI may connect to relational tables and/or selected analytical views depending on the final semantic-model design.

SQL control calculations will be used to validate DAX measures.


# 56. Reconciliation

Main script:

`sql/15_reconciliation.sql`

The SQL reconciliation layer should expose control metrics including:

- Customer count
- Order count
- Order-item count
- Units
- Gross sales
- Discount
- Net sales
- COGS
- Gross profit
- Returned units
- Returned value

These values become test targets for downstream tools.


# 57. Query Performance

Analytical SQL should be evaluated for:

- Logical correctness
- Join behavior
- Row multiplication
- Scan volume
- Index usage
- Execution time

Optimization should occur after correctness is established.


# 58. Common SQL Risks to Avoid

## Double Counting

Joining Orders → OrderItems → Payments may multiply sales when an order has multiple payment events.


## Return Duplication

Joining OrderItems directly to multiple Returns can duplicate original sales values.


## Shipment Duplication

An order may have multiple shipments.


## Incorrect Distinct Usage

`DISTINCT` should not be used to hide an incorrect join.


## Current Master Data Used Historically

Historical sales must use transaction-level:

- UnitSellingPrice
- UnitCost

rather than current Product price/cost.


# 59. SQL Documentation Standard

Important analytical queries should include comments describing:

- Business question
- Grain
- Tables used
- Filters
- Metric definition
- Important assumptions

Example:

```sql
/*
Business Question:
Which products generate high revenue but weak margin?

Grain:
One row per Product.

Includes:
Completed orders.

Metric Definition:
Uses transaction-time UnitCost and NetSalesAmount.
*/
```


# 60. SQL Analysis Script Mapping

```text
05_data_quality.sql
→ Data quality and validation

06_analysis_queries.sql
→ Core sales, time, store, channel and contribution analysis

07_rfm_analysis.sql
→ RFM scoring and customer segments

08_cohort_retention.sql
→ Cohorts and retention

09_customer_analytics.sql
→ Customer value and behavior

10_product_analytics.sql
→ Product, brand, category, basket and Pareto analysis

11_marketing_analytics.sql
→ Campaigns, promotions and A/B preparation

12_profitability_analysis.sql
→ Margin, discount, returns and profitability

13_views.sql
→ Reusable analytical datasets

14_stored_procedures.sql
→ Parameterized reusable analytics

15_reconciliation.sql
→ Control totals and cross-tool validation
```


# 61. Definition of SQL Analysis Success

The SQL workstream is considered successful when:

- Approved business questions have SQL-supported answers.
- KPI definitions are implemented consistently.
- Advanced SQL patterns are used where they add analytical value.
- Customer RFM is reproducible.
- Cohort retention is reproducible.
- Product and customer Pareto analysis is available.
- Profitability accounts correctly for transaction economics.
- Returns do not create duplicated sales.
- Inventory and supplier analysis are supported.
- Analytical views have documented grains.
- SQL control totals reconcile with Python.
- Power BI and Streamlit can consume trusted SQL outputs.


# 62. Next Step

The next document is:

11_Excel_Analysis_Guide.md

It will define how Excel will be used as a complete analytical workstream, including:

- SQL Server connection
- Power Query
- Data modeling
- Formulas
- PivotTables
- Statistical analysis
- What-If analysis
- Forecasting
- Management dashboard
- SQL reconciliation

SQL implementation itself will begin later from the approved database design and analytical specifications.