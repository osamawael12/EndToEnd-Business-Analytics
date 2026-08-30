# Technical Decisions

## Emirates Retail Group (ERG)

## 1. Purpose

This document records the major technical and architectural decisions made throughout the ERG project.

Each decision documents:

- Decision
- Reason
- Consequences
- Alternatives considered

The purpose is to make the architecture understandable and reproducible.


# ADR-001 — Local SQL Server

## Decision

Use Microsoft SQL Server installed locally on the development machine.

## Reason

The project already has access to a local SQL Server environment integrated with VS Code.

## Consequences

- Simple local development.
- No container infrastructure required.
- Power BI and Excel can connect directly.
- Local environment configuration must be documented.

## Alternative Considered

Dockerized SQL Server.

## Result

Not selected.


# ADR-002 — No Docker

## Decision

Docker will not be used.

## Reason

Containerization does not provide enough value for the current local portfolio environment to justify additional infrastructure complexity.

## Consequence

Setup documentation must clearly describe local SQL Server requirements.


# ADR-003 — SQL Server Database

## Decision

Use:

```text
BusinessAnalyticsDB
```

as the primary project database.


# ADR-004 — Single dbo Schema

## Decision

All database objects will use:

```text
dbo
```

No separate schemas will be created for:

- raw
- staging
- bronze
- silver
- gold

## Reason

This is an explicit project architecture constraint.

## Consequence

Data readiness must be controlled through validation and clearly defined relational tables rather than schema-layer movement.


# ADR-005 — Python as Synthetic Data Generator

## Decision

Python is the authoritative synthetic-data generation engine.

## Reason

Python provides strong control over:

- Probability distributions
- Business relationships
- Random seeds
- Time-based behavior
- Customer behavior
- Testing

## Consequence

Generation logic must be documented and reproducible.


# ADR-006 — Direct Python-to-SQL Loading

## Decision

Generated pandas DataFrames will be loaded directly into SQL Server.

Primary flow:

```text
Python
→ Validation
→ SQL Server
```

## Reason

Using CSV as a mandatory intermediate layer adds unnecessary I/O and complexity.

## Alternative

```text
Python
→ CSV
→ SQL Server
```

## Result

Rejected as the primary ingestion design.


# ADR-007 — CSV as Optional Export

## Decision

CSV remains available as an optional output.

## Uses

- Sharing
- Inspection
- Portability
- Offline analysis
- Portfolio demonstration

## Consequence

The project does not depend on CSV files to build SQL Server.


# ADR-008 — SQL Server as Persistent Source of Truth

## Decision

After successful loading, validation, and reconciliation, SQL Server becomes the primary persistent analytical source of truth.

## Consequence

Excel, Power BI, Streamlit, and analytical Python processes should primarily consume validated SQL data.


# ADR-009 — SQL Owns Physical Schema

## Decision

SQL scripts explicitly create database tables.

Python will not infer the permanent SQL schema from pandas.

## Reason

Explicit SQL DDL gives control over:

- Data types
- Primary keys
- Foreign keys
- Constraints
- Indexes

## Consequence

Avoid:

```python
if_exists="replace"
```

for core tables.


# ADR-010 — Deterministic IDs Generated in Python

## Decision

Python will normally generate primary-key values for synthetic records.

## Reason

Related DataFrames need known identifiers before SQL loading.

## Benefits

- Reproducibility
- Easier FK generation
- Easier testing
- Stable relationships

## Consequence

SQL IDENTITY is not required for core generated tables.


# ADR-011 — Fixed Random Seed

## Decision

Use a documented random seed.

Default:

```text
42
```

## Reason

The synthetic dataset must be reproducible.

## Consequence

Final project results can be regenerated from the same configuration.


# ADR-012 — Multiple Dataset Scales

## Decision

Support:

- Development
- Standard
- Portfolio

scales.

## Reason

Generating millions of records during every development iteration would make debugging unnecessarily slow.

## Consequence

All scales use the same schema and business-generation logic.


# ADR-013 — Parent-Before-Child Loading

## Decision

SQL loading follows foreign-key dependency order.

## Reason

This preserves referential integrity during direct loading.


# ADR-014 — No Automatic Cascading Deletes for Core Transactions

## Decision

Avoid `ON DELETE CASCADE` for core historical entities.

## Reason

Deleting a customer or product should not automatically remove historical commercial records.

## Preferred Approach

Use status fields such as:

```text
IsActive
DiscontinuedDate
```


# ADR-015 — Preserve Historical Transaction Economics

## Decision

OrderItems stores transaction-time:

- Price
- Discount
- Cost

## Reason

Historical profitability must not change when the current product master changes.

## Consequence

Historical analysis uses transaction values instead of current master-data prices.


# ADR-016 — Orders and OrderItems Separated

## Decision

Use:

```text
Orders
```

for order-level context.

Use:

```text
OrderItems
```

for product-level transaction economics.

## Reason

One order may contain multiple products.

## Consequence

OrderItems becomes the central commercial fact grain.


# ADR-017 — Returns Reference OrderItems

## Decision

Returns reference the original sales line.

## Reason

Returns occur at product/quantity level rather than only at order level.

## Benefit

Supports:

- Partial returns
- Product return analysis
- Accurate return valuation


# ADR-018 — Multiple Payment Events per Order

## Decision

Model:

```text
Orders 1 → Many Payments
```

## Reason

An order may contain:

- Failed payment attempt
- Successful retry
- Refund
- Partial refund

## Consequence

Payment totals cannot be blindly treated as revenue.


# ADR-019 — Split Shipments Supported

## Decision

Model:

```text
Orders 1 → Many Shipments
```

## Reason

An online order may be fulfilled through multiple shipments.

## Consequence

Shipment joins require grain awareness to avoid duplicated sales.


# ADR-020 — Product-Supplier Many-to-Many Relationship

## Decision

Use:

```text
ProductSuppliers
```

as a bridge between Products and Suppliers.

## Reason

A product may have multiple suppliers and a supplier may provide multiple products.


# ADR-021 — Historical Inventory Snapshots

## Decision

Use:

```text
InventorySnapshots
```

to preserve historical product-location inventory.

## Reason

Current inventory alone cannot support:

- Historical stockouts
- Inventory turnover
- Demand vs availability
- Slow-moving analysis


# ADR-022 — Procurement Receipts Separate from Purchase Orders

## Decision

Use:

```text
GoodsReceipts
```

to record actual supplier receipt events.

## Reason

Ordered quantity and received quantity are not always identical.

## Benefit

Supports:

- Partial deliveries
- Lead-time analysis
- Rejected units
- Supplier reliability


# ADR-023 — SQL and Python Both Validate Data

## Decision

Validation occurs both:

Before SQL load:

Python

and:

After SQL load:

SQL Server

## Reason

No single layer should be trusted without independent controls.


# ADR-024 — Critical Errors Stop the Pipeline

## Decision

CRITICAL validation failures prevent SQL loading or final pipeline success.

## Examples

- Broken required FK
- Duplicate PK
- Financial mismatch
- Impossible return quantity

## Reason

Downstream analytics must not silently use structurally invalid data.


# ADR-025 — Outliers Are Not Automatically Removed

## Decision

Outliers are investigated before treatment.

## Reason

An unusual record may represent a valid business case.

Examples:

- High-value customer
- Large legitimate order
- Long delivery delay


# ADR-026 — SQL Views for Reusable Analytical Logic

## Decision

Reusable analytical datasets should be implemented as SQL views where appropriate.

## Reason

This reduces duplicated KPI logic across:

- Power BI
- Streamlit
- Excel
- Python


# ADR-027 — Stored Procedures Only When Useful

## Decision

Stored procedures are used for repeatable parameterized analytical operations when they offer clear value.

## Reason

The project will not create stored procedures solely to demonstrate syntax.


# ADR-028 — SQL Handles Large-Scale Aggregation

## Decision

Large joins and aggregations should generally happen in SQL Server before data is transferred to pandas or Streamlit.

## Reason

This improves:

- Performance
- Memory usage
- Consistency


# ADR-029 — Excel Connects Primarily to SQL Server

## Decision

Excel uses SQL Server / approved SQL views through Power Query.

## Reason

Excel should not maintain an independent uncontrolled copy of core business logic.


# ADR-030 — Power BI Uses a Semantic Model

## Decision

Power BI may transform the relational SQL model into an analytical star-style semantic model.

## Reason

A normalized operational model and a BI semantic model solve different problems.

## Consequence

Power BI does not need to reproduce all 27 SQL tables exactly.


# ADR-031 — Power BI Primarily Uses Import Mode

## Decision

Import mode is the initial preferred approach.

## Reason

The project is a local portfolio environment and interactive performance is important.

## Alternative

DirectQuery may be evaluated if justified by final data volume.


# ADR-032 — Power BI and Streamlit Have Different Roles

## Decision

Power BI:

Executive BI and governed reporting.

Streamlit SQL:

Application-style SQL exploration.

Streamlit ML:

Interactive prediction and scenario analysis.

## Reason

Avoid building three identical dashboards.


# ADR-033 — Python Modules Own Reusable Logic

## Decision

Reusable logic belongs primarily in `.py` modules.

Notebooks are used for:

- Exploration
- Explanation
- Visualization
- Presentation

## Reason

Notebook-only pipelines are harder to test and reproduce.


# ADR-034 — Primary Predictive Model Is Customer Inactivity Risk

## Decision

The primary supervised ML problem will predict future customer inactivity.

## Reason

It has a clear CRM business use case and supports:

- Temporal modeling
- Classification
- Risk prioritization
- Streamlit operationalization


# ADR-035 — Churn Target Is Derived from Future Behavior

## Decision

Do not generate a random ChurnFlag directly.

Instead:

```text
Historical Behavior
→ Prediction Cutoff
→ Future Purchasing
→ Derived Inactivity Target
```

## Reason

This creates a more realistic ML problem and reduces artificial target leakage.


# ADR-036 — Temporal ML Validation

## Decision

Prefer time-based train/validation/test separation.

## Reason

The model predicts future behavior from historical information.

Random splitting may create unrealistic evaluation.


# ADR-037 — Business Threshold Instead of Automatic 0.50

## Decision

The classification threshold will be selected using business trade-offs.

## Reason

A 0.50 threshold is not inherently optimal.

Consider:

- Precision
- Recall
- Customer value
- CRM capacity
- Intervention cost


# ADR-038 — Risk Is Combined with Customer Value

## Decision

Retention prioritization should consider both:

```text
Predicted Risk
+
Customer Economic Value
```

## Reason

Not all high-risk customers have equal economic importance.


# ADR-039 — RFM and ML Segmentation Both Used

## Decision

Use both:

- RFM
- Behavioral clustering

## Reason

RFM is highly interpretable, while clustering can reveal broader patterns.

They answer related but different questions.


# ADR-040 — A/B Experiment Is Explicitly Synthetic

## Decision

All experiment outputs must clearly state that the experiment is simulated.

## Reason

The project must not imply that generated experimental results came from real customers.


# ADR-041 — A/B Assignment Before Outcome Generation

## Decision

Experimental groups are randomized before conversion outcomes are generated.

## Reason

Assigning groups after outcomes would invalidate experimental logic.


# ADR-042 — Statistical and Practical Significance Separated

## Decision

A p-value alone does not determine a business recommendation.

Evaluate:

- Effect size
- Confidence interval
- Revenue
- Profit
- Cost
- Risk


# ADR-043 — No Causal Claims from Observational ML

## Decision

Predictive relationships must not automatically be described as causes.

## Example

Incorrect:

```text
Delivery delays cause churn.
```

Without causal evidence.

Preferred:

```text
Delivery delays are associated with higher predicted inactivity risk.
```


# ADR-044 — Centralized Environment Configuration

## Decision

Machine-specific settings live in:

```text
.env
```

and configurable generation assumptions live in configuration files.

## Reason

Avoid hard-coded environment details.


# ADR-045 — `.env` Never Committed

## Decision

`.env` is excluded from Git.

Repository contains only:

```text
.env.example
```


# ADR-046 — Windows Authentication Preferred Locally

## Decision

Use Windows Authentication for local SQL Server where available.

## Reason

Avoid unnecessary credential storage.


# ADR-047 — Parameterized SQL in Streamlit

## Decision

User-controlled values must not be directly concatenated into SQL.

Use parameterized queries or validated inputs.

## Reason

Security and correctness.


# ADR-048 — SQL Reconciliation Is Mandatory

## Decision

SQL Server becomes the reference for downstream KPI reconciliation after successful persistence and validation.

Required reconciliation includes:

- Python
- Excel
- Power BI
- Streamlit


# ADR-049 — Same KPI Definition Across Tools

## Decision

A KPI has one approved business definition.

## Reason

Revenue cannot mean one thing in SQL and another in Power BI.

Source definition:

```text
docs/04_KPI_Definitions.md
```


# ADR-050 — Portfolio Depth Over Tool Count

## Decision

The project prioritizes deeply implemented business problems over adding unnecessary technologies or algorithms.

## Reason

Every component should contribute to the end-to-end business story.


# 51. Decision Review

Technical decisions may be revised if implementation reveals a genuine problem.

Any significant change should document:

```text
Old Decision
Reason for Change
New Decision
Impact
Date
```

This prevents undocumented architectural drift.


# 52. Architecture Summary

The approved architecture is:

```text
Local Development Environment
          |
          v
Python Synthetic Generator
          |
          v
Python Validation
          |
          +------> Optional CSV
          |
          v
Local SQL Server
BusinessAnalyticsDB
dbo
          |
    +-----+-----+----------------+
    |           |                |
    v           v                v
  Excel       Python          Power BI
                |
                v
        Statistics / ML
                |
        +-------+-------+
        |               |
        v               v
 Streamlit SQL     Streamlit ML
```


# 53. Next Step

The final planned core documentation file is:

`25_Limitations_and_Future_Work.md`

It will document:

- Synthetic-data limitations
- Local infrastructure limitations
- Analytical limitations
- Statistical limitations
- ML limitations
- Dashboard limitations
- What would change in a real production environment
- Potential future project extensions