# Project Setup Guide

## Emirates Retail Group (ERG)

## 1. Purpose

This document explains how to configure the ERG project on a local development machine.

The project uses:

- Windows
- Visual Studio Code
- Python
- Microsoft SQL Server
- Microsoft ODBC Driver
- Git

Docker is not required.


# 2. Project Architecture

```text
VS Code
  |
  +-- Python
  |     |
  |     +-- Synthetic Data Generation
  |     +-- Validation
  |     +-- SQL Loading
  |     +-- Analytics
  |     +-- Machine Learning
  |
  +-- SQL Server (Local)
  |     |
  |     +-- BusinessAnalyticsDB
  |             |
  |             +-- dbo
  |
  +-- Power BI
  |
  +-- Excel
  |
  +-- Streamlit
```


# 3. Prerequisites

Install the following before running the project:

## Visual Studio Code

Required for project development.

Recommended extensions:

- Python
- Jupyter
- SQL Server (mssql)


## Python

Recommended:

Python 3.11+


Check installation:

```powershell
python --version
```


## Microsoft SQL Server

SQL Server must be installed and running locally.


## Microsoft ODBC Driver for SQL Server

Recommended:

ODBC Driver 18 for SQL Server


## Git

Check:

```powershell
git --version
```


# 4. Open the Project

From PowerShell:

```powershell
cd EndToEnd-Business-Analytics
code .
```


# 5. Create Virtual Environment

From the project root:

```powershell
python -m venv .venv
```


# 6. Activate Virtual Environment

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

After activation, the terminal should show:

```text
(.venv)
```


# 7. PowerShell Execution Policy

If PowerShell blocks environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

This changes policy only for the current PowerShell process.


# 8. Upgrade pip

```powershell
python -m pip install --upgrade pip
```


# 9. Install Dependencies

```powershell
pip install -r requirements.txt
```


# 10. Main Python Dependencies

The project may use:

```text
pandas
numpy
faker
sqlalchemy
pyodbc
python-dotenv
PyYAML
scipy
statsmodels
scikit-learn
matplotlib
seaborn
plotly
streamlit
joblib
jupyter
pytest
openpyxl
```


# 11. Confirm ODBC Driver

From Python:

```powershell
python -c "import pyodbc; print(pyodbc.drivers())"
```

Verify that output contains:

```text
ODBC Driver 18 for SQL Server
```


# 12. Environment Configuration

The project uses:

```text
.env
```

for local machine configuration.

The repository contains:

```text
.env.example
```

Copy it if `.env` does not exist:

```powershell
Copy-Item .env.example .env
```


# 13. Example .env

```text
DB_SERVER=localhost
DB_NAME=BusinessAnalyticsDB
DB_DRIVER=ODBC Driver 18 for SQL Server
DB_TRUSTED_CONNECTION=yes
DB_TRUST_SERVER_CERTIFICATE=yes

RANDOM_SEED=42
EXPORT_CSV=false
```


# 14. SQL Server Instance

The correct `DB_SERVER` depends on the local SQL Server installation.

Possible examples:

```text
DB_SERVER=localhost
```

or:

```text
DB_SERVER=.\SQLEXPRESS
```

or:

```text
DB_SERVER=YOUR-PC\SQLEXPRESS
```

Use the same server/instance that works in the local SQL tooling.


# 15. Authentication

The default local design uses Windows Authentication.

No database password should be stored in source code.

If SQL Server authentication is later used, credentials must remain outside Git.


# 16. Git Security

`.env` must be listed in:

```text
.gitignore
```

Never commit:

- Passwords
- Tokens
- Private connection strings
- Credentials


# 17. Create Database

Open:

```text
sql/01_create_database.sql
```

Run it against the local SQL Server.

Expected database:

```text
BusinessAnalyticsDB
```


# 18. Create Physical Tables

After the physical schema scripts are implemented, run:

```text
sql/02_create_tables.sql
```

This creates the approved dbo tables.


# 19. Constraints

Run:

```text
sql/03_constraints.sql
```

This will create:

- Foreign keys
- Unique constraints
- Check constraints


# 20. Indexes

Run:

```text
sql/04_indexes.sql
```

Indexes should only reflect the approved query and relationship strategy.


# 21. SQL Script Order

SQL files should generally be executed in numerical order:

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


# 22. Test Python Imports

Run:

```powershell
python -c "import pandas, numpy, sqlalchemy, pyodbc; print('Python dependencies OK')"
```

Expected:

```text
Python dependencies OK
```


# 23. Test SQL Connection

Run:

```powershell
python -m python.database.connection
```

Expected result:

A successful connection to:

```text
BusinessAnalyticsDB
```


# 24. Configuration

Synthetic data-generation settings are stored in:

```text
config/generation_config.yaml
```

Potential settings include:

- Seed
- Date range
- Dataset scale
- Customer count
- Product count
- Store count
- Supplier count
- CSV export settings


# 25. Development Dataset

During implementation, use the development scale first.

Purpose:

- Faster iteration
- Easier debugging
- Faster testing

Do not start development by generating millions of rows.


# 26. Run Tests

Run:

```powershell
pytest -v
```

Critical tests should pass before a full database load.


# 27. Run Data Pipeline

After the generator and database are implemented:

```powershell
python -m python.run_pipeline
```

Expected process:

```text
Configuration
      ↓
Generation
      ↓
Validation
      ↓
SQL Connection
      ↓
SQL Load
      ↓
Post-Load Validation
      ↓
Reconciliation
```


# 28. Optional CSV Export

To request CSV output:

```powershell
python -m python.run_pipeline --export-csv
```

CSV files should be written to:

```text
data/exports/
```

CSV is optional and is not required for SQL loading.


# 29. Check Logs

Pipeline logs:

```text
logs/project.log
```

Review logs when:

- Generation fails
- Validation fails
- SQL load fails
- Reconciliation fails


# 30. Check Reports

Generated validation/reconciliation reports may appear under:

```text
data/reports/
```

Examples:

```text
data_quality_report.csv
reconciliation_report.csv
```


# 31. Run Python EDA

After SQL validation and reconciliation:

```powershell
python -m python.analytics.eda
```


# 32. Run Statistical Analysis

```powershell
python -m python.analytics.statistics
```


# 33. Run A/B Analysis

```powershell
python -m python.analytics.ab_testing
```


# 34. Run Customer Segmentation

```powershell
python -m python.analytics.segmentation
```


# 35. Train ML Model

After ML features and target are finalized:

```powershell
python -m python.ml.train
```


# 36. Evaluate ML Model

```powershell
python -m python.ml.evaluate
```


# 37. Model Artifacts

Approved model artifacts are stored under:

```text
models/artifacts/
```


# 38. Run SQL Streamlit App

```powershell
streamlit run streamlit/sql_dashboard/app.py
```


# 39. Run ML Streamlit App

```powershell
streamlit run streamlit/ml_dashboard/app.py
```


# 40. Excel

Workbook:

```text
excel/Analytics_Workbook.xlsx
```

Excel should connect to:

```text
BusinessAnalyticsDB
```

through Power Query.


# 41. Power BI

Report:

```text
powerbi/Project_Report.pbix
```

Primary data source:

Local SQL Server

Database:

```text
BusinessAnalyticsDB
```


# 42. Recommended Development Order

Do not develop every tool simultaneously.

Recommended order:

```text
1. Documentation
2. SQL Physical Schema
3. Python Generation
4. Python Validation
5. SQL Loading
6. Reconciliation
7. SQL Analytics
8. Excel
9. Python EDA
10. Statistics
11. A/B Testing
12. Segmentation
13. ML
14. Power BI
15. Streamlit SQL
16. Streamlit ML
17. Recommendations
```


# 43. Common SQL Connection Problems

## SQL Server Not Running

Confirm the SQL Server service is running.


## Wrong Instance Name

Check `.env`.

Example:

```text
localhost
```

may need to be:

```text
.\SQLEXPRESS
```


## Missing ODBC Driver

Check:

```powershell
python -c "import pyodbc; print(pyodbc.drivers())"
```


## Certificate Error

For local development, verify:

```text
TrustServerCertificate=yes
```

is configured appropriately.


# 44. Common Python Problems

## Module Not Found

Confirm:

```text
(.venv)
```

is active.

Then:

```powershell
pip install -r requirements.txt
```


## Wrong Python Interpreter in VS Code

Select the interpreter from:

```text
.venv
```


# 45. Clean Environment Test

Before final portfolio delivery, the project should be tested from a clean setup process:

```text
Clone
↓
Create venv
↓
Install requirements
↓
Configure .env
↓
Create database
↓
Run schema scripts
↓
Run pipeline
↓
Validate
```

This confirms the project is genuinely reproducible.


# 46. Setup Completion Checklist

Before development continues, verify:

- VS Code opens project.
- Python works.
- `.venv` exists.
- Dependencies install.
- ODBC Driver is available.
- SQL Server is running.
- `.env` is configured.
- BusinessAnalyticsDB exists.
- Python can connect to SQL Server.
- Git ignores `.env`.


# 47. Definition of Done

Local project setup is complete when:

- Python virtual environment works.
- Required packages are installed.
- SQL Server connection succeeds.
- BusinessAnalyticsDB is accessible.
- Project configuration is externalized.
- `.env` is protected from Git.
- SQL scripts can be executed from the local environment.
- Python can communicate directly with SQL Server.
- Tests can run from VS Code terminal.


# 48. Next Step

The next document is:

`23_Project_Runbook.md`

It will describe the repeatable operating procedure for the project after setup, including:

- Starting a project run
- Selecting dataset scale
- Database preparation
- Data generation
- Validation
- SQL loading
- Reconciliation
- Analytics execution
- ML execution
- Dashboard refresh
- Failure recovery
- Final run procedure