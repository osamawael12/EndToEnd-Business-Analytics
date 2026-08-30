# Project Runbook

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the repeatable operating procedure for running the ERG project.

The Setup Guide explains how to configure the environment.

This Runbook explains how to operate the project after setup.


# 2. Standard Project Flow

```text
Environment Check
       ↓
Database Check
       ↓
Select Dataset Scale
       ↓
Generate Synthetic Data
       ↓
Pre-Load Validation
       ↓
Load SQL Server
       ↓
SQL Post-Load Validation
       ↓
Reconciliation
       ↓
SQL Analytics
       ↓
Excel / Python
       ↓
Statistics / A-B Testing
       ↓
Segmentation / ML
       ↓
Power BI
       ↓
Streamlit
       ↓
Recommendations
```


# 3. Open Project

From PowerShell:

```powershell
cd EndToEnd-Business-Analytics
code .
```


# 4. Activate Python Environment

Inside the VS Code terminal:

```powershell
.\.venv\Scripts\Activate.ps1
```

Expected:

```text
(.venv)
```


# 5. Verify Python

```powershell
python --version
```


# 6. Verify SQL Server Connection

Run:

```powershell
python -m python.database.connection
```

Do not start a data load if the SQL connection fails.


# 7. Verify Configuration

Review:

```text
.env
```

and:

```text
config/generation_config.yaml
```

Confirm:

- SQL Server
- Database
- Random seed
- Date range
- Dataset scale
- CSV setting


# 8. Dataset Scales

Use three operating modes.


## Development

Used for:

- Coding
- Debugging
- Unit tests


## Standard

Used for:

- SQL development
- EDA
- Dashboard development
- Integration tests


## Portfolio

Used for:

- Final project build
- Final reconciliation
- Final screenshots
- Final analytical results

Do not use Portfolio scale during every development cycle.


# 9. Run Automated Tests

Before important pipeline runs:

```powershell
pytest -v
```

Critical test failures should be fixed before continuing.


# 10. Database Preparation

Confirm:

```text
BusinessAnalyticsDB
```

exists and the required dbo tables have already been created.

Physical structure must come from SQL scripts, not pandas automatic table creation.


# 11. SQL Build Order

For a clean database build, execute:

```text
sql/01_create_database.sql
sql/02_create_tables.sql
sql/03_constraints.sql
sql/04_indexes.sql
```

Later analytical scripts are executed after data is loaded.


# 12. Run Main Pipeline

Standard command:

```powershell
python -m python.run_pipeline
```


# 13. Pipeline Stage 1 — Configuration

The pipeline reads:

- `.env`
- Generation configuration
- Random seed
- Dataset scale

Configuration errors should stop execution before generation begins.


# 14. Pipeline Stage 2 — Generation

Python creates the required datasets in dependency order.

Expected result:

A dictionary or equivalent structure containing validated pandas DataFrames.


# 15. Pipeline Stage 3 — Validation

Run critical pre-load checks.

Examples:

- PK uniqueness
- FK consistency
- Financial formulas
- Valid quantities
- Date logic
- Return logic
- Inventory logic
- Procurement logic

If any CRITICAL test fails:

```text
STOP
```

Do not load SQL Server.


# 16. Pipeline Stage 4 — SQL Load

Validated DataFrames are loaded directly into:

```text
BusinessAnalyticsDB.dbo
```

CSV is not part of the required load path.


# 17. Load Order

The load must respect foreign-key dependencies.

Recommended sequence:

```text
Calendar
Emirates
SalesChannels
Departments
Categories
Subcategories
Brands
Products
Suppliers
ProductSuppliers
Stores
Warehouses
Customers
CustomerAddresses
MarketingCampaigns
CampaignCustomers
Promotions
PurchaseOrders
PurchaseOrderItems
GoodsReceipts
Orders
OrderItems
Payments
Carriers
Shipments
Returns
InventorySnapshots
```


# 18. Pipeline Stage 5 — SQL Validation

After load, execute SQL quality controls.

Primary script:

```text
sql/05_data_quality.sql
```

Python pre-load validation does not replace SQL post-load validation.


# 19. Pipeline Stage 6 — Reconciliation

Compare generated Python data with SQL Server.

Required controls:

- Row counts
- Units
- Gross sales
- Discounts
- Net sales
- COGS
- Profit
- Returns


# 20. Reconciliation Failure

If a critical metric does not reconcile:

```text
Run Status = FAILED
```

Do not proceed to final dashboards or model reporting until investigated.


# 21. Optional CSV Export

When CSV copies are required:

```powershell
python -m python.run_pipeline --export-csv
```

Expected output:

```text
data/exports/
```

CSV remains optional.


# 22. Run SQL Analytics

After successful loading and reconciliation, execute analytical SQL scripts:

```text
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


# 23. Validate Analytical Views

Before downstream use, verify:

- View grain
- KPI calculations
- Row counts
- No accidental row multiplication
- Control totals


# 24. Run Python EDA

```powershell
python -m python.analytics.eda
```


# 25. Run Statistical Analysis

```powershell
python -m python.analytics.statistics
```


# 26. Run A/B Testing

```powershell
python -m python.analytics.ab_testing
```

Update:

```text
docs/13_AB_Testing_Report.md
```

with final validated results.


# 27. Run Customer Segmentation

```powershell
python -m python.analytics.segmentation
```

Update:

```text
docs/14_Customer_Segmentation_Report.md
```


# 28. Train ML Model

```powershell
python -m python.ml.train
```

Training must use the approved temporal feature/target design.


# 29. Evaluate ML Model

```powershell
python -m python.ml.evaluate
```

Do not select a model based only on training performance.


# 30. Save Approved Model

Approved artifacts:

```text
models/artifacts/
```

Update:

```text
docs/15_ML_Model_Card.md
```

with actual model results.


# 31. Refresh Excel

Open:

```text
excel/Analytics_Workbook.xlsx
```

Then:

- Refresh Power Query
- Refresh PivotTables
- Check Control sheet
- Verify SQL reconciliation


# 32. Refresh Power BI

Open:

```text
powerbi/Project_Report.pbix
```

Refresh SQL Server data.

Then validate:

- KPI cards
- Time intelligence
- Filters
- Returns
- DAX reconciliation


# 33. Run SQL Streamlit Application

```powershell
streamlit run streamlit/sql_dashboard/app.py
```

Validate SQL totals and filters.


# 34. Run ML Streamlit Application

```powershell
streamlit run streamlit/ml_dashboard/app.py
```

Validate:

- Model version
- Features
- Prediction
- Risk band
- What-if behavior


# 35. Logs

Pipeline logs:

```text
logs/project.log
```

Review logs after failures or final portfolio runs.


# 36. Reports

Machine-readable reports may be stored in:

```text
data/reports/
```

Examples:

```text
data_quality_report.csv
reconciliation_report.csv
statistical_test_results.csv
```


# 37. Run ID

Each major pipeline execution should have a unique RunID.

Example:

```text
20260823_193500_seed42
```

The RunID may appear in:

- Logs
- Quality reports
- Reconciliation reports


# 38. Failure — Generation

If generation fails:

1. Review terminal error.
2. Review log.
3. Fix generator/configuration.
4. Rerun generation.

SQL loading must not begin.


# 39. Failure — Validation

If validation fails:

1. Identify failed CheckID.
2. Identify table.
3. Review failed records.
4. Determine whether generator or rule is incorrect.
5. Fix root cause.
6. Regenerate.
7. Rerun validation.

Do not bypass CRITICAL checks simply to continue.


# 40. Failure — SQL Connection

Check:

- SQL Server service
- `.env`
- Instance name
- ODBC driver
- Database existence
- Windows authentication


# 41. Failure — SQL Load

If loading fails:

1. Identify failed table.
2. Review SQL error.
3. Check data types.
4. Check constraints.
5. Check FK load order.
6. Confirm transaction state.
7. Clean partial load if required.
8. Rerun controlled load.


# 42. Failure — Reconciliation

Investigate:

- Missing rows
- Duplicate rows
- Decimal rounding
- Incorrect filters
- Join multiplication
- Return handling
- Cancelled order treatment


# 43. Failure — Dashboard Mismatch

If Power BI, Excel, or Streamlit disagrees with SQL:

1. Fix analysis period.
2. Fix filters.
3. Check grain.
4. Check joins/relationships.
5. Check return logic.
6. Check KPI definition.
7. Compare against a small SQL sample.


# 44. Failure — ML Prediction Mismatch

If Streamlit prediction differs from evaluation:

Check:

- Model artifact
- Feature order
- Feature names
- Feature cutoff
- Missing-value treatment
- Scaling
- Encoding
- Model version


# 45. Development Run

Typical development loop:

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

Keep iterations small.


# 46. Standard Analytical Run

Use Standard scale when:

- SQL analytics are stable.
- Python analysis is being developed.
- Excel is being built.
- Power BI pages are being developed.
- Streamlit is being developed.


# 47. Final Portfolio Run

The final run should use the approved Portfolio configuration.

Sequence:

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
16. Train/evaluate final ML
17. Refresh Excel
18. Refresh Power BI
19. Validate Streamlit SQL
20. Validate Streamlit ML
21. Update documentation
22. Update recommendations
23. Update executive summary
24. Capture portfolio screenshots
```


# 48. Final Documentation Updates

After final analysis, update at minimum:

```text
13_AB_Testing_Report.md
14_Customer_Segmentation_Report.md
15_ML_Model_Card.md
20_Insights_and_Recommendations.md
21_Executive_Summary.md
```


# 49. Final Validation

Before declaring the project complete:

```text
SQL = Python
SQL = Excel
SQL = Power BI
SQL = Streamlit
```

for the approved control metrics and selected filter cases.


# 50. Backup / Export

Optional CSV exports may be generated for portability.

Important project artifacts should be preserved:

- Source code
- SQL scripts
- Documentation
- Model metadata
- Screenshots

Generated data can be regenerated from configuration and seed.


# 51. Do Not Do

Do not:

- Edit generated SQL data manually to fix metrics.
- Hide reconciliation failures.
- Change KPI definitions in only one tool.
- Train ML using future information.
- Treat warnings as errors without investigation.
- Treat errors as harmless warnings.
- Regenerate final data with an undocumented seed.


# 52. Definition of Successful Run

A project run is successful when:

```text
Generation = PASS
Validation = PASS
SQL Load = PASS
SQL Quality = PASS
Reconciliation = PASS
```

For final delivery:

```text
Analytics = VALIDATED
ML = VALIDATED
Dashboards = RECONCILED
Documentation = UPDATED
```


# 53. Next Step

The next document is:

`24_Technical_Decisions.md`

It will record the important architecture decisions made throughout the project and explain why they were chosen.

Examples:

- Local SQL Server instead of Docker
- Direct Python-to-SQL loading
- CSV as optional export
- Single dbo schema
- SQL Server as analytical source of truth
- Explicit SQL table definitions
- Python-generated deterministic IDs
- Temporal ML validation
- Separate Power BI and Streamlit responsibilities