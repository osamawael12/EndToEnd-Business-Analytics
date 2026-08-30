# KPI & Metric Definitions

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the official business metrics and KPIs used throughout the ERG analytics project.

The same definitions must be used consistently across:

- SQL Server
- Excel
- Python
- Power BI
- Streamlit

The purpose is to prevent different tools or dashboards from calculating the same KPI differently.

All financial values are reported in AED unless otherwise stated.


# 2. Metric Conventions

## Quantity

Unless otherwise stated, quantity refers to successfully sold units.

## Completed Sales

Commercial sales KPIs should normally include completed transactions and exclude cancelled transactions.

## Discounts

Discounts reduce gross sales value to produce net revenue.

## Returns

Returned merchandise must be tracked separately from original sales.

Both pre-return and post-return commercial performance should be available where required.

## Dates

Sales metrics use the order/transaction date unless another date is explicitly specified.

Returns use return date for return-event analysis.

Payments use payment date for payment analysis.

Deliveries use shipment and delivery dates for fulfillment analysis.


# 3. Sales KPIs

## KPI-SAL-001 — Gross Sales

Business Definition:

Value of sold merchandise before discounts and returns.

Formula:

Gross Sales = SUM(Quantity × Unit Price)

Unit:

AED


## KPI-SAL-002 — Discount Amount

Business Definition:

Total monetary value given to customers through transaction-level discounts.

Formula:

Discount Amount = SUM(Quantity × Unit Price × Discount Rate)

Unit:

AED


## KPI-SAL-003 — Net Revenue Before Returns

Business Definition:

Sales revenue after discounts but before accounting for returns.

Formula:

Net Revenue Before Returns = Gross Sales - Discount Amount

Equivalent line formula:

Quantity × Unit Price × (1 - Discount Rate)

Unit:

AED


## KPI-SAL-004 — Returned Sales Value

Business Definition:

Original net sales value associated with returned units.

The project will use the original transaction economics when valuing returned merchandise unless a different refund policy is explicitly modeled.

Unit:

AED


## KPI-SAL-005 — Net Revenue After Returns

Business Definition:

Commercial revenue retained after discounts and returned merchandise.

Formula:

Net Revenue After Returns =
Net Revenue Before Returns - Returned Sales Value

Unit:

AED


## KPI-SAL-006 — Orders

Business Definition:

Distinct completed customer orders.

Formula:

COUNT DISTINCT OrderID

Unit:

Orders


## KPI-SAL-007 — Units Sold

Business Definition:

Total units sold before returns.

Formula:

SUM(Quantity)

Unit:

Units


## KPI-SAL-008 — Net Units

Business Definition:

Units retained after returned quantities.

Formula:

Units Sold - Returned Units

Unit:

Units


## KPI-SAL-009 — Average Order Value (AOV)

Business Definition:

Average net revenue generated per completed order.

Formula:

Net Revenue Before Returns / Completed Orders

A post-return version may also be reported when required.

Unit:

AED per Order


## KPI-SAL-010 — Average Selling Price

Formula:

Net Revenue Before Returns / Units Sold

Unit:

AED per Unit


# 4. Profitability KPIs

## KPI-FIN-001 — Cost of Goods Sold Before Returns

Business Definition:

Product acquisition cost associated with sold units.

Formula:

SUM(Quantity × Unit Cost)

Unit:

AED


## KPI-FIN-002 — Returned Product Cost

Business Definition:

Original product cost associated with returned units.

Unit:

AED


## KPI-FIN-003 — Net COGS After Returns

Formula:

COGS Before Returns - Returned Product Cost

Unit:

AED


## KPI-FIN-004 — Gross Profit Before Returns

Formula:

Net Revenue Before Returns - COGS Before Returns

Unit:

AED


## KPI-FIN-005 — Gross Profit After Returns

Formula:

Net Revenue After Returns - Net COGS After Returns

Unit:

AED


## KPI-FIN-006 — Gross Margin %

Formula:

Gross Profit / Net Revenue

Both before-return and after-return versions may be used.

Unit:

Percentage


## KPI-FIN-007 — Discount Rate

Formula:

Discount Amount / Gross Sales

Unit:

Percentage


## KPI-FIN-008 — Profit per Order

Formula:

Gross Profit / Completed Orders

Unit:

AED per Order


## KPI-FIN-009 — Profit per Customer

Formula:

Gross Profit / Purchasing Customers

Unit:

AED per Customer


# 5. Growth KPIs

## KPI-GRW-001 — Month-over-Month Growth

Formula:

(Current Month Value - Previous Month Value)
/
Previous Month Value

Unit:

Percentage


## KPI-GRW-002 — Year-over-Year Growth

Formula:

(Current Period Value - Same Period Previous Year Value)
/
Same Period Previous Year Value

Unit:

Percentage


## KPI-GRW-003 — Quarter-over-Quarter Growth

Formula:

(Current Quarter Value - Previous Quarter Value)
/
Previous Quarter Value

Unit:

Percentage


## KPI-GRW-004 — Year-to-Date Revenue

Business Definition:

Revenue accumulated from the beginning of the calendar year through the selected date.

Unit:

AED


## KPI-GRW-005 — Year-to-Date Profit

Business Definition:

Gross profit accumulated from the beginning of the calendar year through the selected date.

Unit:

AED


# 6. Customer KPIs

## KPI-CUS-001 — Purchasing Customers

Formula:

COUNT DISTINCT CustomerID with at least one completed purchase.

Unit:

Customers


## KPI-CUS-002 — New Customers

Business Definition:

Customers whose first completed purchase occurs during the selected period.

Unit:

Customers


## KPI-CUS-003 — Repeat Customers

Business Definition:

Customers with at least two completed orders within their observed customer history.

Unit:

Customers


## KPI-CUS-004 — Repeat Customer Rate

Formula:

Repeat Customers / Purchasing Customers

Unit:

Percentage


## KPI-CUS-005 — Purchase Frequency

Formula:

Completed Orders / Purchasing Customers

Unit:

Orders per Customer


## KPI-CUS-006 — Revenue per Customer

Formula:

Net Revenue / Purchasing Customers

Unit:

AED per Customer


## KPI-CUS-007 — Customer Profit

Business Definition:

Gross profit attributable to an individual customer.

Unit:

AED


## KPI-CUS-008 — Customer Revenue Contribution %

Formula:

Customer Revenue / Total Revenue

Unit:

Percentage


# 7. RFM Metrics

RFM is calculated relative to an explicit analysis/reference date.

## KPI-RFM-001 — Recency

Definition:

Number of days between the RFM analysis date and the customer's most recent completed purchase.

Lower values indicate more recent activity.

Unit:

Days


## KPI-RFM-002 — Frequency

Definition:

Number of completed orders made by the customer during the defined RFM observation period.

Unit:

Orders


## KPI-RFM-003 — Monetary

Definition:

Customer net revenue during the defined RFM observation period.

Unit:

AED


## KPI-RFM-004 — RFM Segment

Customers will be assigned scores based on Recency, Frequency, and Monetary behavior.

Potential business segments may include:

- Champions
- Loyal Customers
- Potential Loyalists
- Promising
- Need Attention
- At Risk
- Lost

Exact scoring rules will be documented during RFM implementation.


# 8. Retention KPIs

## KPI-RETEN-001 — Customer Retention Rate

Business Definition:

Percentage of eligible customers from a defined starting population who make a qualifying purchase in a later defined period.

The exact cohort and observation-window logic must always be stated with the metric.

Unit:

Percentage


## KPI-RETEN-002 — Customer Inactivity

Business Definition:

Customer with no completed purchase during a defined number of days before the analysis date.

The inactivity threshold will be finalized after customer purchase distributions are analyzed.

Possible candidate:

180 days


## KPI-RETEN-003 — Cohort Retention

Definition:

Percentage of customers from an acquisition cohort who remain active in subsequent periods.

Unit:

Percentage


# 9. Product KPIs

## KPI-PRD-001 — Product Revenue

Net revenue generated by each product.

Unit:

AED


## KPI-PRD-002 — Product Units Sold

Total quantity sold by product.

Unit:

Units


## KPI-PRD-003 — Product Profit

Gross profit generated by each product.

Unit:

AED


## KPI-PRD-004 — Product Margin %

Formula:

Product Gross Profit / Product Net Revenue

Unit:

Percentage


## KPI-PRD-005 — Product Revenue Contribution %

Formula:

Product Revenue / Total Revenue

Unit:

Percentage


## KPI-PRD-006 — Product Growth %

Measures product performance growth between comparable periods.

Unit:

Percentage


# 10. Store KPIs

## KPI-STR-001 — Store Revenue

Net revenue generated by a physical store.

Unit:

AED


## KPI-STR-002 — Store Profit

Gross profit generated by a store.

Unit:

AED


## KPI-STR-003 — Store Margin %

Formula:

Store Gross Profit / Store Net Revenue

Unit:

Percentage


## KPI-STR-004 — Store Orders

Completed orders attributed to a store.

Unit:

Orders


## KPI-STR-005 — Store AOV

Formula:

Store Net Revenue / Store Orders

Unit:

AED per Order


## KPI-STR-006 — Store Growth

Growth in store performance between comparable periods.

Unit:

Percentage


# 11. Marketing KPIs

## KPI-MKT-001 — Campaign Reach

Number of eligible customers exposed to a campaign.

Unit:

Customers


## KPI-MKT-002 — Campaign Conversions

Number of campaign participants achieving the defined conversion event.

Unit:

Conversions


## KPI-MKT-003 — Campaign Conversion Rate

Formula:

Campaign Conversions / Campaign Reach

Unit:

Percentage


## KPI-MKT-004 — Campaign Revenue

Revenue attributable to the campaign according to the project's attribution rule.

Unit:

AED


## KPI-MKT-005 — Campaign Cost

Total cost associated with running the campaign.

Unit:

AED


## KPI-MKT-006 — ROMI

Return on Marketing Investment.

Formula:

(Campaign Gross Profit - Campaign Cost)
/
Campaign Cost

Unit:

Ratio / Percentage


## KPI-MKT-007 — Customer Acquisition Cost

Formula:

Acquisition Marketing Cost / New Customers Acquired

Unit:

AED per Customer


# 12. A/B Testing Metrics

## KPI-AB-001 — Control Conversion Rate

Formula:

Control Conversions / Control Eligible Population


## KPI-AB-002 — Treatment Conversion Rate

Formula:

Treatment Conversions / Treatment Eligible Population


## KPI-AB-003 — Absolute Lift

Formula:

Treatment Conversion Rate - Control Conversion Rate

Unit:

Percentage Points


## KPI-AB-004 — Relative Lift

Formula:

(Treatment Conversion Rate - Control Conversion Rate)
/
Control Conversion Rate

Unit:

Percentage


## Statistical Outputs

The experiment report should also include where appropriate:

- P-value
- Confidence interval
- Effect size
- Sample size

Statistical significance and practical business significance must be evaluated separately.


# 13. Promotion KPIs

## KPI-PRO-001 — Promotion Revenue

Revenue generated by transactions associated with a promotion.

Unit:

AED


## KPI-PRO-002 — Promotion Profit

Gross profit generated by promotional sales.

Unit:

AED


## KPI-PRO-003 — Promotion Margin %

Formula:

Promotion Gross Profit / Promotion Revenue

Unit:

Percentage


## KPI-PRO-004 — Promotional Uplift

Business Definition:

Estimated change in the selected outcome associated with the promotion compared with an appropriate baseline or comparison group.

The exact method must be stated whenever this KPI is used.


# 14. Return KPIs

## KPI-RTN-001 — Returned Units

Formula:

SUM(Return Quantity)

Unit:

Units


## KPI-RTN-002 — Return Rate

Default quantity-based formula:

Returned Units / Eligible Sold Units

Unit:

Percentage


## KPI-RTN-003 — Returned Sales Value

Net sales value associated with returned merchandise.

Unit:

AED


## KPI-RTN-004 — Return Value Rate

Formula:

Returned Sales Value / Eligible Net Revenue Before Returns

Unit:

Percentage


## KPI-RTN-005 — Return Profit Impact

Measures the effect of returned merchandise on gross profit.

Unit:

AED


# 15. Inventory KPIs

Inventory KPIs require time-aware inventory snapshots or inventory movements.

## KPI-INV-001 — On-Hand Quantity

Quantity physically available at a location at a given point in time.

Unit:

Units


## KPI-INV-002 — Inventory Value

Formula:

On-Hand Quantity × Unit Cost

Unit:

AED


## KPI-INV-003 — Stockout Rate

Business Definition:

Percentage of eligible product-location observations where available stock is zero while the product is active.

The final denominator will be documented during inventory modeling.

Unit:

Percentage


## KPI-INV-004 — Inventory Turnover

Formula:

COGS / Average Inventory Value

Unit:

Times


## KPI-INV-005 — Days of Inventory

Conceptual formula:

Average Inventory Value / COGS × Number of Days

Unit:

Days


## KPI-INV-006 — Sell-Through Rate

Conceptual formula:

Units Sold / Units Available for Sale

Unit:

Percentage


## KPI-INV-007 — Slow-Moving Inventory

Products with inventory levels that are high relative to recent sales velocity.

The final business threshold will be defined during implementation.


# 16. Supplier KPIs

## KPI-SUP-001 — Procurement Spend

Total purchase value ordered from suppliers.

Unit:

AED


## KPI-SUP-002 — Average Supplier Lead Time

Average number of days between purchase order placement and receipt.

Unit:

Days


## KPI-SUP-003 — Supplier On-Time Delivery Rate

Formula:

On-Time Supplier Deliveries / Eligible Supplier Deliveries

Unit:

Percentage


## KPI-SUP-004 — Supplier Return / Quality Rate

Measures product quality problems associated with supplier-provided merchandise.

The final denominator will depend on traceability available in the approved data model.

Unit:

Percentage


## KPI-SUP-005 — Supplier Spend Concentration

Formula:

Supplier Procurement Spend / Total Procurement Spend

Unit:

Percentage


# 17. Fulfillment KPIs

## KPI-FUL-001 — Average Delivery Time

Formula:

Average(Delivered Date - Shipped Date)

Unit:

Days


## KPI-FUL-002 — On-Time Delivery Rate

Formula:

Orders Delivered On or Before Promised Date
/
Eligible Delivered Orders

Unit:

Percentage


## KPI-FUL-003 — Delayed Delivery Rate

Formula:

Delayed Deliveries / Eligible Delivered Orders

Unit:

Percentage


## KPI-FUL-004 — Carrier On-Time Rate

On-time delivery rate calculated separately for each carrier.

Unit:

Percentage


# 18. Payment KPIs

## KPI-PAY-001 — Payment Success Rate

Formula:

Successful Payment Attempts / Eligible Payment Attempts

Unit:

Percentage


## KPI-PAY-002 — Payment Failure Rate

Formula:

Failed Payment Attempts / Eligible Payment Attempts

Unit:

Percentage


## KPI-PAY-003 — Refund Value

Total monetary value refunded to customers.

Unit:

AED


## KPI-PAY-004 — Payment Method Share

Formula:

Orders Using Payment Method / Eligible Orders

Unit:

Percentage


# 19. E-commerce KPIs

## KPI-ECOM-001 — E-commerce Revenue Share

Formula:

E-commerce Revenue / Total Revenue

Unit:

Percentage


## KPI-ECOM-002 — E-commerce Order Share

Formula:

E-commerce Orders / Total Orders

Unit:

Percentage


## KPI-ECOM-003 — Omnichannel Customer Rate

Business Definition:

Percentage of eligible customers who have completed purchases through both physical stores and e-commerce.

Formula:

Customers Purchasing Through Both Channels
/
Eligible Purchasing Customers

Unit:

Percentage


# 20. Forecasting Metrics

Forecast models will be evaluated using metrics appropriate to the selected target.

Candidate metrics include:

## MAE

Mean Absolute Error.

Measures average absolute forecast error.


## RMSE

Root Mean Squared Error.

Places greater penalty on larger forecast errors.


## MAPE

Mean Absolute Percentage Error.

May be used when the target does not contain problematic zero or near-zero values.


# 21. Machine Learning Metrics

## Classification

Potential evaluation metrics:

- Precision
- Recall
- F1 Score
- ROC-AUC
- Confusion Matrix

The final model-selection metric will depend on the business cost of false positives and false negatives.


## Regression

Potential evaluation metrics:

- MAE
- RMSE
- R²


## Clustering

Potential evaluation methods:

- Silhouette Score
- Cluster stability
- Business interpretability


# 22. KPI Filter Dimensions

Where applicable, KPIs should support filtering by:

- Date
- Emirate
- Store
- Sales channel
- Department
- Category
- Subcategory
- Brand
- Product
- Customer
- Customer segment
- Acquisition channel
- Campaign
- Promotion
- Supplier
- Carrier
- Payment method


# 23. KPI Reconciliation

Critical KPIs must reconcile between:

SQL Server
↔ Python
↔ Excel
↔ Power BI
↔ Streamlit

Primary reconciliation metrics will include at minimum:

- Orders
- Customers
- Units
- Gross Sales
- Discount Amount
- Net Revenue
- COGS
- Gross Profit
- Returns

SQL control queries will provide the reference calculations after database validation.


# 24. Important Modeling Decisions Still Open

The following definitions should not be finalized arbitrarily before examining the designed customer and transaction behavior:

- Customer inactivity threshold
- Exact retention observation window
- Customer lifetime value definition
- Marketing attribution window
- Promotional uplift methodology
- Inventory stockout denominator
- Slow-moving inventory threshold
- Forecasting grain
- ML classification threshold

These decisions will be documented when the relevant analytical phase is reached.


# 25. KPI Governance Rule

Every KPI implemented later must have:

1. KPI ID
2. Business name
3. Business definition
4. Formula
5. Grain
6. Unit
7. Required data
8. Relevant filters
9. Inclusion/exclusion rules
10. Validation method

A KPI should not have different business definitions across different project tools.


# 26. Next Step

The business context, requirements, questions, and core KPI definitions are now established.

The next phase will identify the exact data required to calculate these metrics and answer the approved business questions.

This will drive the detailed Data Dictionary and, subsequently, the ERD and SQL Server table design.