# Emirates Retail Group (ERG)

## End-to-End Retail Analytics & Machine Learning Project

> A portfolio-grade end-to-end retail analytics project simulating a UAE-based B2C retailer and demonstrating the complete journey from business requirements and synthetic data generation to SQL Server analytics, Python analysis, statistical testing, machine learning, Power BI, Streamlit, and business decision support.

---

## 📌 Project Overview

**Emirates Retail Group (ERG)** is a fictional multi-category B2C retailer operating across the **United Arab Emirates**.

The business operates through two main sales channels:

* Physical Stores
* E-commerce

The simulated company manages:

* Customers
* Customer addresses
* Products
* Categories
* Brands
* Stores
* Suppliers
* Sales orders
* Order items
* Payments
* Returns
* Promotions
* Marketing campaigns
* Inventory
* Purchase orders
* Goods receipts
* Shipments
* Carriers
* Calendar / time intelligence

The project uses **synthetic data** created specifically for analytical and portfolio purposes.

---

# 🎯 Project Objective

The goal of ERG is not simply to create dashboards.

The project is designed to demonstrate how a data professional can move through the full analytical lifecycle:

```text
Business Problem
        ↓
Business Requirements
        ↓
Business Questions
        ↓
KPI Definitions
        ↓
Data Modeling
        ↓
Synthetic Data Generation
        ↓
Data Validation
        ↓
SQL Server
        ↓
SQL Analytics
        ↓
Python Analytics
        ↓
Statistics
        ↓
A/B Testing
        ↓
Customer Segmentation
        ↓
Machine Learning
        ↓
Forecasting
        ↓
Excel
        ↓
Power BI
        ↓
Streamlit
        ↓
Insights
        ↓
Management Decisions
```

This architecture is deliberately business-driven: every major analysis is connected to a business question and a measurable decision.

---

# 🏢 Business Context

ERG represents a UAE retailer selling products across multiple departments such as:

* Electronics
* Fashion
* Beauty & Personal Care
* Home & Kitchen
* Sports & Fitness
* Toys & Kids
* Grocery & Essentials

The business operates across the seven emirates:

* Abu Dhabi
* Dubai
* Sharjah
* Ajman
* Ras Al Khaimah
* Fujairah
* Umm Al Quwain

Currency:

```text
AED — United Arab Emirates Dirham
```

---

# 🔎 Business Problems Solved

The project is designed to investigate questions such as:

### Sales

* How is revenue changing?
* Which emirates generate the most sales?
* Which stores perform best?
* How does e-commerce compare with physical stores?
* Which products and categories drive revenue?

### Profitability

* What is gross profit?
* Which products have weak margins?
* How much revenue is lost through discounts?
* Which promotions increase revenue while damaging profitability?

### Customers

* Who are the most valuable customers?
* Who purchases repeatedly?
* Which customers are becoming inactive?
* Which customers are at risk?
* What customer segments exist?

### Marketing

* Which campaigns perform best?
* Which acquisition channels produce valuable customers?
* What is campaign conversion?
* What is campaign ROMI?
* Does a treatment group outperform a control group?

### Inventory

* Which products are low-stock?
* Which products experience stockouts?
* Which products are slow-moving?
* Which products have excessive inventory?
* Is inventory aligned with demand?

### Suppliers

* Which suppliers have the best lead times?
* Which suppliers deliver reliably?
* Which suppliers are associated with product-quality issues?

### Returns

* Which products have high return rates?
* Which return reasons dominate?
* Which suppliers are associated with high-return products?
* Is e-commerce associated with more returns?

### Fulfillment

* What is average delivery time?
* Which carriers perform best?
* Where are delays concentrated?
* Are delivery delays associated with returns or lower customer activity?

### Forecasting & Machine Learning

* What is future demand likely to look like?
* Which customers may become inactive?
* Can customer value be estimated?
* Can behavioral segments be identified?

These questions are formally mapped to KPIs, required data, analytical methods, outputs, and business decisions in the project documentation.

---

# 🧱 Data Model

The relational model separates business entities according to their responsibilities and grain.

A simplified relationship structure is:

```text
Departments
     ↓
Categories
     ↓
Subcategories
     ↓
Products
     ↓
OrderItems
     ↓
Orders
     ↓
Customers
```

Additional business relationships include:

```text
Products ↔ Suppliers
Customers ↔ MarketingCampaigns

Orders → Payments
Orders → Shipments
OrderItems → Returns

Suppliers
    ↓
PurchaseOrders
    ↓
PurchaseOrderItems
    ↓
GoodsReceipts

Products
    ↓
InventorySnapshots

Stores / Warehouses
    ↓
InventorySnapshots
```

The model uses bridge tables where many-to-many relationships exist, such as products-to-suppliers and customers-to-campaigns.

---

# 🛒 Why OrderItems Is Central

The project treats `OrderItems` as the central commercial transaction grain.

Each order item provides the economic detail required for profitability analysis:

```text
Product
Quantity
Selling Price
Discount
Historical Cost
Revenue
Profit
```

Therefore, most commercial analysis starts from:

```text
OrderItems
   ↓
Orders
   ↓
Customers / Store / Channel
```

and:

```text
OrderItems
   ↓
Products
   ↓
Product Hierarchy / Brand
```

This prevents the project from confusing order-level information with transaction-level economics.

---

# 🗄️ SQL Server Architecture

The primary database is:

```text
BusinessAnalyticsDB
```

The project uses one database schema:

```text
dbo
```

There are intentionally no:

```text
raw
staging
bronze
silver
gold
```

schemas.

SQL Server acts as the primary persistent analytical source of truth after successful validation, loading, post-load checks, and reconciliation.

---

# 🔄 Data Pipeline

The implemented architecture follows:

```text
Python Synthetic Data Generator
             ↓
Python Validation
             ↓
Validated pandas DataFrames
             ↓
SQLAlchemy + pyodbc
             ↓
BusinessAnalyticsDB.dbo
             ↓
SQL Analytics
             ↓
Python / Excel / Power BI / Streamlit
```

CSV export is optional and is not required for the SQL loading path.

---

# 🐍 Python Data Generation

Python is the authoritative synthetic-data generation engine.

The generator is designed to create business relationships rather than purely random records.

Examples of enforced relationships include:

```text
Customer → Order
Order → OrderItem
OrderItem → Product
OrderItem → Return
Order → Payment
Order → Shipment
Product → Supplier
Supplier → Purchase Order
Purchase Order → Goods Receipt
Product → Inventory
Customer → Campaign
```

Historical behavior is also preserved.

For example:

* Historical transaction price is kept in the transaction.
* Historical transaction cost is preserved.
* Products are not legitimately sold before launch.
* Returns reference their original order item.
* Procurement receipts connect to purchase-order items.
* Inventory is time-aware.

---

# ✅ Data Quality Framework

Data quality is not treated as an afterthought.

## Python Validation

Python handles:

* Generation validation
* Pre-load validation
* Business-rule validation

## SQL Server Validation

SQL Server performs independent post-load checks for:

* Row counts
* NULL values
* Duplicate identifiers
* Foreign-key integrity
* Financial calculations
* Date rules
* Return logic
* Inventory rules
* Procurement rules

This gives the architecture two independent quality gates rather than relying only on Python.

---

# 🔐 Referential Integrity

Examples of enforced relationships include:

```text
Orders.CustomerID
        ↓
Customers.CustomerID
```

```text
OrderItems.OrderID
        ↓
Orders.OrderID
```

```text
OrderItems.ProductID
        ↓
Products.ProductID
```

```text
Returns.OrderItemID
        ↓
OrderItems.OrderItemID
```

```text
PurchaseOrders.SupplierID
        ↓
Suppliers.SupplierID
```

Additional business rules validate quantities, discounts, dates, returns, shipments, receipts, and inventory relationships.

---

# 📊 KPI Framework

The project defines standardized KPIs so the same business definition can be reused across SQL Server, Python, Excel, Power BI, and Streamlit.

## Sales KPIs

```text
Gross Sales
Discount Amount
Net Revenue Before Returns
Returned Sales Value
Net Revenue After Returns
Orders
Units Sold
Net Units
Average Order Value
Average Selling Price
```

## Profitability KPIs

```text
COGS
Gross Profit
Gross Margin %
Discount Rate
Profit per Order
Profit per Customer
```

## Customer KPIs

```text
Purchasing Customers
New Customers
Repeat Customers
Repeat Customer Rate
Purchase Frequency
Revenue per Customer
Customer Profit
Customer Revenue Contribution
```

## Customer Behavior

```text
Recency
Frequency
Monetary
RFM Segment
Retention
Inactivity
Cohort Retention
```

## Marketing

```text
Campaign Reach
Conversions
Conversion Rate
Campaign Revenue
Campaign Cost
ROMI
Customer Acquisition Cost
```

## Inventory

```text
On-Hand Quantity
Inventory Value
Stockout Rate
Inventory Turnover
Days of Inventory
Sell-Through Rate
Slow-Moving Inventory
```

## Fulfillment

```text
Average Delivery Time
On-Time Delivery Rate
Delayed Delivery Rate
Carrier On-Time Rate
```

The KPI framework exists to prevent different analytical tools from calculating the same metric differently.

---

# 🧮 SQL Analytics

SQL Server is used as an analytical engine, not only as storage.

The SQL workstream covers:

* Sales Analysis
* Growth Analysis
* Profitability
* Customer Analytics
* RFM
* Cohort Analysis
* Retention
* Product Analysis
* Pareto Analysis
* Marketing Analysis
* A/B Testing Support
* Returns
* Inventory
* Procurement
* Supplier Performance
* Fulfillment
* Reconciliation

The SQL implementation is designed to demonstrate practical SQL techniques including:

```text
JOINs
CTEs
Subqueries
CASE WHEN
Window Functions
LAG
LEAD
Ranking
Running Totals
Moving Averages
Conditional Aggregation
Date Functions
NULL Handling
Views
Stored Procedures
Parameters
```

---

# 📈 Time & Growth Analysis

The project supports:

```text
Day
Week
Month
Quarter
Year
```

Growth analysis includes:

```text
MoM
QoQ
YoY
YTD
```

Window functions such as `LAG()` are used to compare current performance with previous periods.

Example:

```sql
LAG(Revenue) OVER (
    ORDER BY YearMonth
)
```

The project also supports running totals and moving averages for trend analysis.

---

# 👥 Customer Analytics

Customer analysis covers:

```text
Acquisition
Repeat Purchase
Purchase Frequency
Customer Value
Retention
Cohorts
RFM
Inactivity
Segmentation
Churn Risk
```

The objective is not only to identify who buys the most, but also to understand:

```text
Who buys?
How often?
How recently?
How much?
How valuable?
Will they return?
Are they becoming inactive?
```

---

# 🧠 RFM Segmentation

Customers are evaluated through:

```text
R = Recency
F = Frequency
M = Monetary
```

Potential business segments include:

```text
Champions
Loyal Customers
Potential Loyalists
Promising
Need Attention
At Risk
Lost
```

The important point is that the segments are intended to lead to actual business actions rather than just labels.

For example:

```text
Champions
    ↓
VIP / loyalty strategy

At Risk
    ↓
Retention campaign

Lost
    ↓
Win-back campaign
```

---

# 🔬 Statistical Analysis

Python is used for deeper analytical work after the SQL analytical layer.

Core analytical libraries include:

```text
pandas
NumPy
SciPy
statsmodels
Matplotlib
Plotly
SQLAlchemy
pyodbc
```

Python analysis includes:

* Exploratory Data Analysis
* Distribution analysis
* Missing-value analysis
* Outlier analysis
* Correlation analysis
* Statistical testing
* Business interpretation

The project explicitly avoids treating every outlier as an error; observations are classified as valid business outliers, suspicious observations, or invalid observations.

---

# 🧪 Simulated A/B Testing

The project includes a simulated controlled experiment.

The analysis framework contains:

```text
Control Group
Treatment Group
Primary Metric
Hypotheses
Sample Size
Statistical Test
P-Value
Confidence Interval
Effect Size
Absolute Lift
Relative Lift
Business Interpretation
```

The results are explicitly labeled as **synthetic / simulated** and statistical significance is evaluated separately from practical business significance.

---

# 🤖 Machine Learning

The primary predictive ML use case is:

## Customer Inactivity / Churn Risk

The objective is to estimate the likelihood that a customer becomes inactive.

Potential workflow:

```text
Historical Customer Data
        ↓
Feature Engineering
        ↓
Prediction Cutoff
        ↓
Train / Validation / Test
        ↓
Model Comparison
        ↓
Evaluation
        ↓
Approved Model
        ↓
Streamlit Prediction
```

Candidate models include:

```text
Logistic Regression
Decision Tree
Random Forest
```

The project prioritizes a smaller number of well-designed and validated models instead of building many disconnected algorithms.

---

# 🚫 ML Leakage Prevention

A major focus is temporal correctness.

If the prediction cutoff is:

```text
2025-06-30
```

features can only use information available on or before:

```text
2025-06-30
```

Future orders, returns, or behavioral outcomes cannot be used as historical predictive features.

This prevents future information from leaking into model training.

---

# 📏 ML Evaluation

Classification evaluation may include:

```text
Precision
Recall
F1
ROC-AUC
Confusion Matrix
```

Regression may include:

```text
MAE
RMSE
R²
```

Forecasting may include:

```text
MAE
RMSE
MAPE
```

Models are not selected based only on training performance.

---

# 🔮 Forecasting

The project includes forecasting as a planning capability.

Potential forecasting objectives include:

```text
Future Revenue
Future Orders
Future Demand
Seasonality
Peak Periods
Category Demand
Inventory Planning
```

The purpose is to connect forecasts to operational decisions such as inventory and replenishment rather than presenting a forecast as an isolated chart.

---

# 📦 Inventory Analytics

Inventory is intentionally modeled separately from sales.

Sales answers:

```text
What was purchased?
```

Inventory answers:

```text
What was available?
```

Keeping them separate allows analysis such as:

```text
High Demand + Low Inventory
Stockouts
Slow-Moving Products
Inventory Turnover
Lost-Sales Risk
Replenishment Needs
```

---

# 🚚 Procurement & Suppliers

The procurement architecture distinguishes between:

```text
What we ordered
```

and:

```text
What we actually received
```

The flow is:

```text
Supplier
   ↓
Purchase Order
   ↓
Purchase Order Item
   ↓
Goods Receipt
```

This makes it possible to investigate:

* Procurement spend
* Supplier lead time
* Delivery reliability
* Rejected quantities
* Supplier concentration
* Supplier quality
* Supplier-related inventory issues

---

# ↩️ Returns Analysis

Returns are linked back to the original order item.

This allows analysis of:

```text
Return Quantity
Return Rate
Returned Sales Value
Return Reasons
Return Profit Impact
High-Risk Products
High-Risk Categories
Supplier Quality
Channel Differences
```

Partial returns are supported by the data model.

---

# 💳 Payment Analysis

Orders can have multiple payment events.

The project can analyze:

```text
Payment Methods
Payment Success
Payment Failures
Refunds
Channel Differences
Customer Differences
Order Value Differences
Geographic Differences
```

The model intentionally supports multiple payment attempts or refund events rather than assuming exactly one payment per order.

---

# 🚛 E-Commerce & Fulfillment

Online orders can have shipment records.

The project supports:

```text
Shipping
Delivery
Promised Date
Actual Delivery
Delivery Delays
Carrier Performance
Geographic Delivery Performance
```

This enables questions such as:

```text
Are delayed deliveries associated with more returns?

Do customers who experience delays become less active?
```

---

# 📊 Power BI

Power BI is intended as the main executive BI layer.

The reporting layer focuses on:

```text
Executive Overview
Sales
Profitability
Customers
Products
Stores
Marketing
Inventory
Returns
Fulfillment
```

Important Power BI requirements include:

* KPI reconciliation with SQL
* Correct DAX calculations
* Date intelligence
* Drill-down
* Interactive filtering
* Stakeholder-specific views
* Scenario analysis

Power BI is not expected to independently redefine business metrics; its KPIs should reconcile with the SQL control layer.

---

# 🌐 Streamlit

The project includes an interactive Streamlit analytical application.

Architecture:

```text
User
 ↓
Streamlit
 ↓
Validated Filters
 ↓
Parameterized SQL
 ↓
SQL Server
 ↓
pandas
 ↓
Plotly / Streamlit
 ↓
Interactive Result
```

The application is designed to expose SQL-backed analysis through a Python interface rather than duplicating core business logic in the application.

Potential analytical sections include:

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

---

# 🔐 Application Security Principles

The project does not hard-code database credentials.

Configuration is expected through:

```text
.env
```

and user-driven SQL filters should use:

```text
Parameterized Queries
Validated Filter Values
Stored Procedures where appropriate
```

This avoids unsafe string concatenation and keeps credentials outside the source code.

---

# 📗 Excel

Excel is part of the analytical ecosystem and is used for:

* Business analysis
* KPI reporting
* PivotTables
* Power Query
* Validation
* Reconciliation

Excel outputs are expected to match SQL control values for:

```text
Orders
Units
Revenue
COGS
Profit
Returns
```

including selected filter scenarios.

---

# 🔄 Cross-Tool Reconciliation

One of the strongest design principles in the project is:

```text
SQL = Python
SQL = Excel
SQL = Power BI
SQL = Streamlit
```

for approved control metrics and selected filter cases.

Examples:

```text
Revenue
Orders
Customers
Units
COGS
Profit
Returns
AOV
Margin
```

This prevents a situation where every dashboard shows a different answer.

---

# 🧪 Validation Philosophy

The project treats reconciliation failures seriously.

For example, if:

```text
Python Revenue ≠ SQL Revenue
```

the project must investigate:

```text
Missing Rows
Duplicate Rows
Rounding
Filters
Join Multiplication
Return Handling
Cancelled Orders
```

The project specifically warns against hiding reconciliation failures or changing KPI definitions in only one tool.

---

# 🧭 Development Workflow

The project follows a controlled development loop:

```text
Small Dataset
      ↓
Code Change
      ↓
Tests
      ↓
Generate
      ↓
Validate
      ↓
Load
      ↓
Inspect
```

This allows fast iteration before running the larger portfolio-scale workflow.

---

# 🚀 Final Portfolio Workflow

The complete final workflow is:

```text
1. Confirm Git status
2. Confirm configuration
3. Confirm random seed
4. Run tests
5. Build clean SQL database
6. Generate portfolio dataset
7. Validate
8. Load SQL
9. Run SQL quality checks
10. Reconcile
11. Run SQL analytics
12. Run Python EDA
13. Run statistics
14. Run A/B testing
15. Run segmentation
16. Train / evaluate final ML
17. Refresh Excel
18. Refresh Power BI
19. Validate Streamlit SQL
20. Validate Streamlit ML
21. Update documentation
22. Update recommendations
23. Update executive summary
24. Capture portfolio screenshots
```

---

# 🗂️ Project Structure

```text
emirates-retail-group/
│
├── README.md
│
├── config/
│
├── data/
│   ├── raw/
│   ├── exports/
│   └── reports/
│
├── sql/
│   ├── database/
│   ├── tables/
│   ├── constraints/
│   ├── indexes/
│   ├── views/
│   ├── stored_procedures/
│   ├── analytics/
│   └── quality_checks/
│
├── python/
│   ├── generation/
│   ├── database/
│   ├── analytics/
│   ├── ml/
│   └── utils/
│
├── notebooks/
│   ├── 01_EDA.ipynb
│   ├── 02_Statistical_Analysis.ipynb
│   ├── 03_AB_Testing.ipynb
│   ├── 04_Segmentation.ipynb
│   └── 05_ML_Experiments.ipynb
│
├── excel/
│
├── powerbi/
│
├── streamlit/
│   ├── sql_dashboard/
│   └── ml_app/
│
├── models/
│   └── artifacts/
│
├── docs/
│
├── logs/
│
└── tests/
```

---

# 🧰 Technology Stack

| Technology   | Role                                             |
| ------------ | ------------------------------------------------ |
| Python       | Data generation, validation, EDA, statistics, ML |
| Pandas       | Data manipulation                                |
| NumPy        | Numerical analysis                               |
| SciPy        | Statistical testing                              |
| Statsmodels  | Statistical modeling                             |
| Matplotlib   | Visualization                                    |
| Plotly       | Interactive visualization                        |
| SQL Server   | Primary database & analytical engine             |
| SQLAlchemy   | Database connectivity                            |
| pyodbc       | SQL Server driver                                |
| Excel        | Business analysis & validation                   |
| Power BI     | Executive BI & dashboards                        |
| Streamlit    | Interactive analytical applications              |
| VS Code      | Development                                      |
| Git / GitHub | Version control & portfolio                      |

The documented Python analytical stack includes pandas, NumPy, SQLAlchemy, pyodbc, matplotlib, seaborn, Plotly, SciPy, and statsmodels.

---

# 📌 Current Scope

The project is a **portfolio-level local analytics implementation**.

Current architecture intentionally focuses on:

* Local SQL Server
* Python-based synthetic data
* Analytical SQL
* Python analytics
* Business KPIs
* Statistical analysis
* A/B testing
* Customer segmentation
* Predictive analytics
* Power BI
* Streamlit
* Reconciliation
* Documentation

It does not require Docker or a cloud production environment.

---

# 🚫 What Is Not Part of the Initial Production Scope

The project documentation explicitly excludes full production capabilities such as:

```text
Public Hosting
User Authentication
Role-Based Permissions
Enterprise Secrets Management
Load Balancing
Continuous Production Monitoring
Automated ML Retraining
Full CI/CD
Real-Time Streaming
```

These are considered future production extensions rather than requirements for the portfolio version.

---

# 🎓 What This Project Demonstrates

This project demonstrates practical experience across multiple parts of the modern analytics lifecycle:

```text
Business Analysis
        +
Data Modeling
        +
Synthetic Data Engineering
        +
Data Quality
        +
SQL Analytics
        +
Python Analytics
        +
Statistics
        +
A/B Testing
        +
Customer Analytics
        +
Machine Learning
        +
Forecasting
        +
Excel
        +
Power BI
        +
Streamlit
        +
Business Decision Support
```

The key strength is that these components are not isolated.

They are connected through a single business model, common KPI definitions, controlled data flows, and cross-tool reconciliation.

---

# 📈 Business Decision Layer

The final purpose of the project is to convert analytical output into action.

For example:

```text
High Revenue
     +
Low Margin
     ↓
Pricing / Discount Review
```

```text
High Customer Value
     +
High Churn Risk
     ↓
Retention Campaign
```

```text
High Demand
     +
Low Inventory
     ↓
Replenishment Priority
```

```text
High Returns
     +
Specific Supplier
     ↓
Supplier Quality Review
```

```text
Delivery Delays
     +
Higher Returns
     ↓
Fulfillment Improvement
```

This is what turns the project from a dashboard portfolio into a **Retail Decision Intelligence project**.

---

# ⚠️ Data & Model Limitations

Because the project uses synthetic data:

* Customer behavior does not represent actual UAE customers.
* Generated relationships influence model performance.
* ML predictions cannot be assumed to generalize to real retailers.
* Feature importance does not prove causality.
* Simulated A/B tests do not represent real-world experiments.
* Business intervention outcomes are not guaranteed.

These limitations are explicitly acknowledged in the ML documentation.

---

# ✅ Definition of a Successful Run

The project considers a run successful when:

```text
Generation      = PASS
Validation      = PASS
SQL Load        = PASS
SQL Quality     = PASS
Reconciliation  = PASS
```

And for final portfolio delivery:

```text
Analytics       = VALIDATED
ML              = VALIDATED
Dashboards      = RECONCILED
Documentation   = UPDATED
```

---

# 📚 Documentation Map

The project documentation covers the main analytical lifecycle:

```text
01  Project Brief
02  Business Requirements
03  Stakeholders & Business Questions
04  KPI Definitions
...
09  Database Architecture
10  SQL Analysis Documentation
...
13  A/B Testing Report
14  Customer Segmentation Report
15  ML Model Card
...
20  Insights & Recommendations
21  Executive Summary
24  Technical Decisions
```

The documentation is intentionally structured so that technical implementation remains traceable back to the business requirements.

---

# 🏁 Project Vision

ERG is designed to show the full path from:

> **"We have business data."**

to:

> **"We understand what happened, why it happened, what may happen next, and what management should do."**

That is the core idea behind the project.

---

## 👤 Portfolio Project

**Project:** Emirates Retail Group (ERG)

**Type:** End-to-End Retail Analytics & Machine Learning

**Market:** United Arab Emirates

**Business Model:** B2C Retail

**Channels:** Physical Stores + E-commerce

**Currency:** AED

**Data:** Synthetic

**Primary Database:** SQL Server

**Analytics:** SQL + Python + Excel

**BI:** Power BI

**Application Layer:** Streamlit

**ML:** Customer Risk / Segmentation / Forecasting

**Architecture:** Local Portfolio Analytics Platform
