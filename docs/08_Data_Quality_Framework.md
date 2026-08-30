# Data Quality Framework

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the data-quality controls applied to the synthetic ERG dataset.

The framework ensures that generated data is:

- Structurally valid
- Relationally consistent
- Financially reconcilable
- Temporally logical
- Suitable for analytics
- Suitable for SQL Server loading
- Reproducible

The framework also distinguishes between genuine structural errors and intentional analytical data-quality scenarios.


# 2. Data Quality Flow

The validation process follows:

Python Generation
→ Structural Validation
→ Referential Validation
→ Business Rule Validation
→ Financial Validation
→ Temporal Validation
→ Cross-Table Validation
→ SQL Server Load
→ SQL Post-Load Validation
→ Reconciliation

Critical validation failures must stop the load.


# 3. Severity Levels

Every validation rule must have a severity.

## CRITICAL

The dataset cannot be trusted or safely loaded.

Examples:

- Duplicate primary keys
- Broken required foreign keys
- Invalid transaction quantities
- Impossible transaction dates
- Financial calculation failure

Action:

STOP PIPELINE


## ERROR

Serious business inconsistency requiring investigation.

Action:

Normally stop final production/portfolio load.


## WARNING

Suspicious but potentially legitimate data.

Examples:

- Extremely large order
- Very high discount
- Long delivery delay
- Unusually high customer return rate

Action:

Allow load and report for investigation.


## INFO

Informational quality statistics.

Examples:

- Missing optional demographic fields
- Distribution summaries
- Row counts


# 4. Validation Result Structure

Each automated quality check should produce:

- CheckID
- CheckName
- TableName
- Severity
- RowsChecked
- FailedRows
- FailureRate
- Passed
- ExecutionTimestamp
- Notes

Example:

DQ-ORD-001  
Positive Order Quantity  
OrderItems  
CRITICAL  
2,500,000 rows checked  
0 failed  
PASS


# 5. Primary Key Validation

Every table must have a unique and non-null primary key.

Checks include:

- No NULL primary keys
- No duplicate primary keys


Examples:

Customers.CustomerID

Products.ProductID

Orders.OrderID

OrderItems.OrderItemID

Returns.ReturnID

Payments.PaymentID


Failure Severity:

CRITICAL


# 6. Unique Business Identifiers

Selected business identifiers must also be unique.

Examples:

Customers.CustomerNumber

Products.SKU

Orders.OrderNumber

PurchaseOrders.PurchaseOrderNumber

Emirates.EmirateCode


Failure Severity:

CRITICAL or ERROR depending on field.


# 7. Required Field Validation

Required business fields cannot be NULL.

Examples:

Orders.CustomerID

Orders.OrderDateTime

OrderItems.ProductID

OrderItems.Quantity

OrderItems.UnitListPrice

OrderItems.UnitCost

Products.ProductName


Optional fields may contain NULL values when justified.


# 8. Referential Integrity

All required foreign keys must resolve to valid parent records.

Examples:

Orders.CustomerID
→ Customers.CustomerID

OrderItems.OrderID
→ Orders.OrderID

OrderItems.ProductID
→ Products.ProductID

Products.SubcategoryID
→ Subcategories.SubcategoryID

Returns.OrderItemID
→ OrderItems.OrderItemID

Shipments.OrderID
→ Orders.OrderID

PurchaseOrders.SupplierID
→ Suppliers.SupplierID

GoodsReceipts.PurchaseOrderItemID
→ PurchaseOrderItems.PurchaseOrderItemID


Failure Severity:

CRITICAL


# 9. Product Hierarchy Validation

Every valid product must resolve through the complete hierarchy:

Product
→ Subcategory
→ Category
→ Department

Every product must also reference a valid brand.


Examples of invalid records:

Product with nonexistent SubcategoryID

Subcategory with nonexistent CategoryID

Category with nonexistent DepartmentID


Severity:

CRITICAL


# 10. Customer Validation

Rules include:

Customer JoinDate must be valid.

LoyaltyJoinDate cannot logically precede JoinDate.

If IsLoyaltyMember = 0:

LoyaltyJoinDate should normally be NULL.

DateOfBirth may be NULL.

Age derived from DateOfBirth should fall within the approved synthetic customer range.


Suspicious ages:

WARNING

Impossible dates:

ERROR / CRITICAL depending on case.


# 11. Order Validation

Rules:

Order must reference a valid customer.

Order must reference a valid channel.

OrderDateTime must fall within the generated project period.

Completed orders must contain at least one valid OrderItem.


Channel rule:

Physical Store
→ StoreID must be populated.

E-commerce
→ StoreID should normally be NULL.


Shipping rule:

E-commerce orders should normally have a valid shipping address.

Physical-store orders may have NULL ShippingAddressID.


# 12. Order Item Validation

Rules:

Quantity > 0

UnitListPrice >= 0

UnitCost >= 0

0 <= DiscountRate <= 1

DiscountAmount >= 0

NetSalesAmount >= 0 under the normal commercial model

COGSAmount >= 0


Products must exist.

Orders must exist.


Severity for structural violations:

CRITICAL


# 13. Sales Financial Validation

At order-item level:

GrossSalesAmount =
Quantity × UnitListPrice


DiscountAmount =
GrossSalesAmount × DiscountRate


NetSalesAmount =
GrossSalesAmount - DiscountAmount


COGSAmount =
Quantity × UnitCost


GrossProfitAmount =
NetSalesAmount - COGSAmount


Because DECIMAL values may involve rounding, comparisons should use an approved monetary tolerance.

Recommended tolerance:

0.01 AED


Failure above tolerance:

CRITICAL


# 14. Negative Margin

Negative gross profit is not automatically a data-quality error.

A transaction may legitimately become unprofitable due to:

- Heavy discounting
- High product cost
- Promotional strategy

Therefore:

GrossProfitAmount < 0

should normally generate:

WARNING / analytical flag

not a structural failure.


# 15. Discount Validation

Valid range:

0.0000 <= DiscountRate <= 1.0000


Operationally suspicious examples:

DiscountRate > 0.50

These may generate warnings.

A high discount is not automatically invalid.


# 16. Product Temporal Validation

Rules:

A product cannot legitimately be sold before LaunchDate.

If DiscontinuedDate exists:

DiscontinuedDate >= LaunchDate

Sales significantly after discontinuation require investigation unless explicitly allowed by the business model.


Severity:

ERROR / CRITICAL depending on rule.


# 17. Customer Purchase Date Validation

Customer purchase history must respect:

OrderDate >= Customer JoinDate

A customer cannot legitimately place an order before joining/being created in the synthetic system.


Severity:

CRITICAL


# 18. Return Validation

Rules:

Return must reference a valid OrderItem.

ReturnQuantity > 0

ReturnDate >= original OrderDate

Cumulative returned quantity must not exceed original sold quantity.

RefundAmount >= 0


Core rule:

SUM(ReturnQuantity by OrderItem)
<=
OrderItems.Quantity


Severity:

CRITICAL


# 19. Return Reason Validation

ReturnReason must come from an approved domain.

Examples:

- Defective
- Wrong Item
- Changed Mind
- Size/Fit
- Damaged
- Not as Expected

Unknown values should be detected.

Severity:

ERROR or WARNING depending on whether an intentional text-quality scenario is enabled.


# 20. Payment Validation

Rules:

Payment must reference a valid Order.

Amount >= 0

PaymentDateTime should not precede OrderDateTime under the normal model.


Payment statuses must belong to the approved domain:

- Successful
- Failed
- Refunded
- Partially Refunded


Multiple payment records per order are valid.


# 21. Payment Reconciliation

The project must distinguish:

Order commercial value

from:

Payment transaction events

because retries and refunds can create multiple payment rows.

Therefore, blindly summing all Payments.Amount must not be treated as revenue.

Payment reconciliation logic must account for payment status and transaction meaning.


# 22. Shipment Validation

Rules:

Shipment must reference an eligible order.

Shipment must reference a valid carrier.

ShippedDateTime >= OrderDateTime

DeliveredDateTime >= ShippedDateTime when delivered.

PromisedDeliveryDate must be logically consistent with shipment timing.


Physical store orders should normally have no shipments.

E-commerce orders should normally have at least one fulfillment path.


# 23. Split Shipment Validation

Multiple shipments per e-commerce order are valid.

Therefore:

Orders 1 → Many Shipments

is not a duplicate condition.

Analyses must use distinct OrderID when measuring orders.


# 24. Inventory Location Validation

InventorySnapshots supports two location types:

Store

or

Warehouse


Exactly one must normally be populated.

Valid:

StoreID populated
WarehouseID NULL

Valid:

StoreID NULL
WarehouseID populated

Invalid:

Both populated

Invalid:

Both NULL


Failure Severity:

CRITICAL


# 25. Inventory Quantity Validation

Rules:

OnHandQuantity >= 0

ReservedQuantity >= 0

AvailableQuantity >= 0 under the standard model

SafetyStock >= 0

ReorderPoint >= 0


Expected relationship where applicable:

AvailableQuantity =
OnHandQuantity - ReservedQuantity


Small documented exceptions may exist only if the generation model explicitly supports them.


# 26. Inventory Snapshot Uniqueness

The same product-location-date combination should not appear more than once.

Conceptual unique grain:

SnapshotDate
+ ProductID
+ Location


Duplicate snapshots:

CRITICAL


# 27. Procurement Validation

PurchaseOrders must reference:

- Valid supplier
- Valid warehouse

ExpectedDeliveryDate >= OrderDate


PurchaseOrderItems rules:

OrderedQuantity > 0

UnitPurchaseCost >= 0

OrderedAmount =
OrderedQuantity × UnitPurchaseCost


Financial tolerance:

0.01 AED


# 28. Goods Receipt Validation

Rules:

GoodsReceipt must reference a valid PurchaseOrderItem.

ReceiptDate >= PurchaseOrder.OrderDate

ReceivedQuantity >= 0

RejectedQuantity >= 0

RejectedQuantity <= ReceivedQuantity where ReceivedQuantity represents gross received units.


Cumulative accepted quantities should remain logically consistent with the procurement model.


# 29. Supplier Lead-Time Validation

Supplier lead time may be derived from:

Purchase Order Date
→ Receipt Date

Negative lead times are impossible.

Very long lead times should be treated as warnings/outliers rather than automatically deleted.


# 30. Campaign Validation

Rules:

StartDate <= EndDate

CampaignCost >= 0

CampaignCustomers must reference:

- Valid campaign
- Valid customer

A customer should appear at most once per campaign unless the final experiment design explicitly requires otherwise.


# 31. A/B Experiment Validation

For experiment campaigns:

ExperimentGroup must be:

- Control
- Treatment

Assignment must occur before the measured outcome.

ConversionDate cannot precede assignment/exposure according to the final experiment definition.

A customer cannot simultaneously belong to both control and treatment for the same experiment.


Severity:

CRITICAL for experiment-integrity violations.


# 32. Promotion Validation

Rules:

StartDate <= EndDate

Promotion application must respect valid promotion timing.

Discount values must follow the promotion type.

A promotion should not be applied before its start date or after its end date unless a documented exception exists.


# 33. Calendar Validation

Calendar must contain one unique row per date.

No missing dates should exist inside the configured project calendar period.

Checks:

MIN(Date)

MAX(Date)

COUNT(Date)

Expected number of calendar days

Duplicate dates


Severity:

CRITICAL


# 34. Cross-Table Date Validation

Examples:

Customer JoinDate
<= Order Date


Product LaunchDate
<= Order Date


Order Date
<= Return Date


Order Date
<= Payment Date


Order Date
<= Shipment Date


Purchase Order Date
<= Goods Receipt Date


Campaign Assignment
<= Conversion Date


These checks protect temporal consistency.


# 35. Aggregate Reconciliation

Python-generated totals must reconcile after SQL load.

At minimum:

Customer count

Product count

Order count

Order-item count

Units sold

Gross sales

Discount amount

Net sales

COGS

Gross profit

Returned units

Return value


Differences must be investigated.


# 36. Row-Count Reconciliation

For each loaded table:

Python Generated Rows
=
SQL Server Rows

Examples:

Customers

Products

Orders

OrderItems

Returns

Payments

Shipments

InventorySnapshots

PurchaseOrders


Failure:

CRITICAL


# 37. Duplicate Analysis

True duplicate primary/business identifiers are not allowed.

However, apparently similar transactions are not automatically duplicates.

Example:

Same customer

Same product

Same date

Same quantity

may represent two legitimate transactions.

Duplicate detection must respect table grain.


# 38. Missing Value Framework

NULL is not automatically an error.

Fields are classified as:

## Required

NULL prohibited.

## Optional

NULL valid.

## Intentionally Incomplete

Small controlled missingness may be generated for analytical exercises.


Examples of potentially intentional missing values:

- Gender
- DateOfBirth
- Selected non-critical customer attributes


Core keys and transactional values must not be intentionally missing.


# 39. Outlier Framework

Outliers are classified as:

## Valid Business Outlier

Example:

Very high-value customer.

Keep.


## Suspicious Record

Example:

Unusually high discount.

Flag and investigate.


## Impossible Record

Example:

Negative quantity in a completed sale.

Reject.


Outliers must not automatically be deleted.


# 40. Intentional Data-Quality Scenarios

The synthetic project may deliberately include a small number of non-critical problems.

Examples:

- Missing optional customer attributes
- Inconsistent capitalization in selected descriptive fields
- Unusual but valid order sizes
- Extreme delivery delay
- High-return customers

These scenarios must be documented and reproducible.


# 41. Forbidden Intentional Errors

The final validated relational database should not intentionally contain:

- Broken primary keys
- Broken required foreign keys
- Impossible required dates
- Impossible transaction quantities
- Returns exceeding sold units
- Unreconciled financial formulas

These prevent the database from functioning as a trusted analytical source.


# 42. Data Quality Metrics

The project should report:

Completeness Rate

Uniqueness Rate

Validity Rate

Referential Integrity Rate

Financial Reconciliation Rate

Temporal Validity Rate


For critical structural checks, expected target:

100%


# 43. Pre-Load Quality Gate

Python must produce a validation result before loading.

Pseudo logic:

IF any CRITICAL check fails:

    STOP pipeline

ELSE:

    allow SQL load


Warnings should be logged but should not automatically stop processing.


# 44. Post-Load SQL Quality Gate

After loading, SQL Server independently checks:

- Row counts
- NULLs
- Duplicate identifiers
- Foreign-key integrity
- Financial calculations
- Date rules
- Return rules
- Inventory rules
- Procurement rules


This prevents dependence on Python validation alone.


# 45. Cross-Tool Quality Gate

Before final reporting:

SQL Server
↔ Python
↔ Excel
↔ Power BI
↔ Streamlit

must reconcile for agreed control metrics.


# 46. ML Data Quality

Before modeling:

- Check missing features.
- Check duplicated observations.
- Check feature ranges.
- Check target distribution.
- Check temporal leakage.
- Check train/test contamination.
- Validate feature-generation logic.

ML data quality is separate from basic relational quality.


# 47. Data Leakage Validation

Future information must not enter historical prediction features.

Example:

If predicting customer inactivity after 2025-06-30:

Features must only use information available on or before the approved prediction cutoff.

Future orders cannot be used as features.


# 48. Quality Reporting Output

Python should eventually generate a machine-readable quality report.

Suggested path:

data/reports/data_quality_report.csv

Potential columns:

CheckID

CheckName

TableName

Severity

RowsChecked

FailedRows

FailureRate

Status

ExecutedAt

Notes


A human-readable summary may also be produced.


# 49. Logging

Pipeline validation events should be written to project logs.

Example:

logs/project.log

Log examples:

Generation started

Validation started

DQ-ORD-001 PASS

DQ-RET-003 FAIL

SQL load cancelled


# 50. Data Quality Ownership

In this portfolio project:

Python owns:

- Pre-load validation
- Generation validation


SQL Server owns:

- Relational enforcement
- Constraints
- Post-load validation


Analytics tools own:

- Reconciliation against trusted SQL outputs


# 51. Definition of Quality Success

The generated dataset is considered ready for analytical use when:

- All CRITICAL checks pass.
- Referential integrity is valid.
- Financial metrics reconcile.
- Temporal relationships are valid.
- Row counts reconcile after load.
- Intentional warnings are documented.
- SQL post-load checks pass.
- Dataset assumptions are reproducible.


# 52. Next Step

The data-quality framework is now defined.

The next document is:

09_Database_Architecture.md

It will define how the approved logical model will be physically implemented in local SQL Server, including:

- Database structure
- dbo schema
- SQL Server data types
- Keys and constraints
- Index strategy
- Python-to-SQL loading
- Transaction handling
- Load order
- Connection management
- Security
- Analytical views
- Stored procedures
- Reconciliation responsibilities