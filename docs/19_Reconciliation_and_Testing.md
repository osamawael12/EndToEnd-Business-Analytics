# Reconciliation & Testing Framework

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the project-wide testing and reconciliation framework.

The objective is to prove that data remains structurally correct and analytically consistent throughout the complete pipeline:

```text
Python Generation
       ↓
Python Validation
       ↓
SQL Server
       ↓
SQL Analytics
       ↓
Excel / Python / Power BI / Streamlit
       ↓
Machine Learning
```

A dashboard or model is not considered valid simply because it runs successfully.

Critical outputs must be tested and reconciled.


# 2. Testing Layers

The project contains several testing layers:

1. Synthetic data-generation tests
2. Pre-load data-quality tests
3. SQL database tests
4. Post-load reconciliation
5. Financial reconciliation
6. Analytical query testing
7. Cross-tool reconciliation
8. ML pipeline testing
9. Streamlit application testing


# 3. Testing Principle

Tests should answer:

- Was the correct amount of data generated?
- Are relationships valid?
- Are business rules respected?
- Are financial calculations correct?
- Did SQL receive all expected rows?
- Do downstream tools calculate the same KPIs?
- Does ML use the correct features?
- Does Streamlit return trusted outputs?


# 4. Test Severity

Tests may be classified as:

## CRITICAL

Failure invalidates the pipeline.

Examples:

- Broken foreign key
- Revenue mismatch
- Missing SQL rows
- Return quantity exceeding sold quantity


## ERROR

Major issue requiring correction before final delivery.


## WARNING

Unexpected result requiring investigation but not necessarily pipeline failure.


## INFO

Diagnostic information.


# 5. Python Generation Tests

Primary test file:

```text
tests/test_generation.py
```

The generator should be tested for:

- Reproducibility
- Expected tables
- Required columns
- Valid generated row counts
- Primary key uniqueness
- Generation dependencies


# 6. Reproducibility Test

Given the same:

- Configuration
- Random seed

the generator should reproduce the same intended dataset.

Default seed:

```text
42
```


# 7. Required Dataset Test

The master generator must produce all expected datasets.

Expected entities include:

- Calendar
- Emirates
- SalesChannels
- Departments
- Categories
- Subcategories
- Brands
- Products
- Suppliers
- ProductSuppliers
- Stores
- Warehouses
- Customers
- CustomerAddresses
- MarketingCampaigns
- CampaignCustomers
- Promotions
- PurchaseOrders
- PurchaseOrderItems
- GoodsReceipts
- Orders
- OrderItems
- Payments
- Carriers
- Shipments
- Returns
- InventorySnapshots


# 8. Primary Key Tests

For every table:

```text
Primary Key IS NOT NULL
```

and:

```text
Primary Key IS UNIQUE
```

Example:

```python
assert df["CustomerID"].notna().all()
assert df["CustomerID"].is_unique
```


# 9. Foreign Key Tests

Examples:

```text
Orders.CustomerID
⊆
Customers.CustomerID
```

```text
OrderItems.OrderID
⊆
Orders.OrderID
```

```text
OrderItems.ProductID
⊆
Products.ProductID
```

```text
Returns.OrderItemID
⊆
OrderItems.OrderItemID
```

Every required foreign key must resolve.


# 10. Business Rule Tests

Examples:

```text
Quantity > 0
```

```text
UnitListPrice >= 0
```

```text
UnitCost >= 0
```

```text
0 <= DiscountRate <= 1
```

```text
ReturnQuantity > 0
```


# 11. Temporal Tests

Examples:

```text
Customer JoinDate
<=
OrderDate
```

```text
Product LaunchDate
<=
OrderDate
```

```text
OrderDate
<=
ReturnDate
```

```text
OrderDateTime
<=
ShippedDateTime
```

```text
ShippedDateTime
<=
DeliveredDateTime
```

```text
PurchaseOrderDate
<=
ReceiptDate
```


# 12. Financial Unit Tests

For every order item:

```text
GrossSalesAmount
=
Quantity × UnitListPrice
```

```text
DiscountAmount
=
GrossSalesAmount × DiscountRate
```

```text
NetSalesAmount
=
GrossSalesAmount - DiscountAmount
```

```text
COGSAmount
=
Quantity × UnitCost
```

```text
GrossProfitAmount
=
NetSalesAmount - COGSAmount
```

Recommended monetary tolerance:

```text
0.01 AED
```


# 13. Return Tests

For every OrderItem:

```text
SUM(ReturnQuantity)
<=
Original Quantity
```

Also validate:

- Return occurs after purchase.
- Refund amount is non-negative.
- Return reason is valid.


# 14. Inventory Tests

Validate:

```text
OnHandQuantity >= 0
ReservedQuantity >= 0
AvailableQuantity >= 0
```

Where applicable:

```text
AvailableQuantity
=
OnHandQuantity - ReservedQuantity
```

Inventory location rule:

Exactly one of:

```text
StoreID
WarehouseID
```

must be populated.


# 15. Procurement Tests

Validate:

```text
OrderedQuantity > 0
```

```text
UnitPurchaseCost >= 0
```

```text
OrderedAmount
=
OrderedQuantity × UnitPurchaseCost
```

Goods receipts must reference valid purchase-order items.


# 16. A/B Experiment Tests

Validate:

- Customer assignment is unique per experiment.
- Groups are Control or Treatment.
- Assignment occurs before outcome.
- Customers are not in both groups.
- Conversion values are valid.
- Group ratio is reasonably consistent with experiment design.


# 17. Pre-Load Validation Gate

Primary validation code:

```text
python/validation/data_validator.py
```

Pipeline rule:

```text
Critical Failure
      ↓
STOP
      ↓
Do Not Load SQL
```

Only validated data proceeds to SQL Server.


# 18. Database Connection Test

Primary test file:

```text
tests/test_database.py
```

Validate:

- SQL Server is reachable.
- BusinessAnalyticsDB exists.
- Connection uses configured environment settings.
- Required dbo tables exist.


# 19. SQL Schema Tests

Verify that physical SQL tables match the approved architecture.

Check:

- Table names
- Column names
- Data types
- Primary keys
- Foreign keys
- Unique constraints
- Check constraints


# 20. SQL Row-Count Reconciliation

After loading:

For every generated table:

```text
Python Row Count
=
SQL Server Row Count
```

Example:

```text
Python Customers = 100,000
SQL Customers    = 100,000
```

Mismatch:

CRITICAL


# 21. Row-Count Reconciliation Table

The reconciliation process should produce results such as:

```text
Table              Python       SQL        Status
-------------------------------------------------
Customers           100000      100000     PASS
Products              4000        4000     PASS
Orders              850000      850000     PASS
OrderItems         2400000     2400000     PASS
Returns             120000      120000     PASS
```

Numbers above are illustrative.


# 22. Financial Aggregate Reconciliation

Compare Python-generated totals with SQL.

Required controls:

```text
Gross Sales
Discount Amount
Net Sales
COGS
Gross Profit
Units Sold
Returned Units
Returned Sales Value
```


# 23. Financial Reconciliation Rule

Conceptually:

```text
ABS(Python Value - SQL Value)
<=
Approved Tolerance
```

For aggregated financial values, tolerance must account only for legitimate decimal rounding.

Large unexplained differences are not acceptable.


# 24. SQL Independent Validation

SQL must independently recalculate important formulas.

Do not simply compare stored columns.

Example:

Compare:

```text
Stored NetSalesAmount
```

with:

```text
Quantity × UnitListPrice × (1 - DiscountRate)
```

This catches incorrect generated derived fields.


# 25. SQL Referential Validation

Although foreign keys provide structural protection, post-load analytical checks should confirm:

- No orphan orders
- No orphan order items
- No orphan returns
- No orphan shipments
- No orphan procurement lines


# 26. Analytical Query Tests

Important SQL analytical outputs should be tested against simpler control queries.

Examples:

Monthly revenue total:

```text
SUM(Monthly Revenue)
=
Overall Revenue
```

Channel revenue:

```text
SUM(Revenue by Channel)
=
Overall Revenue
```

when categories are mutually exclusive and filters match.


# 27. Grain Testing

Every analytical output must have a documented grain.

Example:

```text
vw_SalesDetail
Grain = One OrderItem
```

Test:

```text
COUNT(*)
=
COUNT(DISTINCT OrderItemID)
```

when one row per OrderItem is expected.


# 28. Join Multiplication Tests

Special attention is required when joining sales to:

- Payments
- Returns
- Shipments

Example risk:

```text
1 Order
×
3 OrderItems
×
2 Payments
=
6 joined rows
```

Revenue could accidentally double.

Tests must detect these situations.


# 29. Excel Reconciliation

Excel must reconcile with SQL Server.

Required checks:

```text
SQL Orders = Excel Orders
SQL Units = Excel Units
SQL Revenue = Excel Revenue
SQL COGS = Excel COGS
SQL Profit = Excel Profit
SQL Returns = Excel Returns
```


# 30. Excel Filter Tests

Test selected slices.

Example:

```text
2025
Dubai
E-commerce
Electronics
```

Excel totals should match an equivalent SQL query.


# 31. Python Analytics Reconciliation

Python analytical scripts reading SQL should reproduce approved SQL control values.

Test:

- Revenue
- Orders
- Customers
- Profit
- Returns

before deeper statistical analysis.


# 32. Power BI Reconciliation

Power BI DAX must reconcile with SQL controls.

Required measures:

- Revenue
- Gross profit
- Margin
- Orders
- Customers
- Units
- AOV
- Returns


# 33. Power BI Filter Testing

Test more than grand totals.

Example scenarios:

```text
Dubai + 2025
```

```text
E-commerce + Fashion
```

```text
Abu Dhabi + Physical Store + 2024
```

SQL and Power BI must agree.


# 34. Power BI Time Intelligence Testing

Validate:

- MTD
- QTD
- YTD
- Previous year
- YoY growth

against equivalent SQL calculations for selected periods.


# 35. Streamlit SQL App Testing

Validate:

- Connection
- Query parameterization
- Filter results
- KPI values
- Empty states
- Downloads
- Error handling


# 36. Streamlit KPI Reconciliation

Example:

```text
SQL Revenue
=
Streamlit Revenue
```

for identical filters.


# 37. Streamlit Download Testing

Downloaded files must:

- Respect active filters.
- Match displayed results.
- Contain expected columns.
- Use valid encoding.
- Avoid unexpected duplicate rows.


# 38. ML Dataset Tests

Before training, validate:

- One row per eligible customer.
- Required features exist.
- Target exists.
- Feature types are correct.
- Missing values are handled.
- Target values are valid.
- Cutoff logic is correct.


# 39. ML Leakage Tests

Ensure:

```text
Feature Date
<=
Prediction Cutoff
```

Future information must not appear in training features.

Examples of prohibited leakage:

- Future orders
- Future returns
- Future campaign responses


# 40. ML Split Tests

Verify temporal ordering:

```text
Training Period
<
Validation Period
<
Test Period
```

No test observations should be used during model selection.


# 41. ML Pipeline Consistency

The same preprocessing pipeline must be used in:

- Training
- Evaluation
- Streamlit prediction

A sample record should produce consistent transformed features and prediction outputs.


# 42. ML Probability Tests

Predicted probabilities must satisfy:

```text
0 <= Probability <= 1
```


# 43. ML Reproducibility

With the same:

- Dataset
- Random seed
- Features
- Model configuration

training should produce reproducible results within expected algorithm behavior.


# 44. Streamlit ML Tests

Test:

- Model artifact loading
- Model version
- Feature availability
- Single-customer prediction
- Scenario prediction
- Risk-band assignment
- Invalid input handling
- Missing customer handling


# 45. Training vs Serving Prediction Test

Select sample customers.

Compare:

```text
Evaluation Prediction
vs
python/ml/predict.py
vs
Streamlit Prediction
```

They must match within acceptable numeric tolerance.


# 46. Test Files

Primary automated test structure:

```text
tests/
├── test_generation.py
├── test_validation.py
├── test_database.py
└── test_reconciliation.py
```

Additional test files may be added as implementation grows.


# 47. Pytest

Python automated tests should use:

```text
pytest
```

Command:

```powershell
pytest
```

or:

```powershell
pytest -v
```


# 48. Test Categories

Tests may later use markers such as:

```text
unit
integration
database
slow
```

This allows fast development tests to run separately from full SQL integration tests.


# 49. Development Dataset Testing

Most automated development tests should use smaller datasets.

There is no need to generate millions of rows for every unit test.

Workflow:

```text
Small deterministic dataset
→ Unit tests

Standard dataset
→ Integration tests

Portfolio dataset
→ Final reconciliation
```


# 50. Test Report

The final project should produce a testing summary.

Potential fields:

```text
TestID
TestName
System
Severity
Expected
Actual
Status
ExecutionTime
Notes
```


# 51. Reconciliation Report

Potential output:

```text
data/reports/reconciliation_report.csv
```

Example:

```text
Metric,Python,SQL,Status
Customers,100000,100000,PASS
Orders,850000,850000,PASS
NetRevenue,245000000,245000000,PASS
```


# 52. Quality Report

Potential output:

```text
data/reports/data_quality_report.csv
```

This remains separate from reconciliation because:

Data Quality asks:

"Is the data valid?"

Reconciliation asks:

"Do systems agree?"


# 53. Pipeline Run ID

Every full pipeline execution should eventually have a RunID.

Example:

```text
20260823_153000_seed42
```

Reports and logs can reference this ID.


# 54. Pipeline Success Criteria

A complete pipeline run succeeds only when:

```text
Generation PASS
      ↓
Validation PASS
      ↓
SQL Load PASS
      ↓
SQL Quality PASS
      ↓
Reconciliation PASS
```

If a critical stage fails:

```text
Pipeline Status = FAILED
```


# 55. Dashboard Validation Rule

A dashboard is not considered complete until:

- Main KPIs reconcile.
- Important filters reconcile.
- Date logic reconciles.
- Return treatment is correct.
- No known join duplication exists.


# 56. Model Validation Rule

An ML model is not considered complete until:

- Feature dataset passes tests.
- Leakage checks pass.
- Temporal split is valid.
- Baseline comparison exists.
- Test-set metrics are documented.
- Training/serving consistency passes.


# 57. Manual Testing

Not all tests need to be automated.

Manual validation may be appropriate for:

- Dashboard visual behavior
- Drill-through
- Tooltip correctness
- Streamlit navigation
- Excel scenario usability

Manual test cases should still be documented.


# 58. Regression Testing

When important business logic changes, rerun relevant tests.

Example:

Changing return calculation requires retesting:

- Revenue after returns
- Profit after returns
- Power BI return metrics
- Excel return analysis
- Streamlit return outputs


# 59. Common Failure Examples

## Failure A

Python:

```text
Orders = 850,000
```

SQL:

```text
Orders = 849,998
```

Action:

Stop and investigate missing load rows.


## Failure B

SQL Revenue:

```text
AED 245M
```

Power BI:

```text
AED 490M
```

Likely issue:

Join multiplication or relationship problem.


## Failure C

Model evaluation probability:

```text
0.72
```

Streamlit:

```text
0.54
```

Likely issue:

Training-serving preprocessing mismatch.


# 60. Final Reconciliation Matrix

The final project should validate:

```text
                 SQL   Python   Excel   Power BI   Streamlit
Customers         ✓      ✓       ✓        ✓          ✓
Orders            ✓      ✓       ✓        ✓          ✓
Units             ✓      ✓       ✓        ✓          ✓
Revenue           ✓      ✓       ✓        ✓          ✓
Profit            ✓      ✓       ✓        ✓          ✓
Returns           ✓      ✓       ✓        ✓          ✓
```

SQL Server becomes the reference after successful database validation.


# 61. Definition of Done

Testing and reconciliation are complete when:

- Generation tests pass.
- Critical validation tests pass.
- SQL schema tests pass.
- All loaded row counts reconcile.
- Financial totals reconcile.
- Referential integrity passes.
- Important analytical views pass grain tests.
- Excel reconciles with SQL.
- Python analytics reconcile with SQL.
- Power BI reconciles with SQL.
- Streamlit reconciles with SQL.
- ML leakage checks pass.
- ML serving matches training.
- Critical failures are documented and resolved.
- Final reconciliation report is available.


# 62. Next Step

The next document is:

`20_Insights_and_Recommendations.md`

That document will define how analytical findings will be converted into management recommendations using:

```text
Finding
→ Evidence
→ Business Impact
→ Recommendation
→ Priority
→ Expected Benefit
→ Risk / Limitation
→ Success KPI
```

Actual recommendations will only be populated after the data has been generated and analyzed.