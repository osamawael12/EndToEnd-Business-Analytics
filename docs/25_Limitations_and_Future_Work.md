# Limitations & Future Work

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the limitations of the ERG analytics project and identifies potential future enhancements.

The purpose is to distinguish clearly between:

- What the project demonstrates
- What the project does not demonstrate
- What would be required in a real production environment


# 2. Primary Limitation — Synthetic Data

All business data in this project is synthetic.

Therefore:

- Customers are fictional.
- Orders are generated.
- Products and brands are synthetic.
- Financial results are simulated.
- Customer behavior is simulated.
- Marketing outcomes are simulated.
- A/B testing is simulated.
- ML targets are derived from generated behavior.

Project findings must not be presented as observations about a real UAE retailer.


# 3. Synthetic Relationships

The generator intentionally embeds business relationships such as:

- Customer-value differences
- Seasonality
- Discount behavior
- Return patterns
- Supplier-performance differences
- Inventory issues
- Treatment effects

Machine-learning and statistical results will partly reflect these designed relationships.

Therefore model performance on this dataset does not indicate expected performance on real retail data.


# 4. UAE Market Representation

The project is designed around a fictional UAE retailer.

Generated patterns related to:

- Emirates
- Seasons
- Channels
- Customer behavior
- Product demand

are modeling assumptions.

They are not official UAE market statistics unless an external source is explicitly introduced and cited.


# 5. Financial Scope

The project primarily focuses on gross commercial profitability.

Metrics such as:

- Revenue
- COGS
- Gross profit
- Gross margin

do not represent complete corporate profitability.

The current model does not fully include:

- Salaries
- Rent
- Utilities
- Corporate overhead
- Depreciation
- Tax accounting
- Financing costs

Therefore:

Gross Profit ≠ Net Profit.


# 6. Customer Lifetime Value

Any customer future-value or lifetime-value analysis is constrained by the generated observation period.

True customer lifetime may extend beyond the available data.

Therefore CLV estimates should be described according to their exact prediction horizon.


# 7. Customer Churn / Inactivity

Retail customers do not necessarily formally cancel a relationship.

Therefore the primary ML target uses customer inactivity rather than assuming a known true churn event.

The definition depends on:

- Historical purchase behavior
- Cutoff date
- Future observation window

Different definitions may produce different results.


# 8. A/B Testing

The project includes a synthetic randomized experiment.

Limitations:

- Participants are synthetic.
- Outcomes are generated.
- Treatment effect is intentionally embedded.
- Results cannot be generalized to real customers.

The experiment demonstrates experimental analytics methodology.


# 9. Causal Inference

Most project analyses outside the simulated randomized experiment are observational.

Therefore findings such as:

```text
Higher discounts are associated with higher demand.
```

should not automatically become:

```text
Higher discounts caused higher demand.
```

Causal conclusions require stronger identification strategies.


# 10. Statistical Significance

Large synthetic datasets may cause small differences to become statistically significant.

Therefore every important statistical result should also consider:

- Effect size
- Confidence interval
- Business value
- Practical significance


# 11. Multiple Testing

Exploring many segments and metrics increases false-positive risk.

Where large numbers of hypotheses are tested, appropriate multiple-comparison controls should be considered.


# 12. Machine Learning

The primary predictive model uses synthetic customer behavior.

Limitations include:

- Synthetic target
- Synthetic features
- Designed relationships
- Potential drift if generation assumptions change
- No evidence of real-world generalization

The model is a portfolio demonstration, not a production model for real customers.


# 13. Model Probability

A predicted inactivity probability is an estimate.

It is not a guarantee that a customer will or will not become inactive.


# 14. Feature Importance

Feature importance describes predictive relationships inside the model.

It does not prove that changing a feature will causally change the outcome.


# 15. What-If ML Analysis

Changing a feature in Streamlit and observing a different model probability demonstrates model sensitivity.

It does not necessarily estimate the causal outcome of a real management intervention.


# 16. Fairness & Sensitive Data

The project should avoid inappropriate decision-making based on sensitive personal attributes.

Synthetic demographic variables may be used for descriptive quality checks where appropriate, but customer targeting should primarily rely on relevant commercial behavior.

A real production system would require formal review of:

- Privacy
- Fairness
- Legal requirements
- Data governance


# 17. Privacy

No real customer data is used.

This significantly simplifies privacy requirements compared with a real retailer.

A production implementation would require controls for:

- Personal data
- Access permissions
- Retention policies
- Encryption
- Audit logs
- Consent
- Data minimization


# 18. Payment Data

The project does not store real card credentials or sensitive payment information.

Payment records represent analytical transaction events only.

A real payment system would require substantially stronger security and compliance controls.


# 19. Local SQL Server

SQL Server runs on the local development machine.

This is appropriate for the portfolio environment but differs from an enterprise deployment.

Limitations include:

- Single-machine dependency
- No high availability
- No production disaster recovery
- No enterprise backup architecture
- No cloud scalability


# 20. No Docker

Docker is intentionally not used.

This reduces local infrastructure complexity but means environment reproducibility depends more heavily on documented installation steps.


# 21. Single dbo Schema

All database objects use:

```text
dbo
```

This satisfies the project architecture requirement.

A large production data platform might instead separate:

- Source ingestion
- Transformation
- Analytical serving
- Security boundaries

through multiple databases, schemas, or platforms.


# 22. Full Refresh Orientation

The initial project primarily uses reproducible full synthetic-data builds.

Real production systems would typically require:

- Incremental ingestion
- CDC
- Late-arriving data handling
- Idempotent pipelines
- Scheduled processing


# 23. Pipeline Orchestration

The project uses Python execution rather than an enterprise orchestration platform.

A production system might use:

- Azure Data Factory
- Airflow
- Dagster
- Prefect
- Fabric pipelines

depending on organizational architecture.


# 24. Data Volumes

Portfolio-scale data is designed to be large enough for meaningful analytics but is still smaller and simpler than many enterprise retail systems.

Future testing could scale to:

- Millions of orders
- Tens of millions of sales lines
- Larger inventory histories


# 25. Inventory Model

Inventory is modeled at a useful analytical level but does not reproduce every warehouse-management event.

Potential missing complexity includes:

- Transfers
- Cycle counts
- Damaged inventory
- Shrinkage
- Detailed reservations
- Picking/packing
- Store replenishment orders


# 26. Procurement Model

The procurement model supports:

- Purchase orders
- Purchase-order lines
- Receipts
- Rejections
- Suppliers

Future versions could add:

- Supplier contracts
- Price negotiations
- Purchase invoices
- Currency conversion
- Supplier scorecards
- Multiple receiving locations per purchase order


# 27. Returns Model

The return model supports product-level returns.

Future extensions could include:

- Exchanges
- Store credit
- Detailed refund lifecycle
- Return shipping cost
- Restocking cost
- Refurbishment
- Write-offs


# 28. Marketing Attribution

Campaign attribution is simplified.

Real marketing attribution may involve:

- Multiple touches
- View-through attribution
- Click-through attribution
- Attribution windows
- Cross-device behavior
- Incrementality

Future versions could implement multi-touch attribution.


# 29. Product Recommendations

Basket analysis can identify product affinity.

The project does not initially implement a production recommendation engine.

Future work could include:

- Association rules
- Collaborative filtering
- Personalized ranking
- Recommendation evaluation


# 30. Forecasting

Forecast quality is limited by the synthetic process used to create historical demand.

Future work could compare:

- Statistical forecasting
- Machine-learning forecasting
- Hierarchical forecasting
- Department-level forecasts
- SKU-level forecasts


# 31. Power BI

Power BI runs as a local portfolio report.

The project does not initially include:

- Power BI Service deployment
- Scheduled cloud refresh
- Row-level security
- Deployment pipelines
- Enterprise workspaces

These could be future extensions.


# 32. Excel

Excel is intentionally included to demonstrate business analysis and scenario modeling.

It is not intended to process every detailed row from the largest tables directly in worksheets.

SQL and Power Query should perform appropriate data reduction first.


# 33. Streamlit

Streamlit applications run locally.

The project does not initially include:

- Public hosting
- User authentication
- Role-based permissions
- Enterprise secrets management
- Load balancing
- Production monitoring


# 34. Model Serving

The ML model is loaded directly from a local artifact.

A production implementation might use:

- REST API
- Model registry
- Managed endpoint
- Containerized serving
- Versioned deployment


# 35. Monitoring

The current project documents monitoring concepts but does not operate continuously.

A real ML system should monitor:

- Feature drift
- Prediction drift
- Model performance
- Calibration
- Data quality
- Service health


# 36. Automated Retraining

Automated retraining is outside the initial scope.

A production system would define:

- Retraining frequency
- Validation gates
- Model approval
- Rollback strategy
- Champion/challenger testing


# 37. CI/CD

The first version focuses on analytical implementation.

Future work could add CI/CD for:

- Python tests
- SQL checks
- Streamlit tests
- Packaging
- Deployment


# 38. Automated Documentation

Future work could automatically generate:

- Data dictionary extracts
- Data-quality reports
- Model reports
- Pipeline run summaries
- KPI reconciliation reports


# 39. Cloud Extension

A future architecture could migrate components to cloud services.

Example possibilities:

```text
Azure SQL
Azure Storage
Azure Data Factory
Microsoft Fabric
Power BI Service
Azure Machine Learning
```

Cloud migration is not required for the current portfolio objective.


# 40. External Data

The initial project primarily relies on internally generated synthetic data.

Future work could add public external datasets such as:

- Weather
- Economic indicators
- Calendar events
- Public population statistics

Any external data must have documented sources and licensing.


# 41. Real-Time Analytics

The current project is batch-oriented.

Future work could explore:

- Near-real-time orders
- Live inventory
- Operational alerts
- Streaming dashboards

Real-time architecture is outside the initial scope.


# 42. Advanced Anomaly Detection

Future versions could build a dedicated anomaly-detection pipeline for:

- Suspicious orders
- Abnormal discounts
- Inventory anomalies
- Supplier anomalies

The current project may perform exploratory anomaly analysis only.


# 43. Advanced Customer Analytics

Potential future extensions:

- Next purchase prediction
- Next-best offer
- Customer lifetime value
- Propensity modeling
- Promotion response prediction
- Customer journey analysis


# 44. Advanced Supply Chain Analytics

Potential future work:

- Safety stock optimization
- Reorder optimization
- Supplier allocation
- Demand uncertainty modeling
- Inventory simulation


# 45. Optimization

The current project emphasizes descriptive, diagnostic, statistical, and predictive analytics.

Future work could add prescriptive optimization such as:

- Inventory optimization
- Marketing-budget allocation
- Product assortment optimization
- Pricing optimization


# 46. Testing Extensions

Future testing improvements may include:

- Broader unit-test coverage
- Integration-test automation
- Database regression tests
- Dashboard test automation
- Performance benchmarks
- Data-contract testing


# 47. Performance Benchmarking

Future versions could formally benchmark:

- Python generation speed
- SQL loading throughput
- SQL query performance
- Power BI refresh time
- Streamlit query latency

This would strengthen the engineering dimension of the project.


# 48. Production Architecture Differences

A real production implementation would likely require stronger:

- Security
- Governance
- Orchestration
- Monitoring
- Backup
- Access control
- Deployment
- Data lineage
- Data contracts
- Privacy controls

The current project intentionally focuses on a portfolio-level local analytics architecture.


# 49. Future Work Priorities

Potential extension priorities:

## High Value

- Incremental loading
- Better forecasting
- Model monitoring
- Recommendation system
- Inventory optimization

## Engineering Extensions

- CI/CD
- Cloud deployment
- Automated orchestration
- API-based model serving

## Analytical Extensions

- CLV
- Propensity modeling
- Advanced attribution
- Hierarchical forecasting
- Causal analysis


# 50. Project Boundary

The project should not expand indefinitely.

A feature should be added only when it materially improves one of:

- Business value
- Analytical depth
- Engineering quality
- Portfolio storytelling

Completing and validating the approved end-to-end workflow takes priority over adding unnecessary tools.


# 51. Final Limitation Statement

ERG is a synthetic portfolio case study.

Its purpose is to demonstrate the ability to:

```text
Understand a business problem
        ↓
Design data
        ↓
Build a relational database
        ↓
Generate and validate data
        ↓
Analyze business performance
        ↓
Apply statistics
        ↓
Build predictive models
        ↓
Communicate through dashboards
        ↓
Operationalize analytics
        ↓
Recommend management actions
```

The project demonstrates methodology and technical integration rather than claims about a real organization.


# 52. Documentation Status

With this document, the initial project documentation framework is complete.

Completed planning documents:

```text
01 Project Brief
02 Business Requirements
03 Stakeholders & Business Questions
04 KPI Definitions
05 Data Dictionary
06 ERD
07 Data Generation Specification
08 Data Quality Framework
09 Database Architecture
10 SQL Analysis Documentation
11 Excel Analysis Guide
12 Python EDA & Statistics
13 A/B Testing Report
14 Customer Segmentation Report
15 ML Model Card
16 Power BI Documentation
17 Streamlit SQL App Documentation
18 Streamlit ML App Documentation
19 Reconciliation & Testing
20 Insights & Recommendations
21 Executive Summary
22 Project Setup Guide
23 Project Runbook
24 Technical Decisions
25 Limitations & Future Work
```


# 53. Next Project Phase

The planning/documentation foundation is now established.

The next phase is implementation.

Implementation should begin with:

```text
SQL Physical Database Design
```

Specifically:

```text
sql/01_create_database.sql
sql/02_create_tables.sql
sql/03_constraints.sql
sql/04_indexes.sql
```

After the physical SQL schema is validated, development proceeds to the Python synthetic-data generator and direct SQL Server loading pipeline.