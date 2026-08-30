# Data Dictionary

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the planned data entities and fields required to support the approved ERG business requirements, business questions, and KPIs.

The model supports:

- Sales
- Customers
- Products
- Stores
- E-commerce
- Marketing
- Promotions
- Inventory
- Procurement
- Suppliers
- Returns
- Payments
- Fulfillment
- Customer service
- A/B testing
- Forecasting
- Machine learning

Database: BusinessAnalyticsDB

Schema: dbo

Currency: AED


# 2. General Conventions

## Keys

Primary keys use explicit business entity identifiers such as:

- CustomerID
- ProductID
- OrderID

Foreign keys use the same name as the referenced primary key where practical.

## Monetary Data

Monetary fields should use fixed precision SQL numeric types rather than floating-point types.

Recommended:

DECIMAL(18,2)

## Percentage / Rate Data

Recommended:

DECIMAL(9,4)

Example:

0.1500 = 15%

## Dates

Use DATE where time is unnecessary.

Use DATETIME2 where time is analytically relevant.

## Boolean Fields

Use BIT.

## Generated Data

All records are synthetic.


# 3. Planned Tables

The planned model contains the following core entities:

1. Emirates
2. Stores
3. SalesChannels
4. Customers
5. CustomerAddresses
6. Departments
7. Categories
8. Subcategories
9. Brands
10. Products
11. Suppliers
12. ProductSuppliers
13. MarketingCampaigns
14. CampaignCustomers
15. Promotions
16. Orders
17. OrderItems
18. Payments
19. Returns
20. Carriers
21. Shipments
22. Warehouses
23. InventorySnapshots
24. PurchaseOrders
25. PurchaseOrderItems
26. GoodsReceipts
27. Calendar

This list may be refined during ERD validation.


# 4. dbo.Emirates

## Purpose

Stores the seven UAE emirates.

## Grain

One row per emirate.

### EmirateID

Type: TINYINT

Key: PK

Required: Yes

Definition:

Unique emirate identifier.


### EmirateName

Type: VARCHAR(50)

Required: Yes

Examples:

- Abu Dhabi
- Dubai
- Sharjah
- Ajman
- Ras Al Khaimah
- Fujairah
- Umm Al Quwain


### EmirateCode

Type: VARCHAR(10)

Required: Yes

Unique: Yes


# 5. dbo.Stores

## Purpose

Physical ERG retail locations.

## Grain

One row per physical store.

### StoreID

Type: INT

Key: PK


### StoreName

Type: VARCHAR(100)

Required: Yes


### EmirateID

Type: TINYINT

Key: FK → Emirates.EmirateID


### StoreType

Type: VARCHAR(30)

Examples:

- Mall
- High Street
- Community


### OpeningDate

Type: DATE


### StoreSizeSqM

Type: DECIMAL(10,2)


### IsActive

Type: BIT


# 6. dbo.SalesChannels

## Purpose

Defines ERG sales channels.

## Grain

One row per channel.

### ChannelID

Type: TINYINT

Key: PK


### ChannelName

Type: VARCHAR(30)

Expected values:

- Physical Store
- E-commerce


# 7. dbo.Customers

## Purpose

Customer master data.

## Grain

One row per customer.

### CustomerID

Type: INT

Key: PK


### CustomerNumber

Type: VARCHAR(30)

Unique: Yes


### FirstName

Type: VARCHAR(80)


### LastName

Type: VARCHAR(80)


### Gender

Type: VARCHAR(20)

Nullable: Yes


### DateOfBirth

Type: DATE

Nullable: Yes


### NationalityGroup

Type: VARCHAR(50)

Nullable: Yes

Purpose:

Broad synthetic grouping only; avoid unnecessary sensitive profiling.


### JoinDate

Type: DATE

Required: Yes


### AcquisitionChannel

Type: VARCHAR(50)

Examples:

- Organic Search
- Paid Search
- Social Media
- Referral
- In-Store
- Email
- Affiliate


### PreferredLanguage

Type: VARCHAR(20)

Examples:

- Arabic
- English


### IsLoyaltyMember

Type: BIT


### LoyaltyJoinDate

Type: DATE

Nullable: Yes


### IsActive

Type: BIT


# 8. dbo.CustomerAddresses

## Purpose

Stores synthetic customer delivery addresses.

## Grain

One row per customer address.

### AddressID

Type: BIGINT

Key: PK


### CustomerID

Type: INT

FK → Customers.CustomerID


### EmirateID

Type: TINYINT

FK → Emirates.EmirateID


### CityArea

Type: VARCHAR(100)


### AddressType

Type: VARCHAR(20)

Examples:

- Home
- Work


### IsDefault

Type: BIT


# 9. dbo.Departments

## Purpose

Highest merchandise hierarchy level.

## Grain

One row per department.

### DepartmentID

Type: SMALLINT

Key: PK


### DepartmentName

Type: VARCHAR(100)

Examples:

- Electronics
- Fashion
- Beauty & Personal Care
- Home & Kitchen
- Sports & Fitness
- Toys & Kids
- Grocery & Essentials


### IsActive

Type: BIT


# 10. dbo.Categories

## Purpose

Product categories within departments.

## Grain

One row per category.

### CategoryID

Type: INT

Key: PK


### DepartmentID

Type: SMALLINT

FK → Departments.DepartmentID


### CategoryName

Type: VARCHAR(100)


### IsActive

Type: BIT


# 11. dbo.Subcategories

## Purpose

Lowest merchandise grouping above individual products.

## Grain

One row per subcategory.

### SubcategoryID

Type: INT

Key: PK


### CategoryID

Type: INT

FK → Categories.CategoryID


### SubcategoryName

Type: VARCHAR(100)


### IsActive

Type: BIT


# 12. dbo.Brands

## Purpose

Product brand master.

## Grain

One row per brand.

### BrandID

Type: INT

Key: PK


### BrandName

Type: VARCHAR(100)


### BrandTier

Type: VARCHAR(30)

Examples:

- Value
- Mid-Market
- Premium


### IsActive

Type: BIT


# 13. dbo.Products

## Purpose

SKU/product master.

## Grain

One row per SKU.

### ProductID

Type: INT

Key: PK


### SKU

Type: VARCHAR(40)

Unique: Yes


### ProductName

Type: VARCHAR(200)


### SubcategoryID

Type: INT

FK → Subcategories.SubcategoryID


### BrandID

Type: INT

FK → Brands.BrandID


### StandardUnitCost

Type: DECIMAL(18,2)

Purpose:

Current/reference product cost.

Historical transaction cost will be preserved separately.


### ListPrice

Type: DECIMAL(18,2)


### LaunchDate

Type: DATE


### DiscontinuedDate

Type: DATE

Nullable: Yes


### WeightKg

Type: DECIMAL(10,3)

Nullable: Yes


### IsActive

Type: BIT


# 14. dbo.Suppliers

## Purpose

Supplier master data.

## Grain

One row per supplier.

### SupplierID

Type: INT

Key: PK


### SupplierName

Type: VARCHAR(150)


### SupplierCountry

Type: VARCHAR(80)


### SupplierTier

Type: VARCHAR(20)

Examples:

- Strategic
- Preferred
- Standard


### StandardLeadTimeDays

Type: SMALLINT


### IsActive

Type: BIT


# 15. dbo.ProductSuppliers

## Purpose

Many-to-many relationship between products and suppliers.

## Grain

One row per product-supplier relationship.

### ProductSupplierID

Type: BIGINT

Key: PK


### ProductID

Type: INT

FK → Products.ProductID


### SupplierID

Type: INT

FK → Suppliers.SupplierID


### SupplierProductCode

Type: VARCHAR(50)


### CurrentUnitCost

Type: DECIMAL(18,2)


### IsPrimarySupplier

Type: BIT


### MinimumOrderQuantity

Type: INT


# 16. dbo.MarketingCampaigns

## Purpose

Marketing campaign definitions.

## Grain

One row per campaign.

### CampaignID

Type: INT

Key: PK


### CampaignName

Type: VARCHAR(150)


### CampaignType

Type: VARCHAR(50)

Examples:

- Acquisition
- Retention
- Reactivation
- Brand
- A/B Test


### MarketingChannel

Type: VARCHAR(50)

Examples:

- Email
- SMS
- Social
- Paid Search
- Display
- App


### StartDate

Type: DATE


### EndDate

Type: DATE


### CampaignCost

Type: DECIMAL(18,2)


### IsExperiment

Type: BIT


### IsActive

Type: BIT


# 17. dbo.CampaignCustomers

## Purpose

Records customer eligibility/exposure and experiment assignment.

## Grain

One row per customer per campaign.

### CampaignCustomerID

Type: BIGINT

Key: PK


### CampaignID

Type: INT

FK → MarketingCampaigns.CampaignID


### CustomerID

Type: INT

FK → Customers.CustomerID


### ExperimentGroup

Type: VARCHAR(20)

Possible values:

- Control
- Treatment
- Not Applicable


### AssignedDate

Type: DATE


### WasExposed

Type: BIT


### Converted

Type: BIT


### ConversionDate

Type: DATE

Nullable: Yes


# 18. dbo.Promotions

## Purpose

Commercial discounts and promotional offers.

## Grain

One row per promotion.

### PromotionID

Type: INT

Key: PK


### PromotionName

Type: VARCHAR(150)


### PromotionType

Type: VARCHAR(50)

Examples:

- Percentage Discount
- Fixed Discount
- Bundle
- Seasonal
- Loyalty


### StartDate

Type: DATE


### EndDate

Type: DATE


### DiscountValue

Type: DECIMAL(18,4)


### MinimumSpend

Type: DECIMAL(18,2)

Nullable: Yes


### IsActive

Type: BIT


# 19. dbo.Orders

## Purpose

Order header.

## Grain

One row per customer order.

### OrderID

Type: BIGINT

Key: PK


### OrderNumber

Type: VARCHAR(40)

Unique: Yes


### CustomerID

Type: INT

FK → Customers.CustomerID


### OrderDateTime

Type: DATETIME2


### ChannelID

Type: TINYINT

FK → SalesChannels.ChannelID


### StoreID

Type: INT

FK → Stores.StoreID

Nullable:

Yes for e-commerce.


### BillingEmirateID

Type: TINYINT

FK → Emirates.EmirateID


### ShippingAddressID

Type: BIGINT

FK → CustomerAddresses.AddressID

Nullable:

Yes for physical-store transactions.


### CampaignID

Type: INT

FK → MarketingCampaigns.CampaignID

Nullable: Yes


### OrderStatus

Type: VARCHAR(30)

Examples:

- Completed
- Cancelled


# 20. dbo.OrderItems

## Purpose

Central sales transaction fact.

## Grain

One row per product line in an order.

### OrderItemID

Type: BIGINT

Key: PK


### OrderID

Type: BIGINT

FK → Orders.OrderID


### ProductID

Type: INT

FK → Products.ProductID


### PromotionID

Type: INT

FK → Promotions.PromotionID

Nullable: Yes


### Quantity

Type: INT


### UnitListPrice

Type: DECIMAL(18,2)

Purpose:

Price before transaction discount.


### DiscountRate

Type: DECIMAL(9,4)


### DiscountAmount

Type: DECIMAL(18,2)


### UnitSellingPrice

Type: DECIMAL(18,2)

Purpose:

Net selling price per unit after discount.


### UnitCost

Type: DECIMAL(18,2)

Purpose:

Historical unit cost at transaction time.


### GrossSalesAmount

Type: DECIMAL(18,2)


### NetSalesAmount

Type: DECIMAL(18,2)


### COGSAmount

Type: DECIMAL(18,2)


### GrossProfitAmount

Type: DECIMAL(18,2)

Note:

Stored transaction amounts may be used for audit/reconciliation, while formulas remain documented and independently validated.


# 21. dbo.Payments

## Purpose

Payment attempts and outcomes.

## Grain

One row per payment attempt/transaction.

### PaymentID

Type: BIGINT

Key: PK


### OrderID

Type: BIGINT

FK → Orders.OrderID


### PaymentDateTime

Type: DATETIME2


### PaymentMethod

Type: VARCHAR(40)

Examples:

- Credit Card
- Debit Card
- Digital Wallet
- Cash
- Buy Now Pay Later


### PaymentStatus

Type: VARCHAR(30)

Examples:

- Successful
- Failed
- Refunded
- Partially Refunded


### Amount

Type: DECIMAL(18,2)


### TransactionReference

Type: VARCHAR(80)


# 22. dbo.Returns

## Purpose

Product-level customer returns.

## Grain

One row per return event per order item.

### ReturnID

Type: BIGINT

Key: PK


### OrderItemID

Type: BIGINT

FK → OrderItems.OrderItemID


### ReturnDate

Type: DATE


### ReturnQuantity

Type: INT


### ReturnReason

Type: VARCHAR(80)

Examples:

- Defective
- Wrong Item
- Changed Mind
- Size/Fit
- Damaged
- Not as Expected


### ReturnChannel

Type: VARCHAR(30)

Examples:

- Store
- Courier


### RefundAmount

Type: DECIMAL(18,2)


### ReturnCondition

Type: VARCHAR(30)

Examples:

- Resellable
- Damaged
- Defective


# 23. dbo.Carriers

## Purpose

E-commerce shipping carriers.

## Grain

One row per carrier.

### CarrierID

Type: SMALLINT

Key: PK


### CarrierName

Type: VARCHAR(100)


### IsActive

Type: BIT


# 24. dbo.Shipments

## Purpose

E-commerce fulfillment and delivery tracking.

## Grain

One row per shipment.

### ShipmentID

Type: BIGINT

Key: PK


### OrderID

Type: BIGINT

FK → Orders.OrderID


### CarrierID

Type: SMALLINT

FK → Carriers.CarrierID


### ShippedDateTime

Type: DATETIME2


### PromisedDeliveryDate

Type: DATE


### DeliveredDateTime

Type: DATETIME2

Nullable: Yes


### ShippingFee

Type: DECIMAL(18,2)


### ShipmentStatus

Type: VARCHAR(30)

Examples:

- Shipped
- Delivered
- Delayed
- Failed Delivery


### DeliveryAttemptCount

Type: SMALLINT


# 25. dbo.Warehouses

## Purpose

Inventory and e-commerce fulfillment locations.

## Grain

One row per warehouse.

### WarehouseID

Type: SMALLINT

Key: PK


### WarehouseName

Type: VARCHAR(100)


### EmirateID

Type: TINYINT

FK → Emirates.EmirateID


### OpeningDate

Type: DATE


### IsActive

Type: BIT


# 26. dbo.InventorySnapshots

## Purpose

Historical inventory availability by product and location.

## Grain

One row per product, location, and snapshot date.

### InventorySnapshotID

Type: BIGINT

Key: PK


### SnapshotDate

Type: DATE


### ProductID

Type: INT

FK → Products.ProductID


### StoreID

Type: INT

FK → Stores.StoreID

Nullable: Yes


### WarehouseID

Type: SMALLINT

FK → Warehouses.WarehouseID

Nullable: Yes


### OnHandQuantity

Type: INT


### ReservedQuantity

Type: INT


### AvailableQuantity

Type: INT


### UnitCost

Type: DECIMAL(18,2)


### ReorderPoint

Type: INT


### SafetyStock

Type: INT

Business Rule:

Exactly one inventory location must normally be populated:

StoreID OR WarehouseID.


# 27. dbo.PurchaseOrders

## Purpose

Supplier procurement-order headers.

## Grain

One row per purchase order.

### PurchaseOrderID

Type: BIGINT

Key: PK


### PurchaseOrderNumber

Type: VARCHAR(40)

Unique: Yes


### SupplierID

Type: INT

FK → Suppliers.SupplierID


### WarehouseID

Type: SMALLINT

FK → Warehouses.WarehouseID


### OrderDate

Type: DATE


### ExpectedDeliveryDate

Type: DATE


### PurchaseOrderStatus

Type: VARCHAR(30)

Examples:

- Open
- Partially Received
- Received
- Cancelled


# 28. dbo.PurchaseOrderItems

## Purpose

Products and quantities ordered from suppliers.

## Grain

One row per product per purchase order line.

### PurchaseOrderItemID

Type: BIGINT

Key: PK


### PurchaseOrderID

Type: BIGINT

FK → PurchaseOrders.PurchaseOrderID


### ProductID

Type: INT

FK → Products.ProductID


### OrderedQuantity

Type: INT


### UnitPurchaseCost

Type: DECIMAL(18,2)


### OrderedAmount

Type: DECIMAL(18,2)


# 29. dbo.GoodsReceipts

## Purpose

Actual supplier receipts used to evaluate procurement fulfillment and supplier lead-time performance.

## Grain

One row per receipt event against a purchase-order item.

### GoodsReceiptID

Type: BIGINT

Key: PK


### PurchaseOrderItemID

Type: BIGINT

FK → PurchaseOrderItems.PurchaseOrderItemID


### ReceiptDate

Type: DATE


### ReceivedQuantity

Type: INT


### RejectedQuantity

Type: INT


### RejectionReason

Type: VARCHAR(100)

Nullable: Yes


# 30. dbo.Calendar

## Purpose

Shared date dimension for SQL, Excel, and Power BI time intelligence.

## Grain

One row per calendar date.

### Date

Type: DATE

Key: PK


### Year

Type: SMALLINT


### Quarter

Type: TINYINT


### MonthNumber

Type: TINYINT


### MonthName

Type: VARCHAR(20)


### YearMonth

Type: CHAR(7)

Example:

2025-08


### WeekOfYear

Type: TINYINT


### DayOfMonth

Type: TINYINT


### DayOfWeekNumber

Type: TINYINT


### DayOfWeekName

Type: VARCHAR(20)


### IsWeekend

Type: BIT


### IsUAEPublicHoliday

Type: BIT


### HolidayName

Type: VARCHAR(100)

Nullable: Yes


### RetailSeason

Type: VARCHAR(50)

Nullable: Yes

Purpose:

Supports explicitly documented synthetic seasonal patterns.


# 31. Key Relationships

Major relationships include:

Emirates
→ Stores
→ Warehouses
→ CustomerAddresses

Departments
→ Categories
→ Subcategories
→ Products

Brands
→ Products

Products
↔ Suppliers through ProductSuppliers

Customers
→ Orders
→ OrderItems

Products
→ OrderItems

Promotions
→ OrderItems

MarketingCampaigns
→ CampaignCustomers

Customers
→ CampaignCustomers

Orders
→ Payments

OrderItems
→ Returns

Orders
→ Shipments
→ Carriers

Suppliers
→ PurchaseOrders
→ PurchaseOrderItems
→ GoodsReceipts

Products
→ InventorySnapshots

Stores / Warehouses
→ InventorySnapshots


# 32. Important Historical Design Rules

## Transaction Price

OrderItems must preserve the actual transaction price.

Historical sales must not change when Products.ListPrice changes.


## Transaction Cost

OrderItems must preserve UnitCost at the time of sale.

Historical profitability must not change when supplier/product costs change later.


## Returns

Returns reference the original OrderItem.

Return quantity cannot legitimately exceed eligible sold quantity.


## Customer History

Customer acquisition and join dates must not occur after their first valid purchase.


## Products

Products cannot legitimately be sold before their launch date.


## Campaigns

Campaign exposure and conversion dates must respect campaign timing rules.


## Inventory

Inventory snapshots must be time-aware to support historical inventory analysis.


## Procurement

Goods receipts must connect to specific purchase-order items to support reliable supplier lead-time and quantity analysis.


# 33. Data Volume Targets

Exact volumes will be finalized in the Data Generation Specification.

Initial portfolio-scale targets may include approximately:

- 50–100 physical stores
- 7 emirates
- 2 sales channels
- 100,000+ customers
- 2,000–5,000 products
- 100+ suppliers
- Hundreds of thousands of orders
- 1,000,000+ order items
- Multiple years of sales history
- Millions of inventory snapshot rows

Development mode will use smaller datasets for faster iteration.

Final portfolio mode will use larger volumes.


# 34. Data Privacy

All customer identities and attributes are synthetic.

No real customer names, addresses, payment credentials, or personally identifiable customer records are used.

Payment data will not contain real card details.


# 35. Next Step

The required business entities and fields are now defined at the logical level.

The next step is to translate this Data Dictionary into an Entity Relationship Diagram (ERD) and validate:

- Relationships
- Cardinality
- Primary keys
- Foreign keys
- Optional relationships
- Transaction grains
- Referential integrity

After ERD approval, the physical SQL Server table definitions can be finalized.