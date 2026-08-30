# Database Architecture

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the physical database architecture for the ERG analytics project.

It translates the approved:

- Business requirements
- KPI definitions
- Data dictionary
- ERD
- Data generation specification
- Data quality framework

into an implementation strategy for Microsoft SQL Server.

The database will support:

- Direct Python data loading
- SQL analytics
- Excel
- Python analytics
- Power BI
- Streamlit
- Machine learning data extraction
- Reconciliation and quality control


# 2. Technology

Database Platform:

Microsoft SQL Server

Environment:

Local development machine

Development Tool:

Visual Studio Code

Python Connectivity:

SQLAlchemy + pyodbc

Authentication:

Windows Authentication by default

Containerization:

Not used


# 3. Database

Database Name:

BusinessAnalyticsDB

Primary Schema:

dbo

All project tables, views, and stored procedures will use the dbo schema.

Examples:

dbo.Customers

dbo.Products

dbo.Orders

dbo.OrderItems

dbo.InventorySnapshots


# 4. Architecture Constraint

The project deliberately uses one SQL Server schema only:

dbo

The project will not create:

- raw
- staging
- bronze
- silver
- gold

schemas.

Python performs synthetic generation and pre-load validation before data reaches the relational database.


# 5. Primary Data Flow

The main ingestion architecture is:

```text
Python Synthetic Generator
          |
          v
Python Validation
          |
          v
Validated pandas DataFrames
          |
          v
SQLAlchemy + pyodbc
          |
          v
Local SQL Server
BusinessAnalyticsDB
dbo
```

Optional branch:

```text
Validated DataFrames
        |
        v
CSV Exports
```

CSV is not required for SQL ingestion.


# 6. Source of Truth

During generation:

Python DataFrames represent the generated dataset.

After:

- Successful validation
- Successful SQL load
- Post-load SQL checks
- Reconciliation

SQL Server becomes the primary persistent analytical source of truth.

Downstream applications should primarily consume SQL Server.


# 7. Separation of Responsibilities

## Python

Python is responsible for:

- Synthetic data generation
- Random seed management
- Generation configuration
- Pre-load validation
- Dependency-aware loading
- Optional CSV exports
- Reconciliation
- Logging


## SQL Server

SQL Server is responsible for:

- Persistent relational storage
- Data types
- Primary keys
- Foreign keys
- Unique constraints
- Check constraints
- Indexes
- Post-load quality checks
- Analytical queries
- Views
- Stored procedures
- Control totals


## Analytical Tools

Excel, Power BI, Python analytics, and Streamlit should consume validated SQL data wherever appropriate.


# 8. Physical Table Groups

## Reference / Dimension-Like Tables

- dbo.Emirates
- dbo.SalesChannels
- dbo.Departments
- dbo.Categories
- dbo.Subcategories
- dbo.Brands
- dbo.Carriers
- dbo.Calendar


## Master Tables

- dbo.Customers
- dbo.CustomerAddresses
- dbo.Products
- dbo.Stores
- dbo.Warehouses
- dbo.Suppliers
- dbo.ProductSuppliers


## Marketing Tables

- dbo.MarketingCampaigns
- dbo.CampaignCustomers
- dbo.Promotions


## Sales Tables

- dbo.Orders
- dbo.OrderItems
- dbo.Payments
- dbo.Returns
- dbo.Shipments


## Inventory Tables

- dbo.InventorySnapshots


## Procurement Tables

- dbo.PurchaseOrders
- dbo.PurchaseOrderItems
- dbo.GoodsReceipts


# 9. SQL Server Data Type Strategy

## Integer Keys

Use the smallest practical integer type while leaving reasonable growth capacity.

Examples:

TINYINT

For very small reference domains such as emirates and sales channels.

SMALLINT

For smaller entities such as carriers or warehouses.

INT

For customers, products, suppliers, stores, categories.

BIGINT

For high-volume transactional entities such as:

- Orders
- OrderItems
- Payments
- Returns
- Shipments
- InventorySnapshots


# 10. Monetary Types

Financial values must not use FLOAT.

Preferred:

DECIMAL(18,2)

Examples:

- Price
- Cost
- Revenue
- Profit
- Refund
- Procurement amount

Rates may use:

DECIMAL(9,4)

Examples:

- DiscountRate


# 11. Date & Time Types

Use:

DATE

when only calendar date matters.

Use:

DATETIME2

when time-of-day may matter.

Examples:

Orders.OrderDateTime

Payments.PaymentDateTime

Shipments.ShippedDateTime

Shipments.DeliveredDateTime


# 12. Text Types

VARCHAR is preferred for generated English/system values.

Column sizes should be explicit.

Examples:

VARCHAR(30)

VARCHAR(100)

VARCHAR(200)

VARCHAR(MAX) should not be used unnecessarily.


# 13. Boolean Types

Use:

BIT

Examples:

- IsActive
- IsLoyaltyMember
- IsPrimarySupplier
- WasExposed
- Converted
- IsExperiment


# 14. Primary Keys

Every table must have a primary key.

Examples:

Customers.CustomerID

Products.ProductID

Orders.OrderID

OrderItems.OrderItemID

Payments.PaymentID

Returns.ReturnID

Primary keys must be:

- Unique
- NOT NULL
- Stable


# 15. ID Generation Strategy

Because Python generates related datasets before loading, primary-key values will normally be generated deterministically by Python.

Example:

CustomerID

1
2
3
...

ProductID

1
2
3
...

This simplifies:

- Cross-DataFrame relationships
- Reproducibility
- Direct loading
- Testing

SQL Server IDENTITY is therefore not required for the core synthetic-data load unless a later application-specific table needs database-generated identifiers.


# 16. Foreign Keys

SQL Server foreign keys will enforce core relational integrity.

Examples:

Orders.CustomerID
→ Customers.CustomerID

OrderItems.OrderID
→ Orders.OrderID

OrderItems.ProductID
→ Products.ProductID

Returns.OrderItemID
→ OrderItems.OrderItemID

Shipments.OrderID
→ Orders.OrderID

PurchaseOrders.SupplierID
→ Suppliers.SupplierID


# 17. Delete Strategy

Transactional history should not normally disappear through cascading deletes.

Therefore:

ON DELETE CASCADE

should generally be avoided for core business transactions.

Examples:

Deleting a customer should not automatically delete historical orders.

Deleting a product should not delete historical sales.

Master entities should generally be deactivated through fields such as:

IsActive

or:

DiscontinuedDate

rather than physically deleted.


# 18. Unique Constraints

Candidate unique constraints include:

Emirates.EmirateCode

Customers.CustomerNumber

Products.SKU

Orders.OrderNumber

PurchaseOrders.PurchaseOrderNumber

Potential bridge-table uniqueness:

ProductID + SupplierID

CampaignID + CustomerID


# 19. Check Constraints

SQL Server should enforce straightforward domain rules where practical.

Examples:

Quantity > 0

UnitListPrice >= 0

UnitCost >= 0

DiscountRate BETWEEN 0 AND 1

ReturnQuantity > 0

OnHandQuantity >= 0

ReservedQuantity >= 0

CampaignCost >= 0

OrderedQuantity > 0

UnitPurchaseCost >= 0


Complex cross-table rules remain part of validation queries rather than CHECK constraints.


# 20. NULL Strategy

NULL is allowed only where it has a documented business meaning.

Examples:

Customers.DateOfBirth

Optional.


Orders.StoreID

NULL for e-commerce.


Orders.ShippingAddressID

May be NULL for store transactions.


Orders.CampaignID

NULL when no campaign is attributed.


OrderItems.PromotionID

NULL when no promotion applies.


Products.DiscontinuedDate

NULL while not discontinued.


# 21. Loading Order

Python must load parent tables before dependent tables.

Recommended order:

1. Calendar
2. Emirates
3. SalesChannels
4. Departments
5. Categories
6. Subcategories
7. Brands
8. Products
9. Suppliers
10. ProductSuppliers
11. Stores
12. Warehouses
13. Customers
14. CustomerAddresses
15. MarketingCampaigns
16. CampaignCustomers
17. Promotions
18. PurchaseOrders
19. PurchaseOrderItems
20. GoodsReceipts
21. Orders
22. OrderItems
23. Payments
24. Carriers
25. Shipments
26. Returns
27. InventorySnapshots

The final implementation must respect all foreign-key dependencies.


# 22. Direct Python-to-SQL Loading

Python will connect using:

SQLAlchemy

and:

pyodbc

Conceptual flow:

```python
engine = get_engine()

df.to_sql(
    name="Customers",
    con=engine,
    schema="dbo",
    if_exists="append",
    index=False
)
```

Production project code will wrap loading with:

- Explicit table mapping
- Chunking
- Logging
- Error handling
- Transactions where appropriate
- Reconciliation


# 23. Bulk Loading

High-volume tables require efficient loading.

Examples:

- Orders
- OrderItems
- InventorySnapshots

The connection should support:

fast_executemany=True

Data should be loaded in controlled chunks.

Chunk sizes will be benchmarked during implementation rather than assumed to be universally optimal.


# 24. Transaction Strategy

Related load operations should use controlled transactions where practical.

Desired behavior:

```text
Begin Load
   |
   +-- Load dataset/table
   |
   +-- Validate execution
   |
Success?
   |
   +-- Yes → Commit
   |
   +-- No → Rollback
```

A failed load must not silently leave an apparently complete dataset.


# 25. Full Refresh Strategy

The initial project will primarily support reproducible full dataset builds.

Development workflow:

Generate
→ Validate
→ Clear/Rebuild controlled data
→ Load
→ Reconcile

This is appropriate because the project uses synthetic data generated from a known seed.


# 26. Incremental Loading

Incremental loading is not required for the initial project.

It may be added later as an extension.

The initial goal is correctness and reproducibility before adding ingestion complexity.


# 27. Table Creation Responsibility

SQL scripts own physical database creation.

Python must not silently redesign SQL tables based on pandas dtypes.

Therefore:

SQL:

Creates tables explicitly.

Python:

Appends data into existing tables.


Important:

`to_sql(if_exists="replace")`

must not be used for core project tables because it may destroy:

- Constraints
- Indexes
- Data types
- Relationships


# 28. SQL Script Execution Order

Physical SQL scripts will be executed in this sequence:

```text
01_create_database.sql
02_create_tables.sql
03_constraints.sql
04_indexes.sql
05_data_quality.sql
06_analysis_queries.sql
07_rfm_analysis.sql
08_cohort_retention.sql
09_customer_analytics.sql
10_product_analytics.sql
11_marketing_analytics.sql
12_profitability_analysis.sql
13_views.sql
14_stored_procedures.sql
15_reconciliation.sql
```


# 29. Index Strategy

Indexes must support actual query and relationship patterns.

All primary keys receive their required index structure.

Foreign-key columns frequently used in joins are strong index candidates.

Examples:

Orders.CustomerID

Orders.OrderDateTime

Orders.StoreID

Orders.ChannelID

OrderItems.OrderID

OrderItems.ProductID

Returns.OrderItemID

Shipments.OrderID

InventorySnapshots.ProductID

InventorySnapshots.SnapshotDate

PurchaseOrders.SupplierID


# 30. Composite Index Candidates

Potential composite indexes include:

Orders:

(OrderDateTime, ChannelID)

OrderItems:

(ProductID, OrderID)

InventorySnapshots:

(SnapshotDate, ProductID)

CampaignCustomers:

(CampaignID, CustomerID)

PurchaseOrderItems:

(PurchaseOrderID, ProductID)

Final index choices must be evaluated against actual analytical queries.


# 31. Over-Indexing Rule

Indexes improve reads but add:

- Storage
- Insert cost
- Maintenance cost

Therefore, indexes will not be created merely because a column exists.

Each non-essential index should support a demonstrated workload.


# 32. Analytical Views

SQL views will expose reusable business logic.

Potential views:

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


Views should reduce duplicated business logic across:

- Power BI
- Streamlit
- Python
- Excel


# 33. Stored Procedures

Stored procedures may support repeatable parameterized analytics.

Potential examples:

dbo.usp_GetSalesPerformance

dbo.usp_GetCustomerProfile

dbo.usp_GetProductPerformance

dbo.usp_GetInventoryRisk

dbo.usp_GetStorePerformance


Stored procedures will only be added when they provide clear value over a view or parameterized query.


# 34. Analytical Tables

Permanent analytical tables should not be created unnecessarily.

Views and queries are preferred when calculations are reproducible at acceptable performance.

Persisted analytical tables may be introduced only when justified by:

- Performance
- Expensive repeated calculations
- Application requirements


# 35. Database Connection Configuration

Connection information must not be hard-coded.

Local settings belong in:

.env

Example:

```text
DB_SERVER=localhost
DB_NAME=BusinessAnalyticsDB
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_TRUSTED_CONNECTION=yes
```


Alternative SQL Server instance example:

```text
DB_SERVER=.\SQLEXPRESS
```


# 36. Python Connection Layer

Only the database connection module should construct the main connection configuration.

Recommended:

python/database/connection.py

Other modules should reuse this connection layer.

Benefits:

- No duplicated connection strings
- Easier maintenance
- Safer configuration
- Consistent behavior


# 37. Credentials & Security

Never commit:

.env

Passwords

Connection secrets

Real credentials


Git should contain only:

.env.example


Windows Authentication is preferred for the local development environment where available.


# 38. SQL Injection Protection

Streamlit and other applications must never concatenate untrusted user input directly into SQL statements.

Use:

- Parameterized queries
- Stored procedures
- Validated filter values

where appropriate.


# 39. Post-Load Validation

After each full load, SQL Server must validate:

- Row counts
- PK uniqueness
- FK integrity
- Required fields
- Financial formulas
- Date logic
- Returns
- Inventory rules
- Procurement relationships

Python success alone does not define database success.


# 40. Reconciliation Architecture

Reconciliation occurs between:

```text
Generated Python DataFrames
          |
          v
      SQL Server
          |
    +-----+-----+---------+
    |           |         |
 Python       Excel    Power BI
                          |
                       Streamlit
```

SQL Server becomes the control source after successful persistence and validation.


# 41. Control Totals

Core SQL control totals include:

- Customers
- Orders
- Order items
- Units sold
- Gross sales
- Discounts
- Net revenue
- COGS
- Gross profit
- Returned units
- Returned sales value

These figures will be used to validate downstream tools.


# 42. Logging

Python load operations should log:

- Pipeline run ID
- Start time
- End time
- Table
- Rows attempted
- Rows loaded
- Errors
- Reconciliation status


Logs will initially be written to:

logs/project.log


# 43. Pipeline Run Identification

Each full generation/load execution should eventually receive a unique RunID.

Example:

```text
20260315_184500_seed42
```

This allows debugging and reproducibility without requiring a separate staging architecture.


# 44. Failure Handling

If generation fails:

No SQL load begins.


If critical pre-load validation fails:

No SQL load begins.


If SQL insertion fails:

The error is logged and the affected transaction should roll back where applicable.


If reconciliation fails:

The run is marked failed and downstream analytical outputs should not be treated as validated.


# 45. Development vs Portfolio Scale

The physical database design should support the same schema across:

Development

Standard

Portfolio

Only data volume changes.

This prevents maintaining different database designs for different environments.


# 46. Performance Principles

Performance optimization should follow measurement.

Process:

1. Write correct query.
2. Inspect execution behavior.
3. Identify bottleneck.
4. Add/revise index where justified.
5. Retest.

Correctness takes priority over premature optimization.


# 47. Database Naming Standards

Tables:

PascalCase

Examples:

OrderItems

InventorySnapshots


Primary Keys:

<Entity>ID


Foreign Keys:

Same name as referenced PK where practical.


Views:

vw_<Purpose>


Stored Procedures:

usp_<Purpose>


Indexes:

IX_<Table>_<Columns>


Unique constraints:

UQ_<Table>_<Columns>


Check constraints:

CK_<Table>_<Rule>


Foreign keys:

FK_<Child>_<Parent>


# 48. Database Documentation

Every table must ultimately document:

- Purpose
- Grain
- Primary key
- Foreign keys
- Important constraints
- Index strategy

Every reusable view should document:

- Business purpose
- Grain
- Main calculations

Every stored procedure should document:

- Purpose
- Parameters
- Output
- Example usage


# 49. Architecture Validation Checklist

Before Python data loading begins:

- Database exists.
- dbo schema is available.
- All required tables exist.
- Data types match the Data Dictionary.
- Primary keys exist.
- Unique constraints exist.
- Foreign keys exist.
- Check constraints exist.
- Required indexes exist.
- Python connection succeeds.
- Load order is defined.
- Pre-load validation is operational.


# 50. Definition of Database Success

The database architecture is considered successfully implemented when:

- All approved entities exist in SQL Server.
- Relationships match the ERD.
- Constraints protect critical rules.
- Python can load validated data directly.
- High-volume tables load reliably.
- Post-load quality checks pass.
- SQL and Python reconcile.
- Analytical views can support downstream tools.
- Connection details remain outside source code.


# 51. Next Step

The database architecture is now defined.

The next documentation file is:

10_SQL_Analysis_Documentation.md

That document will define the SQL analytical workstream and map the planned SQL analyses to the approved business questions, including:

- Sales analysis
- Growth
- Profitability
- Customers
- RFM
- Cohorts
- Retention
- Products
- Pareto
- Marketing
- A/B support
- Returns
- Inventory
- Suppliers
- Fulfillment
- Window functions
- Views
- Stored procedures

The actual SQL scripts will be implemented after the documentation and physical table definitions are aligned.