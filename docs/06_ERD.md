# Entity Relationship Diagram (ERD)

## Emirates Retail Group (ERG)

## 1. Purpose

This document defines the logical relationships between the entities in the ERG retail analytics database.

It establishes:

- Primary Keys
- Foreign Keys
- Cardinality
- Optional relationships
- Transaction grains
- Major business rules

Database:

BusinessAnalyticsDB

Schema:

dbo


# 2. High-Level Data Model

The database is organized around several connected business areas:

Customer
→ Sales
→ Products
→ Returns

Marketing
→ Customers
→ Sales

Products
→ Inventory
→ Procurement
→ Suppliers

E-commerce
→ Shipments
→ Carriers

Sales
→ Payments

Geography
→ Stores
→ Warehouses
→ Customers

Calendar
→ Analytical dates


# 3. Product Hierarchy

Relationship:

Departments
1 → Many
Categories

Categories
1 → Many
Subcategories

Subcategories
1 → Many
Products

Brands
1 → Many
Products


Structure:

Department
    |
    +----< Category
              |
              +----< Subcategory
                         |
                         +----< Product

Brand
    |
    +----< Product


Example:

Electronics
    ↓
Mobile Phones
    ↓
Smartphones
    ↓
Product / SKU


# 4. Geography & Stores

Relationship:

Emirates
1 → Many
Stores

Emirates
1 → Many
Warehouses

Emirates
1 → Many
CustomerAddresses


Structure:

Emirate
    |
    +----< Store
    |
    +----< Warehouse
    |
    +----< CustomerAddress


Business Rule:

Every store and warehouse belongs to exactly one emirate.


# 5. Customers & Addresses

Relationship:

Customers
1 → Many
CustomerAddresses


Structure:

Customer
    |
    +----< CustomerAddress


Business Rules:

A customer may have:

- No saved address
- One address
- Multiple addresses

An address belongs to exactly one customer.

E-commerce orders may reference a customer shipping address.


# 6. Customers & Orders

Relationship:

Customers
1 → Many
Orders


Structure:

Customer
    |
    +----< Order


Business Rule:

Every customer order belongs to one customer.

A customer may create many orders over time.


# 7. Sales Channels & Orders

Relationship:

SalesChannels
1 → Many
Orders


Structure:

SalesChannel
    |
    +----< Order


Expected channels:

- Physical Store
- E-commerce


Business Rule:

Every order belongs to exactly one sales channel.


# 8. Stores & Orders

Relationship:

Stores
1 → Many
Orders

The relationship is optional from the order perspective.


Structure:

Store
    |
    +----< Order


Business Rules:

Physical-store order:

StoreID must be populated.

E-commerce order:

StoreID should normally be NULL.


# 9. Orders & Order Items

Relationship:

Orders
1 → Many
OrderItems


Structure:

Order
    |
    +----< OrderItem


Business Rules:

An order contains one or more order lines.

Each order line belongs to exactly one order.

OrderItems represents the central sales transaction fact.


# 10. Products & Order Items

Relationship:

Products
1 → Many
OrderItems


Structure:

Product
    |
    +----< OrderItem


Business Rule:

Every order item references exactly one product.

A product can appear in many order items over time.


# 11. Promotions & Sales

Relationship:

Promotions
1 → Many
OrderItems

The relationship is optional from OrderItems.


Structure:

Promotion
    |
    +----< OrderItem


Business Rule:

An order item may:

- Have no promotion
- Reference one applied promotion

A promotion may affect many order items.


# 12. Product & Supplier Relationship

A product may have multiple suppliers.

A supplier may supply multiple products.

Therefore:

Products
Many ↔ Many
Suppliers

The relationship is resolved through:

ProductSuppliers


Structure:

Product
    |
    +----< ProductSupplier >----+
                                |
                             Supplier


Cardinality:

Products
1 → Many ProductSuppliers

Suppliers
1 → Many ProductSuppliers


Business Rules:

A product may have multiple valid suppliers.

A supplier may provide many products.

One supplier may be designated as the primary supplier for a product.


# 13. Marketing Campaigns & Customers

Campaigns and customers have a many-to-many relationship.

Resolved using:

CampaignCustomers


Structure:

MarketingCampaign
       |
       +----< CampaignCustomer >---- Customer


Cardinality:

MarketingCampaigns
1 → Many CampaignCustomers

Customers
1 → Many CampaignCustomers


CampaignCustomers stores:

- Eligibility/assignment
- Experiment group
- Exposure
- Conversion
- Conversion date


# 14. Marketing Campaigns & Orders

Relationship:

MarketingCampaigns
1 → Many
Orders

Optional from Orders.


Structure:

MarketingCampaign
       |
       +----< Order


Business Rule:

An order may optionally be attributed to a campaign according to the project's documented attribution rule.

Campaign exposure alone does not automatically imply order attribution.


# 15. A/B Testing Relationship

Experimental analysis primarily uses:

MarketingCampaigns
        |
        +----< CampaignCustomers >---- Customers
                                          |
                                          +----< Orders


CampaignCustomers contains experiment assignment:

- Control
- Treatment

Business Rule:

Experiment assignment should be established before the measured outcome.

The synthetic experiment must preserve the distinction between:

- Assignment
- Exposure
- Conversion
- Purchase behavior


# 16. Orders & Payments

Relationship:

Orders
1 → Many
Payments


Structure:

Order
    |
    +----< Payment


Reason:

One order may have multiple payment events.

Examples:

- Initial failed attempt
- Successful retry
- Partial refund
- Refund transaction


Business Rule:

Payment analytics must not assume exactly one payment record per order.


# 17. Order Items & Returns

Relationship:

OrderItems
1 → Many
Returns


Structure:

OrderItem
    |
    +----< Return


Reason:

A product line can potentially experience more than one return event when quantity is greater than one.


Business Rules:

Total returned quantity for an OrderItem must not exceed eligible sold quantity.

A return cannot legitimately occur before the original sale.

A return always references the original sales line.


# 18. Orders & Shipments

Relationship:

Orders
1 → Many
Shipments


Structure:

Order
    |
    +----< Shipment


Reason:

The model supports split shipments.

An e-commerce order may be fulfilled through one or multiple shipments.

Physical store orders normally do not require shipment records.


# 19. Carriers & Shipments

Relationship:

Carriers
1 → Many
Shipments


Structure:

Carrier
    |
    +----< Shipment


Business Rule:

Every shipment must reference one carrier.


# 20. Inventory Model

InventorySnapshots records inventory by:

Date
× Product
× Location


Products
1 → Many
InventorySnapshots


Locations can be:

- Store
- Warehouse


Structure:

Product
    |
    +----< InventorySnapshot >---- Store

or

Product
    |
    +----< InventorySnapshot >---- Warehouse


Business Rule:

An inventory snapshot should reference exactly one location type.

Valid:

StoreID = 10
WarehouseID = NULL

or:

StoreID = NULL
WarehouseID = 2


Invalid:

Both populated.

Invalid:

Both NULL.


# 21. Procurement Model

Supplier
    |
    +----< PurchaseOrder
                |
                +----< PurchaseOrderItem
                             |
                             +----< GoodsReceipt


Relationships:

Suppliers
1 → Many PurchaseOrders

Warehouses
1 → Many PurchaseOrders

PurchaseOrders
1 → Many PurchaseOrderItems

Products
1 → Many PurchaseOrderItems

PurchaseOrderItems
1 → Many GoodsReceipts


Reason for Multiple Goods Receipts:

A supplier may partially fulfill a purchase-order line.

Example:

Ordered:

1,000 units

Receipt 1:

600 units

Receipt 2:

400 units


This allows accurate analysis of:

- Partial receipts
- Supplier lead time
- Late delivery
- Quantity fulfillment
- Rejected quantities


# 22. Warehouses & Purchase Orders

Relationship:

Warehouses
1 → Many
PurchaseOrders


Business Rule:

Each purchase order in the current model is delivered to one ERG warehouse.


# 23. Calendar Relationships

Calendar provides shared analytical date attributes.

Logical relationships exist between Calendar.Date and business dates such as:

- Orders.OrderDateTime
- Returns.ReturnDate
- Payments.PaymentDateTime
- Shipments.ShippedDateTime
- Shipments.PromisedDeliveryDate
- Shipments.DeliveredDateTime
- InventorySnapshots.SnapshotDate
- PurchaseOrders.OrderDate
- PurchaseOrders.ExpectedDeliveryDate
- GoodsReceipts.ReceiptDate
- MarketingCampaigns.StartDate
- MarketingCampaigns.EndDate


Important:

Not every calendar relationship needs to become a physical SQL foreign key.

Calendar is primarily an analytical date dimension.


# 24. Central Sales Path

The most important transactional path is:

Customer
   |
   +----< Order
             |
             +----< OrderItem >---- Product
                      |
                      +----< Return


Orders additionally connect to:

- Sales Channel
- Store
- Emirate
- Campaign
- Shipping Address

This path supports most commercial analytics.


# 25. Full Logical Relationship Summary

## Geography

Emirates 1 → Many Stores

Emirates 1 → Many Warehouses

Emirates 1 → Many CustomerAddresses


## Product

Departments 1 → Many Categories

Categories 1 → Many Subcategories

Subcategories 1 → Many Products

Brands 1 → Many Products


## Supplier

Products 1 → Many ProductSuppliers

Suppliers 1 → Many ProductSuppliers


## Customer

Customers 1 → Many CustomerAddresses

Customers 1 → Many Orders

Customers 1 → Many CampaignCustomers


## Sales

SalesChannels 1 → Many Orders

Stores 1 → Many Orders

Orders 1 → Many OrderItems

Products 1 → Many OrderItems

Promotions 1 → Many OrderItems


## Marketing

MarketingCampaigns 1 → Many CampaignCustomers

MarketingCampaigns 1 → Many Orders


## Payments

Orders 1 → Many Payments


## Returns

OrderItems 1 → Many Returns


## Fulfillment

Orders 1 → Many Shipments

Carriers 1 → Many Shipments


## Inventory

Products 1 → Many InventorySnapshots

Stores 1 → Many InventorySnapshots

Warehouses 1 → Many InventorySnapshots


## Procurement

Suppliers 1 → Many PurchaseOrders

Warehouses 1 → Many PurchaseOrders

PurchaseOrders 1 → Many PurchaseOrderItems

Products 1 → Many PurchaseOrderItems

PurchaseOrderItems 1 → Many GoodsReceipts


# 26. Core Analytical Grains

Understanding grain is critical.

## Customer Grain

One row = one customer

Table:

Customers


## Product Grain

One row = one SKU

Table:

Products


## Order Grain

One row = one customer order

Table:

Orders


## Sales Grain

One row = one product line within an order

Table:

OrderItems


## Return Grain

One row = one return event against an order item

Table:

Returns


## Payment Grain

One row = one payment event or attempt

Table:

Payments


## Shipment Grain

One row = one shipment

Table:

Shipments


## Inventory Grain

One row = one product × one location × one snapshot date

Table:

InventorySnapshots


## Procurement Order Grain

One row = one purchase order

Table:

PurchaseOrders


## Procurement Line Grain

One row = one product line within a purchase order

Table:

PurchaseOrderItems


## Goods Receipt Grain

One row = one receipt event against a purchase-order item

Table:

GoodsReceipts


## Campaign Assignment Grain

One row = one customer × one campaign

Table:

CampaignCustomers


# 27. Important Cardinality Decisions

## Orders → OrderItems

1:N

An order must contain one or more sales lines.


## OrderItems → Returns

1:0..N

A sales line may never be returned or may have multiple return events.


## Orders → Payments

1:N

Multiple attempts/refunds are supported.


## Orders → Shipments

1:0..N

Store order:

Usually zero shipments.

Online order:

One or more shipments.


## Product → Supplier

M:N

Resolved through ProductSuppliers.


## Customer → Campaign

M:N

Resolved through CampaignCustomers.


# 28. Referential Integrity Rules

The physical database should enforce appropriate foreign keys for core transactional relationships.

Examples:

Orders.CustomerID
must exist in Customers.

OrderItems.OrderID
must exist in Orders.

OrderItems.ProductID
must exist in Products.

Returns.OrderItemID
must exist in OrderItems.

PurchaseOrders.SupplierID
must exist in Suppliers.

GoodsReceipts.PurchaseOrderItemID
must exist in PurchaseOrderItems.


# 29. Cross-Field Business Rules

Foreign keys alone cannot protect all business logic.

Additional validation is required.

Examples:

Order quantity > 0

Unit price >= 0

Unit cost >= 0

0 <= DiscountRate <= 1

Return quantity > 0

Total return quantity <= sold quantity

DeliveredDateTime >= ShippedDateTime

ReturnDate >= OrderDate

ExpectedDeliveryDate >= PurchaseOrderDate

ReceiptDate >= PurchaseOrderDate

ReceivedQuantity >= 0

RejectedQuantity >= 0

AvailableQuantity should reconcile with inventory logic.

Product LaunchDate <= legitimate sale date.


# 30. Optional Relationships

NULL foreign keys are intentionally allowed in selected situations.

Examples:

Orders.StoreID

NULL for e-commerce orders.


Orders.ShippingAddressID

NULL for physical-store purchases.


Orders.CampaignID

NULL when no marketing campaign is attributed.


OrderItems.PromotionID

NULL when no promotion was used.


Products.DiscontinuedDate

NULL while active.


Returns

No return record exists when merchandise is not returned.


Shipments

Physical-store orders generally have no shipment.


# 31. Why OrderItems Is the Central Commercial Fact

Orders contains order-level context.

OrderItems contains the economic transaction detail.

It provides:

- Product
- Quantity
- Selling price
- Discount
- Historical cost
- Revenue
- Profit

Therefore most sales and profitability analysis begins from:

OrderItems
→ Orders
→ Customers / Store / Channel

and:

OrderItems
→ Products
→ Product hierarchy / Brand


# 32. Why Inventory Is Separate from Sales

Sales tells us:

What was purchased.

Inventory tells us:

What was available.

Keeping them separate allows analysis such as:

- High demand + low inventory
- Stockouts
- Slow-moving products
- Inventory turnover
- Lost-sales risk
- Replenishment requirements


# 33. Why Procurement Is Separate from Product Master

Products contains the product identity.

ProductSuppliers defines sourcing options.

PurchaseOrders records actual procurement decisions.

GoodsReceipts records what physically arrived.

This allows ERG to distinguish:

What we expected to receive

from:

What we actually received.


# 34. ERD Validation Checklist

Before physical SQL implementation, confirm:

- Every table has a clear grain.
- Every table has a primary key.
- Foreign keys point to valid parent entities.
- M:N relationships use bridge tables.
- Historical sales price is preserved.
- Historical transaction cost is preserved.
- Partial returns are supported.
- Multiple payment events are supported.
- Split shipments are supported.
- Multiple suppliers per product are supported.
- Partial procurement receipts are supported.
- Historical inventory is supported.
- Online and store transactions are distinguishable.
- Campaign assignment is separate from conversion.
- Product hierarchy supports drill-down.


# 35. Simplified ERD

```text
Departments
    |
    +--< Categories
            |
            +--< Subcategories
                    |
                    +--< Products >-- Brands
                            |
                            +--< ProductSuppliers >-- Suppliers
                            |
                            +--< OrderItems >-- Orders >-- Customers
                            |       |             |          |
                            |       |             |          +--< CustomerAddresses
                            |       |             |
                            |       |             +-- SalesChannels
                            |       |             +-- Stores >-- Emirates
                            |       |             +-- MarketingCampaigns
                            |       |             +--< Payments
                            |       |             +--< Shipments >-- Carriers
                            |       |
                            |       +-- Promotions
                            |       +--< Returns
                            |
                            +--< InventorySnapshots
                                      |
                                      +-- Store
                                      |
                                      +-- Warehouse

Suppliers
    |
    +--< PurchaseOrders >-- Warehouses
              |
              +--< PurchaseOrderItems >-- Products
                         |
                         +--< GoodsReceipts

MarketingCampaigns
    |
    +--< CampaignCustomers >-- Customers