# Excel Analysis Guide

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines how Microsoft Excel will be used as a complete business analytics workstream within the ERG project.

Excel will demonstrate:

- SQL Server connectivity
- Power Query
- Data cleaning and transformation
- Business formulas
- PivotTables
- PivotCharts
- Statistical analysis
- What-If analysis
- Forecasting
- Management reporting
- Interactive dashboards
- Reconciliation with SQL Server

Excel is an analytical layer, not the primary data store.

SQL Server remains the trusted persistent source of data.


# 2. Workbook

Planned workbook:

`excel/Analytics_Workbook.xlsx`

The workbook should be organized so another analyst can understand:

- Data sources
- Transformations
- Calculations
- Analysis
- Assumptions
- Outputs


# 3. Data Source

Primary source:

Microsoft SQL Server

Database:

BusinessAnalyticsDB

Schema:

dbo

Excel should primarily connect to SQL Server using Power Query.

CSV files may be used only for specific demonstrations or offline portability where required.


# 4. Data Volume Strategy

The final SQL database may contain millions of rows.

Therefore, Excel worksheets should not be used to import every transactional row unnecessarily.

Preferred approaches:

- SQL analytical views
- Filtered SQL queries
- Power Query
- Data Model / Power Pivot where appropriate
- Aggregated datasets

Large datasets should be reduced to the analytical grain required by each Excel analysis.


# 5. Planned Workbook Structure

Suggested sheets:

```text
00_README
01_Control
02_KPI_Summary
03_Sales
04_Profitability
05_Customers
06_RFM
07_Products
08_Stores
09_Marketing
10_AB_Test
11_Returns
12_Inventory
13_Suppliers
14_Fulfillment
15_Statistics
16_Forecasting
17_What_If
18_Dashboard
PQ_Reference
```

The exact workbook structure may evolve during implementation.


# 6. README Sheet

The workbook should include a README sheet documenting:

- Workbook purpose
- SQL Server source
- Refresh instructions
- Major sheets
- KPI conventions
- Analysis period
- Last refresh date
- Important assumptions

This makes the workbook understandable without external explanation.


# 7. Control Sheet

The Control sheet will contain SQL reference values used for reconciliation.

Examples:

- Customers
- Orders
- Units sold
- Gross sales
- Discount amount
- Net revenue
- COGS
- Gross profit
- Returned units
- Returned value

Excel calculations must reconcile with these controls.


# 8. Power Query

Power Query will be used for:

- SQL Server connections
- Selecting required columns
- Filtering
- Data-type management
- Renaming fields
- Merging datasets
- Conditional columns
- Custom columns
- Handling selected missing values
- Refreshable transformations


# 9. Power Query Principles

Transformations should be:

- Reproducible
- Documented
- Minimal where SQL already provides trusted logic
- Appropriate to the business question

Critical business logic should not be inconsistently recreated in multiple tools.


# 10. SQL Views for Excel

Potential SQL sources include:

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

The final selection will depend on each workbook analysis.


# 11. Formula Coverage

The workbook should demonstrate useful Excel formulas where appropriate.

Examples:

- XLOOKUP
- INDEX
- MATCH
- XMATCH
- SUMIFS
- COUNTIFS
- AVERAGEIFS
- IF
- IFS
- IFERROR
- FILTER
- SORT
- UNIQUE
- LET
- Date functions
- Text functions

Formulas should solve analytical problems rather than being included only to demonstrate syntax.


# 12. Named Ranges

Important assumptions used in scenario models may use named ranges.

Examples:

- Price_Change
- Cost_Change
- Volume_Change
- Discount_Change
- Retention_Change

This improves model readability.


# 13. Sales Analysis

Excel should analyze:

- Revenue
- Orders
- Units
- Customers
- AOV
- Average selling price

By:

- Month
- Year
- Emirate
- Store
- Channel
- Department
- Category
- Brand


# 14. Trend Analysis

Planned outputs:

- Monthly revenue trend
- Monthly profit trend
- Order trend
- Customer trend
- E-commerce share trend

Possible calculations:

- MoM growth
- YoY growth
- Rolling averages


# 15. Profitability Analysis

Analyze:

- Gross sales
- Discounts
- Net revenue
- COGS
- Gross profit
- Gross margin

By:

- Product
- Category
- Brand
- Store
- Channel
- Customer segment


# 16. Margin Analysis

Products or transactions may be grouped into margin bands.

Example:

```text
Negative Margin
0–10%
10–20%
20–30%
30–40%
40%+
```

Analyze:

- Revenue by margin band
- Orders by margin band
- Profit by margin band


# 17. Discount Analysis

Analyze:

- Average discount
- Discount amount
- Revenue by discount level
- Units by discount level
- Profit by discount level
- Margin by discount level

Potential bands:

```text
No Discount
0–5%
5–10%
10–20%
20–30%
30%+
```

Visual analysis may help show the trade-off between volume and margin.


# 18. Customer Analysis

Analyze:

- Customers
- New customers
- Repeat customers
- Orders per customer
- Revenue per customer
- Customer profit
- AOV
- Customer contribution


# 19. RFM Analysis

Excel should consume SQL-generated or reconciled RFM outputs.

Fields:

- CustomerID
- Recency
- Frequency
- Monetary
- R Score
- F Score
- M Score
- RFM Segment

Analysis:

- Customer count by segment
- Revenue by segment
- Profit by segment
- AOV by segment

Potential charts:

- Segment distribution
- Segment revenue
- Segment value comparison


# 20. Customer Pareto Analysis

Build an 80/20-style customer contribution analysis.

Process:

1. Rank customers by revenue.
2. Calculate cumulative revenue.
3. Calculate cumulative revenue %.
4. Calculate cumulative customer %.
5. Plot a Pareto-style chart.

This shows customer-value concentration.


# 21. Product Analysis

Analyze:

- Product revenue
- Product units
- Product profit
- Product margin
- Product growth
- Product return rate

Identify:

- Top products
- Bottom products
- High-revenue / low-margin products
- High-return products
- Slow-moving products


# 22. Product Pareto

Perform contribution analysis for:

- Products
- Categories
- Brands

Questions:

- What percentage of products generates most revenue?
- Is profit concentrated more strongly than sales?
- Which brands dominate performance?


# 23. Store Analysis

Analyze stores using:

- Revenue
- Profit
- Margin
- Orders
- Customers
- AOV
- Growth
- Returns

Create store ranking and comparison outputs.


# 24. Marketing Analysis

Analyze:

- Campaign reach
- Conversion
- Revenue
- Profit
- Campaign cost
- ROMI

Compare:

- Campaign types
- Marketing channels
- Acquisition sources


# 25. A/B Testing

Excel should include a transparent version of the simulated A/B analysis.

Display:

- Control sample size
- Treatment sample size
- Control conversions
- Treatment conversions
- Control conversion rate
- Treatment conversion rate
- Absolute lift
- Relative lift

Where appropriate, Excel statistical functions or Data Analysis ToolPak may be used to demonstrate hypothesis testing.

The primary formal statistical implementation will also be independently reproduced in Python.


# 26. Descriptive Statistics

Calculate for appropriate variables:

- Count
- Mean
- Median
- Minimum
- Maximum
- Quartiles
- Variance
- Standard deviation
- Interquartile range

Example variables:

- Order value
- Customer spend
- Discount
- Margin
- Delivery time


# 27. Correlation Analysis

Investigate relationships such as:

- Discount vs units
- Discount vs margin
- Delivery time vs return behavior
- Customer frequency vs value

Important:

Correlation does not establish causation.


# 28. Statistical Tests

Depending on variable structure, Excel may demonstrate:

- t-test
- ANOVA
- Chi-square
- Confidence intervals

Examples:

- Compare AOV between channels.
- Compare means across customer groups.
- Test association between categorical variables.

Every test must begin with a business hypothesis.


# 29. Returns Analysis

Analyze:

- Returned units
- Return rate
- Returned value
- Return reason
- Return rate by product
- Return rate by category
- Return rate by channel

Potential charts:

- Return reason bar chart
- Category return-rate comparison
- Product return Pareto


# 30. Inventory Analysis

Analyze:

- Available stock
- Inventory value
- Out-of-stock products
- Low-stock products
- Slow-moving stock
- Inventory turnover where supported

Potential output:

Inventory risk matrix.


# 31. Inventory Risk Matrix

Products may be plotted based on:

X-axis:

Sales velocity

Y-axis:

Inventory quantity/value

Possible interpretation:

High Demand + Low Stock
→ Stockout Risk

Low Demand + High Stock
→ Excess Inventory

High Demand + High Stock
→ Healthy / Monitor

Low Demand + Low Stock
→ Low Priority


# 32. Supplier Analysis

Analyze:

- Procurement spend
- Lead time
- On-time delivery
- Received quantity
- Rejected quantity
- Supplier concentration

Build supplier scorecards where useful.


# 33. Fulfillment Analysis

Analyze:

- Average delivery time
- On-time rate
- Delayed deliveries
- Carrier performance
- Delivery performance by emirate


# 34. PivotTables

PivotTables should be heavily used for flexible business analysis.

Examples:

Revenue by:

```text
Rows:
Department → Category

Columns:
Year

Values:
Revenue
Profit
Margin
```


Store analysis:

```text
Rows:
Emirate → Store

Values:
Revenue
Orders
AOV
Profit
```


# 35. PivotCharts

Candidate charts:

- Line chart
- Column chart
- Bar chart
- Combo chart
- Scatter plot
- Waterfall
- Pareto
- Heatmap through conditional formatting

Chart type should match the business question.


# 36. Conditional Formatting

Use conditional formatting for:

- Negative margins
- High return rates
- Low inventory
- Strong/weak growth
- Supplier performance
- Cohort retention

Avoid decorative formatting without analytical meaning.


# 37. Forecasting

Excel should demonstrate at least one forecasting approach.

Potential methods:

- Moving average
- Trend analysis
- Forecast Sheet / ETS where appropriate

Forecasting outputs should be compared with Python forecasting later.


# 38. What-If Analysis

The workbook will contain a dedicated scenario model.

Management should be able to test:

- Price changes
- Cost changes
- Discount changes
- Volume changes
- Retention changes


# 39. Price Scenario

Example:

```text
Price Change:
+5%

Expected Volume Effect:
User-controlled or assumption-based

New Revenue:
Scenario Price × Scenario Volume
```

The model must clearly distinguish assumptions from observed data.


# 40. Cost Scenario

Example:

```text
Current Unit Cost
×
(1 + Cost Change %)
```

Outputs:

- Scenario COGS
- Scenario profit
- Scenario margin


# 41. Discount Scenario

Test how changes in average discount affect:

- Revenue
- Profit
- Margin

Where demand response is modeled, assumptions must be documented.


# 42. Volume Scenario

Test:

- -10%
- -5%
- Baseline
- +5%
- +10%

Measure effect on:

- Revenue
- COGS
- Profit


# 43. Retention Scenario

Estimate the commercial effect of improved retention.

Example:

```text
Current retained customers
vs
+5% retention improvement
```

Estimate:

- Additional customers retained
- Additional orders
- Additional revenue
- Additional profit

Assumptions must be visible.


# 44. Goal Seek

Potential use:

Determine required:

- Price
- Volume
- Margin
- Customer count

to achieve a management target.

Example question:

What sales volume is required to achieve a target gross profit?


# 45. Data Tables

One-variable and two-variable Data Tables may be used for sensitivity analysis.

Example two-variable analysis:

Rows:

Price Change %

Columns:

Volume Change %

Output:

Gross Profit


# 46. Scenario Manager

Possible scenarios:

- Base Case
- Growth Case
- Margin Pressure
- Aggressive Promotion
- Cost Inflation

Scenario results should compare important business KPIs.


# 47. Management Dashboard

Final Excel dashboard should summarize important findings.

Potential KPI cards:

- Net Revenue
- Gross Profit
- Gross Margin
- Orders
- Customers
- AOV
- Return Rate


# 48. Dashboard Visuals

Potential visuals:

- Revenue trend
- Profit trend
- Revenue by emirate
- Channel mix
- Top categories
- Customer segments
- Return performance
- Scenario result

The Excel dashboard should complement Power BI rather than attempt to duplicate every Power BI page.


# 49. Dashboard Filters

Potential slicers:

- Year
- Emirate
- Channel
- Department
- Category
- Store

Timeline filtering may be used for dates.


# 50. Excel Reconciliation

Before the workbook is considered valid, reconcile with SQL.

At minimum:

```text
SQL Customers = Excel Customers
SQL Orders = Excel Orders
SQL Units = Excel Units
SQL Gross Sales = Excel Gross Sales
SQL Discounts = Excel Discounts
SQL Net Revenue = Excel Net Revenue
SQL COGS = Excel COGS
SQL Gross Profit = Excel Gross Profit
SQL Returned Units = Excel Returned Units
```


Differences must be explained and documented.


# 51. Refresh Process

Expected workflow:

```text
Python generates data
        ↓
SQL Server receives validated data
        ↓
SQL quality checks pass
        ↓
Excel Power Query refresh
        ↓
PivotTables refresh
        ↓
Control totals checked
        ↓
Dashboard updated
```


# 52. Workbook Quality Standards

The workbook should avoid:

- Hard-coded business totals
- Hidden unexplained calculations
- Inconsistent KPI formulas
- Excessive manual copy/paste
- Unnecessary duplicated datasets
- Broken links
- Unlabeled assumptions
- Unreadable worksheets


# 53. Documentation Inside Excel

Important calculations should include:

- Clear headers
- Units
- Formula explanations where needed
- Source descriptions
- Refresh date
- Assumption notes

Scenario inputs should be visually distinguishable from calculated outputs.


# 54. Excel vs SQL Responsibilities

SQL Server should handle:

- Large-scale joins
- Core KPI logic
- Reusable analytical datasets
- Heavy aggregations

Excel should focus on:

- Flexible business exploration
- Pivot analysis
- Formula demonstrations
- Statistics
- Scenario modeling
- Management presentation


# 55. Excel vs Python Responsibilities

Excel provides:

- Transparent interactive business modeling
- Management-friendly scenarios
- Spreadsheet-based statistics

Python provides:

- Reproducible statistical analysis
- Larger-scale EDA
- Advanced statistical testing
- Clustering
- ML
- Advanced forecasting


# 56. Expected Excel Deliverables

The Excel workstream should ultimately contain:

- Refreshable SQL connection
- Power Query transformations
- Control sheet
- KPI analysis
- Sales analysis
- Profitability analysis
- Customer analysis
- RFM
- Product analysis
- Store analysis
- Marketing analysis
- A/B testing
- Returns
- Inventory
- Supplier analysis
- Statistical analysis
- Forecasting
- What-If model
- Management dashboard


# 57. Definition of Done

Excel is considered complete when:

- SQL Server is the primary data source.
- Power Query refresh works.
- Major KPIs reconcile with SQL.
- Formulas are understandable.
- PivotTables answer documented business questions.
- Statistical methods are correctly applied.
- Scenario assumptions are explicit.
- Forecasting methodology is documented.
- Dashboard outputs are decision-oriented.
- Workbook can be understood by another analyst.


# 58. Next Step

The next document is:

`12_Python_EDA_and_Statistics.md`

It will define the Python analytical workflow, including:

- SQL data ingestion
- Data profiling
- EDA
- Distribution analysis
- Outlier analysis
- Correlation
- Statistical hypothesis testing
- Effect sizes
- Feature engineering
- Reproducibility
- Exporting validated analytical outputs

Machine learning will remain a separate later workstream.