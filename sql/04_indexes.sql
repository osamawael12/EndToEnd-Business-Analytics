/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 04_indexes.sql
Purpose      : Create analytical and relationship-supporting indexes
Schema       : dbo

Notes:
- PK and UNIQUE constraint indexes already exist.
- This script focuses on FK joins, dates and major analytical access patterns.
- Avoid unnecessary over-indexing.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. PRODUCT HIERARCHY
=============================================================================*/

CREATE INDEX IX_Categories_DepartmentID
ON dbo.Categories (DepartmentID);
GO

CREATE INDEX IX_Subcategories_CategoryID
ON dbo.Subcategories (CategoryID);
GO

CREATE INDEX IX_Products_SubcategoryID
ON dbo.Products (SubcategoryID);
GO

CREATE INDEX IX_Products_BrandID
ON dbo.Products (BrandID);
GO


/*=============================================================================
2. PRODUCT / SUPPLIER
=============================================================================*/

CREATE INDEX IX_ProductSuppliers_SupplierID
ON dbo.ProductSuppliers (SupplierID)
INCLUDE
(
    ProductID,
    CurrentUnitCost,
    IsPrimarySupplier
);
GO


/*=============================================================================
3. STORES & WAREHOUSES
=============================================================================*/

CREATE INDEX IX_Stores_EmirateID
ON dbo.Stores (EmirateID);
GO

CREATE INDEX IX_Warehouses_EmirateID
ON dbo.Warehouses (EmirateID);
GO


/*=============================================================================
4. CUSTOMERS & ADDRESSES
=============================================================================*/

CREATE INDEX IX_Customers_JoinDate
ON dbo.Customers (JoinDate);
GO

CREATE INDEX IX_Customers_AcquisitionChannel
ON dbo.Customers (AcquisitionChannel);
GO

CREATE INDEX IX_Customers_Loyalty
ON dbo.Customers (IsLoyaltyMember);
GO


CREATE INDEX IX_CustomerAddresses_CustomerID
ON dbo.CustomerAddresses (CustomerID)
INCLUDE
(
    EmirateID,
    IsDefault
);
GO

CREATE INDEX IX_CustomerAddresses_EmirateID
ON dbo.CustomerAddresses (EmirateID);
GO


/*=============================================================================
5. MARKETING
=============================================================================*/

CREATE INDEX IX_MarketingCampaigns_Dates
ON dbo.MarketingCampaigns
(
    StartDate,
    EndDate
);
GO


CREATE INDEX IX_CampaignCustomers_CustomerID
ON dbo.CampaignCustomers (CustomerID)
INCLUDE
(
    CampaignID,
    ExperimentGroup,
    Converted
);
GO


CREATE INDEX IX_CampaignCustomers_Campaign_ExperimentGroup
ON dbo.CampaignCustomers
(
    CampaignID,
    ExperimentGroup
)
INCLUDE
(
    CustomerID,
    WasExposed,
    Converted,
    ConversionDate
);
GO


/*=============================================================================
6. PROMOTIONS
=============================================================================*/

CREATE INDEX IX_Promotions_Dates
ON dbo.Promotions
(
    StartDate,
    EndDate
);
GO


/*=============================================================================
7. PURCHASE ORDERS
=============================================================================*/

CREATE INDEX IX_PurchaseOrders_SupplierID_OrderDate
ON dbo.PurchaseOrders
(
    SupplierID,
    OrderDate
)
INCLUDE
(
    WarehouseID,
    ExpectedDeliveryDate,
    PurchaseOrderStatus
);
GO


CREATE INDEX IX_PurchaseOrders_WarehouseID
ON dbo.PurchaseOrders (WarehouseID);
GO


CREATE INDEX IX_PurchaseOrders_OrderDate
ON dbo.PurchaseOrders (OrderDate);
GO


/*=============================================================================
8. PURCHASE ORDER ITEMS
=============================================================================*/

CREATE INDEX IX_PurchaseOrderItems_PurchaseOrderID
ON dbo.PurchaseOrderItems (PurchaseOrderID)
INCLUDE
(
    ProductID,
    OrderedQuantity,
    UnitPurchaseCost,
    OrderedAmount
);
GO


CREATE INDEX IX_PurchaseOrderItems_ProductID
ON dbo.PurchaseOrderItems (ProductID);
GO


/*=============================================================================
9. GOODS RECEIPTS
=============================================================================*/

CREATE INDEX IX_GoodsReceipts_PurchaseOrderItemID_ReceiptDate
ON dbo.GoodsReceipts
(
    PurchaseOrderItemID,
    ReceiptDate
)
INCLUDE
(
    ReceivedQuantity,
    RejectedQuantity
);
GO


CREATE INDEX IX_GoodsReceipts_ReceiptDate
ON dbo.GoodsReceipts (ReceiptDate);
GO


/*=============================================================================
10. ORDERS
=============================================================================*/

CREATE INDEX IX_Orders_CustomerID_OrderDateTime
ON dbo.Orders
(
    CustomerID,
    OrderDateTime
)
INCLUDE
(
    OrderID,
    ChannelID,
    StoreID,
    BillingEmirateID,
    CampaignID,
    OrderStatus
);
GO


CREATE INDEX IX_Orders_OrderDateTime
ON dbo.Orders (OrderDateTime)
INCLUDE
(
    CustomerID,
    ChannelID,
    StoreID,
    BillingEmirateID,
    OrderStatus
);
GO


CREATE INDEX IX_Orders_ChannelID_OrderDateTime
ON dbo.Orders
(
    ChannelID,
    OrderDateTime
)
INCLUDE
(
    CustomerID,
    StoreID,
    BillingEmirateID,
    OrderStatus
);
GO


CREATE INDEX IX_Orders_StoreID_OrderDateTime
ON dbo.Orders
(
    StoreID,
    OrderDateTime
)
INCLUDE
(
    CustomerID,
    ChannelID,
    OrderStatus
)
WHERE StoreID IS NOT NULL;
GO


CREATE INDEX IX_Orders_BillingEmirateID_OrderDateTime
ON dbo.Orders
(
    BillingEmirateID,
    OrderDateTime
)
INCLUDE
(
    CustomerID,
    ChannelID,
    StoreID,
    OrderStatus
);
GO


CREATE INDEX IX_Orders_CampaignID
ON dbo.Orders (CampaignID)
INCLUDE
(
    CustomerID,
    OrderDateTime,
    ChannelID,
    OrderStatus
)
WHERE CampaignID IS NOT NULL;
GO


CREATE INDEX IX_Orders_ShippingAddressID
ON dbo.Orders (ShippingAddressID)
WHERE ShippingAddressID IS NOT NULL;
GO


/*=============================================================================
11. ORDER ITEMS
=============================================================================*/

CREATE INDEX IX_OrderItems_OrderID
ON dbo.OrderItems (OrderID)
INCLUDE
(
    ProductID,
    PromotionID,
    Quantity,
    NetSalesAmount,
    COGSAmount,
    GrossProfitAmount
);
GO


CREATE INDEX IX_OrderItems_ProductID_OrderID
ON dbo.OrderItems
(
    ProductID,
    OrderID
)
INCLUDE
(
    Quantity,
    UnitListPrice,
    DiscountRate,
    NetSalesAmount,
    COGSAmount,
    GrossProfitAmount
);
GO


CREATE INDEX IX_OrderItems_PromotionID
ON dbo.OrderItems (PromotionID)
INCLUDE
(
    OrderID,
    ProductID,
    Quantity,
    DiscountAmount,
    NetSalesAmount,
    GrossProfitAmount
)
WHERE PromotionID IS NOT NULL;
GO


/*=============================================================================
12. PAYMENTS
=============================================================================*/

CREATE INDEX IX_Payments_OrderID
ON dbo.Payments (OrderID)
INCLUDE
(
    PaymentDateTime,
    PaymentMethod,
    PaymentStatus,
    Amount
);
GO


CREATE INDEX IX_Payments_PaymentDateTime
ON dbo.Payments (PaymentDateTime);
GO


CREATE INDEX IX_Payments_Status_Method
ON dbo.Payments
(
    PaymentStatus,
    PaymentMethod
)
INCLUDE
(
    OrderID,
    Amount
);
GO


/*=============================================================================
13. RETURNS
=============================================================================*/

CREATE INDEX IX_Returns_OrderItemID
ON dbo.Returns (OrderItemID)
INCLUDE
(
    ReturnDate,
    ReturnQuantity,
    ReturnReason,
    RefundAmount,
    ReturnCondition
);
GO


CREATE INDEX IX_Returns_ReturnDate
ON dbo.Returns (ReturnDate)
INCLUDE
(
    OrderItemID,
    ReturnQuantity,
    RefundAmount
);
GO


CREATE INDEX IX_Returns_ReturnReason
ON dbo.Returns (ReturnReason)
INCLUDE
(
    OrderItemID,
    ReturnQuantity,
    RefundAmount
);
GO


/*=============================================================================
14. SHIPMENTS
=============================================================================*/

CREATE INDEX IX_Shipments_OrderID
ON dbo.Shipments (OrderID)
INCLUDE
(
    CarrierID,
    ShippedDateTime,
    PromisedDeliveryDate,
    DeliveredDateTime,
    ShipmentStatus
);
GO


CREATE INDEX IX_Shipments_CarrierID_ShippedDateTime
ON dbo.Shipments
(
    CarrierID,
    ShippedDateTime
)
INCLUDE
(
    OrderID,
    PromisedDeliveryDate,
    DeliveredDateTime,
    ShipmentStatus
);
GO


CREATE INDEX IX_Shipments_DeliveredDateTime
ON dbo.Shipments (DeliveredDateTime)
WHERE DeliveredDateTime IS NOT NULL;
GO


/*=============================================================================
15. INVENTORY SNAPSHOTS
=============================================================================*/

CREATE INDEX IX_InventorySnapshots_SnapshotDate_ProductID
ON dbo.InventorySnapshots
(
    SnapshotDate,
    ProductID
)
INCLUDE
(
    StoreID,
    WarehouseID,
    OnHandQuantity,
    ReservedQuantity,
    AvailableQuantity,
    UnitCost,
    ReorderPoint,
    SafetyStock
);
GO


CREATE INDEX IX_InventorySnapshots_ProductID_SnapshotDate
ON dbo.InventorySnapshots
(
    ProductID,
    SnapshotDate
)
INCLUDE
(
    StoreID,
    WarehouseID,
    AvailableQuantity,
    UnitCost,
    ReorderPoint,
    SafetyStock
);
GO


CREATE INDEX IX_InventorySnapshots_StoreID_SnapshotDate
ON dbo.InventorySnapshots
(
    StoreID,
    SnapshotDate
)
INCLUDE
(
    ProductID,
    AvailableQuantity,
    ReorderPoint,
    SafetyStock
)
WHERE StoreID IS NOT NULL;
GO


CREATE INDEX IX_InventorySnapshots_WarehouseID_SnapshotDate
ON dbo.InventorySnapshots
(
    WarehouseID,
    SnapshotDate
)
INCLUDE
(
    ProductID,
    AvailableQuantity,
    ReorderPoint,
    SafetyStock
)
WHERE WarehouseID IS NOT NULL;
GO


/*=============================================================================
16. VERIFY PROJECT INDEXES
=============================================================================*/

SELECT
    OBJECT_SCHEMA_NAME(i.object_id) AS SchemaName,
    OBJECT_NAME(i.object_id) AS TableName,
    i.name AS IndexName,
    i.type_desc AS IndexType,
    i.is_unique AS IsUnique,
    i.has_filter AS HasFilter
FROM sys.indexes AS i
WHERE OBJECT_SCHEMA_NAME(i.object_id) = 'dbo'
  AND i.name IS NOT NULL
ORDER BY
    TableName,
    IndexName;
GO


/*=============================================================================
17. COUNT CUSTOM IX_ INDEXES
=============================================================================*/

SELECT
    COUNT(*) AS CustomIndexCount
FROM sys.indexes AS i
WHERE OBJECT_SCHEMA_NAME(i.object_id) = 'dbo'
  AND i.name LIKE 'IX[_]%';
GO