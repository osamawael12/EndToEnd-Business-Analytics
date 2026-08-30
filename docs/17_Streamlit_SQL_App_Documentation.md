# Streamlit SQL Analytics Application Documentation

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the first Streamlit application for the ERG project.

Application:

ERG SQL Analytics Dashboard

The application will provide an interactive analytical interface directly powered by validated SQL Server data.

Unlike Power BI, which serves as the primary executive BI layer, this application demonstrates how SQL analytics can be operationalized through a Python web application.


# 2. Application Architecture

```text
User
  ↓
Streamlit
  ↓
Validated Filters
  ↓
Parameterized SQL Query
  ↓
SQL Server Analytical Layer
  ↓
pandas
  ↓
Streamlit / Plotly
  ↓
Interactive Result
```

Database:

BusinessAnalyticsDB

Schema:

dbo


# 3. Application Location

```text
streamlit/
└── sql_dashboard/
    ├── app.py
    └── pages/
```


# 4. Primary Data Source

The application should use:

- SQL analytical views
- Parameterized queries
- Stored procedures where useful

Potential SQL views:

```text
dbo.vw_SalesDetail
dbo.vw_DailySales
dbo.vw_CustomerSummary
dbo.vw_ProductPerformance
dbo.vw_StorePerformance
dbo.vw_ReturnAnalysis
dbo.vw_InventoryStatus
dbo.vw_SupplierPerformance
dbo.vw_CampaignPerformance
dbo.vw_FulfillmentPerformance
```

The application should not unnecessarily duplicate major KPI logic in Python.


# 5. Database Connection

The app must reuse the shared project connection layer:

```text
python/database/connection.py
```

Do not hard-code database credentials inside Streamlit files.


# 6. Local SQL Server

SQL Server runs locally on the development machine.

Connection configuration is read from:

```text
.env
```

Example:

```text
DB_SERVER=localhost
DB_NAME=BusinessAnalyticsDB
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_TRUSTED_CONNECTION=yes
```


# 7. Security

The application must not:

- Hard-code passwords
- Commit `.env`
- Concatenate raw user input into SQL
- Expose unnecessary database details

Where user selections affect SQL, use:

- Parameterized queries
- Validated predefined values
- Stored procedures where appropriate


# 8. Main Application Sections

Planned application sections:

```text
Executive Overview
Sales Explorer
Customer Explorer
Product Explorer
Store Explorer
Marketing
Returns
Inventory
Suppliers
Fulfillment
Data Explorer
```


# 9. Executive Overview

Display high-level KPIs:

- Net Revenue
- Gross Profit
- Gross Margin %
- Orders
- Customers
- Units Sold
- AOV
- Return Rate

Potential charts:

- Revenue trend
- Profit trend
- Revenue by emirate
- Channel performance
- Top categories


# 10. Global Filters

Potential filters:

- Start Date
- End Date
- Emirate
- Store
- Channel
- Department
- Category
- Brand

Filters should be dynamically populated from valid SQL values where appropriate.


# 11. Filter Behavior

Selections should modify the SQL query rather than downloading the full database and filtering everything in pandas.

Preferred:

```text
Filter
↓
SQL WHERE condition
↓
Return required rows
```

Avoid:

```text
SELECT millions of rows
↓
Filter locally in Streamlit
```


# 12. Sales Explorer

Allow users to analyze sales by:

- Date
- Emirate
- Store
- Channel
- Department
- Category
- Brand
- Product

Metrics:

- Revenue
- Profit
- Margin
- Orders
- Units
- AOV


# 13. Sales Trend

Interactive trend visualization should support selectable grain:

- Daily
- Weekly
- Monthly

Potential metric selector:

- Revenue
- Profit
- Orders
- Units


# 14. Product Explorer

Users should be able to:

- Search products
- Filter category hierarchy
- Rank products
- View product KPIs
- Compare products

Metrics:

- Revenue
- Units
- Profit
- Margin
- Returns
- Growth


# 15. Product Detail

Selecting a product may display:

- Product information
- Sales trend
- Revenue
- Profit
- Margin
- Return rate
- Inventory status
- Supplier information

This demonstrates cross-functional SQL analysis.


# 16. Customer Explorer

Users should be able to explore customer-level analytical outputs.

Potential filters:

- RFM segment
- ML segment
- Loyalty status
- Acquisition channel
- Emirate

Metrics:

- Revenue
- Orders
- AOV
- Profit
- Recency
- Frequency
- Return rate


# 17. Customer Privacy

All customers are synthetic.

Even so, the application should avoid displaying unnecessary pseudo-sensitive information.

The analytical UI should focus on:

- CustomerID
- Segment
- Behavioral measures

rather than unnecessary profile details.


# 18. Store Explorer

Analyze:

- Store revenue
- Store profit
- Margin
- Orders
- Customers
- Growth
- Return rate

Allow comparison between stores and emirates.


# 19. Marketing Section

Analyze:

- Campaign reach
- Conversion
- Revenue
- Profit
- Campaign cost
- ROMI

Provide filters for:

- Campaign
- Marketing channel
- Campaign type


# 20. A/B Experiment Summary

The SQL application may display experiment summary metrics:

- Control population
- Treatment population
- Control conversion
- Treatment conversion
- Lift

Formal inferential results should come from the validated statistical output.

The page must clearly display:

```text
Synthetic / Simulated Experiment
```


# 21. Returns Section

Display:

- Return rate
- Returned units
- Returned value
- Return reasons
- High-return products
- Category return rates
- Channel comparison


# 22. Inventory Section

Display:

- Inventory value
- Available stock
- Low-stock products
- Out-of-stock products
- Slow-moving products
- Reorder risks

Potential filters:

- Store
- Warehouse
- Product
- Category


# 23. Inventory Risk Table

Potential output:

```text
Product
Location
Available Stock
Recent Sales Velocity
Reorder Point
Inventory Status
```

Possible statuses:

- Healthy
- Low Stock
- Reorder
- Out of Stock
- Excess Stock


# 24. Supplier Section

Display:

- Procurement spend
- Lead time
- On-time rate
- Rejected quantity
- Products supplied
- Supplier risk indicators


# 25. Fulfillment Section

Display:

- Shipments
- Average delivery time
- On-time delivery rate
- Delayed deliveries
- Carrier performance
- Emirate performance


# 26. Data Explorer

Provide a controlled way for users to inspect selected analytical datasets.

Users may:

- Select approved dataset/view
- Apply filters
- View records
- Download results

Do not allow arbitrary raw SQL execution through the UI.


# 27. Download Functionality

Selected analytical outputs may be downloaded as:

CSV

Potential examples:

- Filtered sales summary
- Product performance
- Customer segment summary
- Inventory risks
- Supplier performance


# 28. CSV Export Principle

Downloaded CSV files are user-requested analytical outputs.

They are separate from the project's Python synthetic-data generation exports.


# 29. SQL Parameterization

Queries influenced by user selections must use parameters.

Conceptual example:

```python
query = """
SELECT *
FROM dbo.vw_ProductPerformance
WHERE CategoryID = :category_id
"""

params = {
    "category_id": selected_category
}
```

Avoid building SQL through raw string concatenation.


# 30. SQL Query Responsibility

SQL should perform:

- Joins
- Core aggregations
- KPI calculations
- Filtering
- Ranking where useful

Python should handle:

- Application state
- UI
- Visualization
- Presentation logic
- Small post-query transformations


# 31. Caching

Streamlit caching may be used for:

- Reference data
- Repeated analytical queries
- Dimension/filter lists

Potential mechanisms:

```python
@st.cache_data
```

and appropriate connection/resource caching.


# 32. Cache Correctness

Cache keys must reflect query parameters.

A query for Dubai must not incorrectly return cached Abu Dhabi results.

Data refresh behavior must also be considered.


# 33. Performance

Performance strategy:

1. Query only required fields.
2. Filter in SQL.
3. Use SQL views.
4. Use indexes supporting filters.
5. Cache reusable results.
6. Avoid unnecessary reruns.
7. Limit large display tables.


# 34. Pagination / Result Limits

Large detail queries should have sensible limits.

Do not render hundreds of thousands of rows directly in the browser.

Users should be encouraged to:

- Filter
- Aggregate
- Download where appropriate


# 35. Charts

Primary visualization library:

Plotly

Streamlit native charts may also be used where appropriate.

Potential visuals:

- Line
- Bar
- Scatter
- Heatmap
- Treemap
- KPI cards


# 36. KPI Formatting

Financial values:

AED

Examples:

```text
AED 1.25M
AED 840K
```

Percentages:

```text
31.4%
```

Counts should use readable thousand separators.


# 37. Error Handling

The application should handle:

- SQL Server unavailable
- Invalid query parameters
- Empty result sets
- Query failure
- Missing configuration

Users should receive understandable messages rather than raw stack traces where practical.


# 38. Empty Results

An empty filtered result is not necessarily an application error.

Example:

No sales exist for a selected combination.

The app should display:

```text
No data available for the selected filters.
```

rather than crash.


# 39. Logging

Important application events may be logged.

Examples:

- Application startup
- SQL connection failures
- Query errors

Logs should not expose credentials.


# 40. Session State

`st.session_state` may be used where useful for:

- Selected filters
- Comparison selections
- Navigation state

State should not make the application difficult to reproduce.


# 41. Application Navigation

Potential page structure:

```text
Home
├── Executive Overview
├── Sales
├── Customers
├── Products
├── Stores
├── Marketing
├── Returns
├── Inventory
├── Suppliers
└── Fulfillment
```

Navigation should remain simple.


# 42. SQL Views vs Stored Procedures

Use views when:

- The dataset is reusable.
- Consumers need flexible filtering.

Use stored procedures when:

- Parameters define specific analytical logic.
- Controlled execution is useful.

Do not create stored procedures merely to increase the number of SQL objects.


# 43. Data Grain Awareness

The application must respect source grain.

Example:

If a view is at OrderItem grain, displaying:

```text
COUNT(OrderID)
```

may overcount orders.

Use:

```text
COUNT(DISTINCT OrderID)
```

or pre-aggregated SQL logic as required.


# 44. Cross-Fact Join Risk

Avoid directly combining:

- Sales
- Payments
- Returns
- Shipments

at detailed grain without accounting for 1:N relationships.

Major calculations should come from trusted SQL outputs.


# 45. SQL Reconciliation

The Streamlit dashboard must reconcile with SQL control totals.

At minimum:

- Revenue
- Profit
- Orders
- Customers
- Units
- Returns


# 46. Filter Reconciliation

Also test selected filter combinations.

Example:

```text
SQL:
Dubai + E-commerce + 2025 Revenue

must equal:

Streamlit:
Dubai + E-commerce + 2025 Revenue
```


# 47. Power BI Relationship

Power BI and Streamlit serve different purposes.

Power BI:

- Executive BI
- Rich semantic model
- Management reporting

Streamlit SQL App:

- Application-style exploration
- SQL-driven analysis
- Controlled data downloads
- Custom analytical interactions

They should complement rather than duplicate each other exactly.


# 48. Testing

Potential tests include:

- Database connection test
- Query-function tests
- Filter validation
- KPI reconciliation
- Empty-result handling
- Invalid-input handling


# 49. Local Execution

Planned command:

```powershell
streamlit run streamlit/sql_dashboard/app.py
```

The application will connect to the local SQL Server instance configured in `.env`.


# 50. Suggested Code Structure

As the application grows:

```text
streamlit/sql_dashboard/
│
├── app.py
├── pages/
│   ├── 01_Executive.py
│   ├── 02_Sales.py
│   ├── 03_Customers.py
│   ├── 04_Products.py
│   ├── 05_Stores.py
│   ├── 06_Marketing.py
│   ├── 07_Returns.py
│   ├── 08_Inventory.py
│   ├── 09_Suppliers.py
│   └── 10_Fulfillment.py
│
├── components/
│   ├── filters.py
│   └── charts.py
│
└── queries/
    ├── sales.py
    ├── customers.py
    ├── products.py
    └── inventory.py
```

Additional folders can be created when implementation begins.


# 51. Application Validation Checklist

Before considering the application complete:

- SQL connection works.
- `.env` is not committed.
- Queries are parameterized.
- Filters use valid values.
- Large datasets are filtered server-side.
- KPI totals reconcile.
- Filtered totals reconcile.
- Empty results are handled.
- SQL failures are handled.
- Downloads work.
- Application remains responsive.


# 52. Expected Deliverables

Final Streamlit SQL application should contain:

- Executive overview
- Interactive filters
- Sales analysis
- Customer analysis
- Product analysis
- Store analysis
- Marketing analysis
- Returns analysis
- Inventory analysis
- Supplier analysis
- Fulfillment analysis
- CSV downloads
- SQL-backed KPI calculations


# 53. Definition of Done

The SQL Streamlit application is complete when:

- It connects securely to the local SQL Server.
- It primarily consumes trusted SQL analytical outputs.
- User input does not create unsafe SQL.
- Filters operate at SQL level where practical.
- KPIs reconcile with SQL.
- Application errors are handled.
- Large data volumes do not require full-table loading.
- Outputs can be downloaded where useful.
- Business users can navigate the app without understanding SQL.
- The app complements the Power BI report.


# 54. Next Step

The next document is:

`18_Streamlit_ML_App_Documentation.md`

It will define the predictive application, including:

- Loading the trained model artifact
- Customer feature inputs
- Risk probability
- Risk bands
- Baseline prediction
- What-if scenarios
- Feature interpretation
- Model version
- Validation
- Error handling
- Business recommendations