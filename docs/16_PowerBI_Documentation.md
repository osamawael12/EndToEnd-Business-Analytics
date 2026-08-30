# Power BI Documentation

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the Power BI workstream for the ERG analytics project.

Power BI will serve as the primary management and executive BI layer.

It will transform validated SQL Server data into interactive, decision-oriented reporting for:

- Executive Management
- Sales
- Finance
- CRM
- Marketing
- Product Management
- Store Operations
- Inventory
- Procurement
- Supply Chain


# 2. Data Source

Primary source:

Microsoft SQL Server

Database:

BusinessAnalyticsDB

Schema:

dbo

Power BI should connect primarily to validated SQL Server tables and approved analytical views.

CSV files are not the primary Power BI source.


# 3. Architecture

```text
Python Generator
      ↓
SQL Server
      ↓
SQL Validation
      ↓
SQL Analytical Layer
      ↓
Power BI Semantic Model
      ↓
DAX Measures
      ↓
Interactive Reports
      ↓
Management Decisions
```


# 4. Power BI File

Planned report:

```text
powerbi/Project_Report.pbix
```


# 5. Modeling Principle

Power BI should use a clear analytical model rather than reproducing the transactional SQL schema exactly.

Where appropriate, the model will follow star-schema principles.

The SQL Server relational model and Power BI semantic model do not need to have identical structures.


# 6. Core Sales Fact

The primary commercial fact will be based on order-item grain.

Conceptually:

```text
FactSales
```

Grain:

One row per OrderItem.

Potential fields:

- OrderItemID
- OrderID
- DateKey
- CustomerID
- ProductID
- StoreID
- ChannelID
- PromotionID
- Quantity
- GrossSalesAmount
- DiscountAmount
- NetSalesAmount
- COGSAmount
- GrossProfitAmount


# 7. Dimensions

Potential Power BI dimensions:

```text
DimDate
DimCustomer
DimProduct
DimStore
DimEmirate
DimChannel
DimPromotion
DimCampaign
DimSupplier
DimCarrier
```


# 8. Additional Facts

Depending on final model design:

```text
FactReturns
FactInventory
FactPayments
FactShipments
FactProcurement
FactCampaignResponse
```

Each fact must have a documented grain.


# 9. Fact Grain Rules

Examples:

FactSales:

One row per order item.

FactReturns:

One row per return event.

FactInventory:

One row per product × location × snapshot date.

FactShipments:

One row per shipment.

FactCampaignResponse:

One row per customer × campaign.


Understanding grain is essential to prevent double counting.


# 10. Relationships

Relationships should generally follow:

Dimension
1 → Many
Fact

Examples:

```text
DimCustomer 1 → * FactSales
DimProduct  1 → * FactSales
DimDate     1 → * FactSales
DimStore    1 → * FactSales
DimChannel  1 → * FactSales
```

Bidirectional filtering should not be enabled without a specific analytical reason.


# 11. Date Dimension

A dedicated date table is required.

Source:

`dbo.Calendar`

The Power BI date table should support:

- Date
- Year
- Quarter
- Month
- Month Number
- Year-Month
- Week
- Day
- Weekend
- UAE public-holiday flag
- Retail season

The table should be marked as the model's Date Table where appropriate.


# 12. Role-Playing Dates

Several facts contain multiple dates.

Examples:

Orders:

Order Date

Shipments:

Ship Date
Promised Date
Delivered Date

Returns:

Return Date

Procurement:

Order Date
Receipt Date

Power BI may use inactive relationships and `USERELATIONSHIP()` where appropriate rather than duplicating uncontrolled date logic.


# 13. Core DAX Measures

The report should use measures rather than unnecessary calculated columns for aggregate KPIs.


## Gross Sales

```DAX
Gross Sales =
SUM(FactSales[GrossSalesAmount])
```


## Discount Amount

```DAX
Discount Amount =
SUM(FactSales[DiscountAmount])
```


## Net Revenue

```DAX
Net Revenue =
SUM(FactSales[NetSalesAmount])
```


## COGS

```DAX
COGS =
SUM(FactSales[COGSAmount])
```


## Gross Profit

```DAX
Gross Profit =
[Net Revenue] - [COGS]
```


## Gross Margin %

```DAX
Gross Margin % =
DIVIDE(
    [Gross Profit],
    [Net Revenue]
)
```


# 14. Volume Measures

## Orders

```DAX
Orders =
DISTINCTCOUNT(FactSales[OrderID])
```


## Units Sold

```DAX
Units Sold =
SUM(FactSales[Quantity])
```


## Customers

```DAX
Customers =
DISTINCTCOUNT(FactSales[CustomerID])
```


## Average Order Value

```DAX
AOV =
DIVIDE(
    [Net Revenue],
    [Orders]
)
```


# 15. Return Measures

Returns should use the dedicated returns fact or a validated SQL analytical structure.

Potential measures:

- Returned Units
- Returned Value
- Return Rate
- Return Value Rate

Return joins must not duplicate sales values.


# 16. Time Intelligence

Required measures include:

- MTD
- QTD
- YTD
- Previous Month
- Previous Year
- MoM Growth %
- YoY Growth %
- Rolling Revenue
- Running Revenue


# 17. YTD Example

```DAX
Revenue YTD =
TOTALYTD(
    [Net Revenue],
    DimDate[Date]
)
```


# 18. Previous Year Example

```DAX
Revenue PY =
CALCULATE(
    [Net Revenue],
    SAMEPERIODLASTYEAR(DimDate[Date])
)
```


# 19. YoY Growth

```DAX
Revenue YoY % =
DIVIDE(
    [Net Revenue] - [Revenue PY],
    [Revenue PY]
)
```


# 20. DAX Coverage

The project should demonstrate appropriate use of:

- CALCULATE
- FILTER
- DIVIDE
- ALL
- REMOVEFILTERS
- VALUES
- SELECTEDVALUE
- ISINSCOPE
- RANKX
- USERELATIONSHIP
- Time-intelligence functions

DAX should serve business logic rather than being added purely for complexity.


# 21. Ranking

Potential rankings:

- Product rank
- Store rank
- Category rank
- Customer segment rank

Example function:

```text
RANKX
```


# 22. Contribution Analysis

Measures should support:

- Product revenue contribution %
- Category contribution %
- Store contribution %
- Channel contribution %

Filter context must be handled carefully.


# 23. Executive Overview Page

Primary audience:

CEO / Executive Management

Potential KPI cards:

- Net Revenue
- Gross Profit
- Gross Margin %
- Orders
- Customers
- AOV
- YoY Revenue Growth

Potential visuals:

- Revenue and profit trend
- Revenue by emirate
- Channel mix
- Top departments
- Key risks / opportunities


# 24. Sales & Revenue Page

Analyze:

- Revenue over time
- Orders
- Units
- Growth
- Emirate
- Store
- Channel
- Product hierarchy

Support drill-down:

```text
Department
→ Category
→ Subcategory
→ Product
```


# 25. Profitability Page

Focus:

- Gross profit
- Margin
- COGS
- Discount impact
- Low-margin products
- High-revenue / low-profit products

Potential visual:

Revenue vs Margin scatter plot.


# 26. Customer Analytics Page

Potential metrics:

- Customers
- New customers
- Repeat customers
- Revenue per customer
- Customer profit
- Purchase frequency

Visuals may include:

- Customer trend
- Value distribution
- Acquisition channel
- Customer contribution


# 27. RFM & Segmentation Page

Display:

- RFM segments
- Customer count
- Revenue
- Profit
- AOV
- ML segments

Allow comparison between business-rule and ML segmentation.


# 28. Product Analytics Page

Analyze:

- Department
- Category
- Subcategory
- Brand
- Product

Metrics:

- Revenue
- Units
- Profit
- Margin
- Growth
- Returns

Support top/bottom product analysis.


# 29. Store & Geography Page

Analyze:

- Revenue by emirate
- Store rankings
- Store growth
- Store margin
- Store returns

A UAE geographic visual may be used if it communicates results reliably.


# 30. Channel Page

Compare:

```text
Physical Store
vs
E-commerce
```

Metrics:

- Revenue
- Orders
- AOV
- Profit
- Margin
- Customers
- Returns
- Growth

Show channel mix changes over time.


# 31. Marketing Page

Analyze:

- Campaign reach
- Conversions
- Conversion rate
- Campaign revenue
- Campaign profit
- Cost
- ROMI
- Acquisition channels


# 32. A/B Testing Page

The experiment page should clearly state:

```text
Synthetic / Simulated Experiment
```

Display:

- Control population
- Treatment population
- Control conversion rate
- Treatment conversion rate
- Absolute lift
- Relative lift
- Confidence interval
- P-value
- Business interpretation

Inferential statistics may be imported from the validated Python result rather than unnecessarily reconstructed in DAX.


# 33. Returns Page

Analyze:

- Returned units
- Return rate
- Returned value
- Return reasons
- Product return rates
- Category return rates
- Channel return rates
- Supplier-related quality indicators


# 34. Inventory Page

Analyze:

- Inventory value
- Available stock
- Low-stock products
- Out-of-stock products
- Slow-moving inventory
- Inventory turnover

Potential risk matrix:

```text
Demand
vs
Inventory
```


# 35. Supplier & Procurement Page

Analyze:

- Procurement spend
- Supplier concentration
- Lead times
- On-time performance
- Rejected units
- Supplier ranking


# 36. Fulfillment Page

Analyze:

- Shipments
- Average delivery time
- On-time delivery
- Delayed deliveries
- Carrier performance
- Delivery performance by emirate


# 37. Cohort & Retention Page

Display cohort retention over time.

Potential visual:

Retention heatmap

Rows:

Acquisition cohort

Columns:

Months since acquisition

Values:

Retention %


# 38. Forecast Page

Display:

- Historical revenue
- Forecast
- Forecast interval
- Trends
- Seasonal patterns

Forecast outputs may originate from Python where that provides the approved methodology.


# 39. What-If Page

Potential parameters:

- Price Change %
- Cost Change %
- Discount Change %
- Volume Change %
- Retention Improvement %

DAX should calculate scenario impact without changing historical actuals.


# 40. Example What-If Structure

```text
Actual Revenue
        ↓
Selected Price Change
        ↓
Selected Volume Assumption
        ↓
Scenario Revenue
        ↓
Scenario Profit
        ↓
Difference vs Baseline
```


# 41. Recommendations Page

The final report should include a management-action page.

Potential structure:

- Finding
- Evidence
- Business impact
- Recommended action
- Priority

Recommendations must come from validated analysis.


# 42. Slicers

Potential report slicers:

- Date
- Emirate
- Store
- Channel
- Department
- Category
- Brand
- Customer segment
- Campaign


# 43. Drill-Down

Hierarchy examples:

Product:

```text
Department
→ Category
→ Subcategory
→ Product
```

Geography:

```text
Emirate
→ Store
```


# 44. Drill-Through

Potential drill-through pages:

- Product Detail
- Customer Segment Detail
- Store Detail
- Supplier Detail

Drill-through should provide useful investigation rather than unnecessary navigation.


# 45. Tooltips

Custom tooltips may show supplementary details.

Example product tooltip:

- Revenue
- Profit
- Margin
- Units
- Return rate
- Growth


# 46. Dynamic Titles

Report titles may respond to filter context.

Example:

```text
Sales Performance — Dubai — Electronics — 2025
```

Potential DAX:

`SELECTEDVALUE()`


# 47. Bookmarks

Bookmarks may support:

- Navigation
- Switching analytical views
- Showing explanatory panels

Avoid excessive bookmark complexity.


# 48. Field Parameters

Field parameters may allow users to switch between:

- Revenue
- Profit
- Units
- Orders

or between dimensions:

- Emirate
- Store
- Category
- Brand

where useful.


# 49. Visual Design

The report should prioritize:

- Readability
- Consistency
- Clear hierarchy
- Business meaning

Avoid:

- Excessive colors
- Decorative visuals
- Too many KPI cards
- 3D charts
- Unnecessary gauges


# 50. Color Logic

Colors should have consistent analytical meaning.

Example:

Positive:

Green

Risk / negative:

Red

Neutral:

Gray

Highlight:

ERG primary accent color

Color should not be the only method used to communicate critical information.


# 51. Number Formatting

Financial values:

AED

Large values may display:

- K
- M
- B

Percentages should use sensible decimal precision.

Example:

```text
Gross Margin: 31.4%
```

rather than unnecessary precision.


# 52. Performance

Performance considerations include:

- Clean star schema
- Reduced unnecessary columns
- Appropriate SQL source queries
- Efficient DAX
- Avoiding excessive calculated columns
- Avoiding unnecessary high-cardinality fields
- Appropriate relationship design


# 53. Import vs DirectQuery

The initial project should normally prefer Import mode unless dataset size or application requirements justify DirectQuery.

Reason:

- Better interactive performance
- Stronger DAX experience
- Local portfolio environment

The final choice will be documented after testing.


# 54. Data Refresh

Expected process:

```text
Python Pipeline
      ↓
SQL Load
      ↓
SQL Validation
      ↓
Reconciliation
      ↓
Power BI Refresh
      ↓
DAX Validation
```


# 55. SQL Reconciliation

Power BI measures must be tested against SQL control totals.

At minimum:

```text
Customers
Orders
Units
Gross Sales
Discount Amount
Net Revenue
COGS
Gross Profit
Returned Units
Returned Value
```


# 56. Filter Reconciliation

Validation should not only compare grand totals.

Test selected slices such as:

```text
Year
Channel
Emirate
Category
```

Example:

```text
SQL 2025 Dubai E-commerce Revenue
=
Power BI 2025 Dubai E-commerce Revenue
```


# 57. Common Modeling Risks

Avoid:

## Many-to-Many Relationships Without Need

Can create ambiguous filter behavior.


## Bidirectional Filtering Everywhere

Can produce confusing results.


## Joining Facts Directly

Example:

FactSales ↔ FactReturns

should be modeled carefully to avoid row multiplication.


## Calculating Revenue from Current Product Price

Historical sales must use transaction values.


## Mixing Date Roles

Order Date is not automatically the same analytical date as Return Date or Delivery Date.


# 58. Documentation Requirements

For the final Power BI report document:

- Data sources
- Model diagram
- Fact grains
- Relationships
- Key DAX measures
- Page descriptions
- Filters
- What-If assumptions
- Refresh process
- Reconciliation results


# 59. Screenshots

Final portfolio documentation should include screenshots of major pages.

Potential location:

```text
docs/screenshots/powerbi/
```

This folder can be added during final portfolio preparation.


# 60. Expected Power BI Pages

Final target:

```text
01 Executive Overview
02 Sales & Revenue
03 Profitability
04 Customers
05 RFM & Segmentation
06 Products
07 Stores & Geography
08 Channel Performance
09 Marketing
10 A/B Testing
11 Returns
12 Inventory
13 Suppliers & Procurement
14 Fulfillment
15 Cohort & Retention
16 Forecast
17 What-If Analysis
18 Recommendations
```

The final number may be reduced if combining pages improves usability.


# 61. Definition of Done

Power BI is complete when:

- Data comes from validated SQL Server sources.
- Semantic model has documented fact grains.
- Relationships are intentional.
- Date intelligence works correctly.
- Core KPIs use approved definitions.
- DAX measures reconcile with SQL.
- Time intelligence is validated.
- Report supports drill-down and filtering.
- Major stakeholders have relevant analytical views.
- A/B testing is clearly labeled synthetic.
- What-If assumptions are explicit.
- Report performance is acceptable.
- Recommendations are decision-oriented.
- Portfolio screenshots and documentation are complete.


# 62. Next Step

The next document is:

`17_Streamlit_SQL_App_Documentation.md`

It will define the first Streamlit application:

SQL Analytics Dashboard

including:

- SQL Server connection
- Application architecture
- Secure configuration
- Filters
- KPI cards
- Analytical pages
- Parameterized SQL
- SQL views
- Caching
- Downloads
- Error handling
- Reconciliation