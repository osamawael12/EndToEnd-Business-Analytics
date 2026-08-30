/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 03_constraints.sql
Purpose      : Create Foreign Keys, Unique Constraints and CHECK Constraints
Schema       : dbo
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. UNIQUE CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Emirates
ADD CONSTRAINT UQ_Emirates_EmirateCode
UNIQUE (EmirateCode);
GO

ALTER TABLE dbo.Emirates
ADD CONSTRAINT UQ_Emirates_EmirateName
UNIQUE (EmirateName);
GO


ALTER TABLE dbo.SalesChannels
ADD CONSTRAINT UQ_SalesChannels_ChannelName
UNIQUE (ChannelName);
GO


ALTER TABLE dbo.Departments
ADD CONSTRAINT UQ_Departments_DepartmentName
UNIQUE (DepartmentName);
GO


ALTER TABLE dbo.Customers
ADD CONSTRAINT UQ_Customers_CustomerNumber
UNIQUE (CustomerNumber);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT UQ_Products_SKU
UNIQUE (SKU);
GO


ALTER TABLE dbo.ProductSuppliers
ADD CONSTRAINT UQ_ProductSuppliers_Product_Supplier
UNIQUE (ProductID, SupplierID);
GO


ALTER TABLE dbo.CampaignCustomers
ADD CONSTRAINT UQ_CampaignCustomers_Campaign_Customer
UNIQUE (CampaignID, CustomerID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT UQ_Orders_OrderNumber
UNIQUE (OrderNumber);
GO


ALTER TABLE dbo.PurchaseOrders
ADD CONSTRAINT UQ_PurchaseOrders_Number
UNIQUE (PurchaseOrderNumber);
GO


ALTER TABLE dbo.Payments
ADD CONSTRAINT UQ_Payments_TransactionReference
UNIQUE (TransactionReference);
GO


/*=============================================================================
2. PRODUCT HIERARCHY FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.Categories
ADD CONSTRAINT FK_Categories_Departments
FOREIGN KEY (DepartmentID)
REFERENCES dbo.Departments (DepartmentID);
GO


ALTER TABLE dbo.Subcategories
ADD CONSTRAINT FK_Subcategories_Categories
FOREIGN KEY (CategoryID)
REFERENCES dbo.Categories (CategoryID);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT FK_Products_Subcategories
FOREIGN KEY (SubcategoryID)
REFERENCES dbo.Subcategories (SubcategoryID);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT FK_Products_Brands
FOREIGN KEY (BrandID)
REFERENCES dbo.Brands (BrandID);
GO


/*=============================================================================
3. GEOGRAPHY FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.Stores
ADD CONSTRAINT FK_Stores_Emirates
FOREIGN KEY (EmirateID)
REFERENCES dbo.Emirates (EmirateID);
GO


ALTER TABLE dbo.Warehouses
ADD CONSTRAINT FK_Warehouses_Emirates
FOREIGN KEY (EmirateID)
REFERENCES dbo.Emirates (EmirateID);
GO


ALTER TABLE dbo.CustomerAddresses
ADD CONSTRAINT FK_CustomerAddresses_Customers
FOREIGN KEY (CustomerID)
REFERENCES dbo.Customers (CustomerID);
GO


ALTER TABLE dbo.CustomerAddresses
ADD CONSTRAINT FK_CustomerAddresses_Emirates
FOREIGN KEY (EmirateID)
REFERENCES dbo.Emirates (EmirateID);
GO


/*=============================================================================
4. PRODUCT / SUPPLIER FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.ProductSuppliers
ADD CONSTRAINT FK_ProductSuppliers_Products
FOREIGN KEY (ProductID)
REFERENCES dbo.Products (ProductID);
GO


ALTER TABLE dbo.ProductSuppliers
ADD CONSTRAINT FK_ProductSuppliers_Suppliers
FOREIGN KEY (SupplierID)
REFERENCES dbo.Suppliers (SupplierID);
GO


/*=============================================================================
5. MARKETING FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.CampaignCustomers
ADD CONSTRAINT FK_CampaignCustomers_Campaigns
FOREIGN KEY (CampaignID)
REFERENCES dbo.MarketingCampaigns (CampaignID);
GO


ALTER TABLE dbo.CampaignCustomers
ADD CONSTRAINT FK_CampaignCustomers_Customers
FOREIGN KEY (CustomerID)
REFERENCES dbo.Customers (CustomerID);
GO


/*=============================================================================
6. PROCUREMENT FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.PurchaseOrders
ADD CONSTRAINT FK_PurchaseOrders_Suppliers
FOREIGN KEY (SupplierID)
REFERENCES dbo.Suppliers (SupplierID);
GO


ALTER TABLE dbo.PurchaseOrders
ADD CONSTRAINT FK_PurchaseOrders_Warehouses
FOREIGN KEY (WarehouseID)
REFERENCES dbo.Warehouses (WarehouseID);
GO


ALTER TABLE dbo.PurchaseOrderItems
ADD CONSTRAINT FK_PurchaseOrderItems_PurchaseOrders
FOREIGN KEY (PurchaseOrderID)
REFERENCES dbo.PurchaseOrders (PurchaseOrderID);
GO


ALTER TABLE dbo.PurchaseOrderItems
ADD CONSTRAINT FK_PurchaseOrderItems_Products
FOREIGN KEY (ProductID)
REFERENCES dbo.Products (ProductID);
GO


ALTER TABLE dbo.GoodsReceipts
ADD CONSTRAINT FK_GoodsReceipts_PurchaseOrderItems
FOREIGN KEY (PurchaseOrderItemID)
REFERENCES dbo.PurchaseOrderItems (PurchaseOrderItemID);
GO


/*=============================================================================
7. ORDERS FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_Customers
FOREIGN KEY (CustomerID)
REFERENCES dbo.Customers (CustomerID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_SalesChannels
FOREIGN KEY (ChannelID)
REFERENCES dbo.SalesChannels (ChannelID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_Stores
FOREIGN KEY (StoreID)
REFERENCES dbo.Stores (StoreID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_BillingEmirates
FOREIGN KEY (BillingEmirateID)
REFERENCES dbo.Emirates (EmirateID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_ShippingAddresses
FOREIGN KEY (ShippingAddressID)
REFERENCES dbo.CustomerAddresses (AddressID);
GO


ALTER TABLE dbo.Orders
ADD CONSTRAINT FK_Orders_MarketingCampaigns
FOREIGN KEY (CampaignID)
REFERENCES dbo.MarketingCampaigns (CampaignID);
GO


/*=============================================================================
8. ORDER ITEMS FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.OrderItems
ADD CONSTRAINT FK_OrderItems_Orders
FOREIGN KEY (OrderID)
REFERENCES dbo.Orders (OrderID);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT FK_OrderItems_Products
FOREIGN KEY (ProductID)
REFERENCES dbo.Products (ProductID);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT FK_OrderItems_Promotions
FOREIGN KEY (PromotionID)
REFERENCES dbo.Promotions (PromotionID);
GO


/*=============================================================================
9. PAYMENT FOREIGN KEY
=============================================================================*/

ALTER TABLE dbo.Payments
ADD CONSTRAINT FK_Payments_Orders
FOREIGN KEY (OrderID)
REFERENCES dbo.Orders (OrderID);
GO


/*=============================================================================
10. SHIPMENT FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.Shipments
ADD CONSTRAINT FK_Shipments_Orders
FOREIGN KEY (OrderID)
REFERENCES dbo.Orders (OrderID);
GO


ALTER TABLE dbo.Shipments
ADD CONSTRAINT FK_Shipments_Carriers
FOREIGN KEY (CarrierID)
REFERENCES dbo.Carriers (CarrierID);
GO


/*=============================================================================
11. RETURN FOREIGN KEY
=============================================================================*/

ALTER TABLE dbo.Returns
ADD CONSTRAINT FK_Returns_OrderItems
FOREIGN KEY (OrderItemID)
REFERENCES dbo.OrderItems (OrderItemID);
GO


/*=============================================================================
12. INVENTORY FOREIGN KEYS
=============================================================================*/

ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT FK_InventorySnapshots_Products
FOREIGN KEY (ProductID)
REFERENCES dbo.Products (ProductID);
GO


ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT FK_InventorySnapshots_Stores
FOREIGN KEY (StoreID)
REFERENCES dbo.Stores (StoreID);
GO


ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT FK_InventorySnapshots_Warehouses
FOREIGN KEY (WarehouseID)
REFERENCES dbo.Warehouses (WarehouseID);
GO


/*=============================================================================
13. PRODUCT CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Products
ADD CONSTRAINT CK_Products_StandardUnitCost
CHECK (StandardUnitCost >= 0);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT CK_Products_ListPrice
CHECK (ListPrice >= 0);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT CK_Products_Weight
CHECK (WeightKg IS NULL OR WeightKg > 0);
GO


ALTER TABLE dbo.Products
ADD CONSTRAINT CK_Products_DiscontinuedDate
CHECK
(
    DiscontinuedDate IS NULL
    OR DiscontinuedDate >= LaunchDate
);
GO


/*=============================================================================
14. CUSTOMER CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Customers
ADD CONSTRAINT CK_Customers_LoyaltyDate
CHECK
(
    LoyaltyJoinDate IS NULL
    OR LoyaltyJoinDate >= JoinDate
);
GO


ALTER TABLE dbo.Customers
ADD CONSTRAINT CK_Customers_LoyaltyConsistency
CHECK
(
       (IsLoyaltyMember = 0 AND LoyaltyJoinDate IS NULL)
    OR (IsLoyaltyMember = 1)
);
GO


/*=============================================================================
15. STORE CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Stores
ADD CONSTRAINT CK_Stores_Size
CHECK (StoreSizeSqM > 0);
GO


/*=============================================================================
16. SUPPLIER CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Suppliers
ADD CONSTRAINT CK_Suppliers_LeadTime
CHECK (StandardLeadTimeDays > 0);
GO


ALTER TABLE dbo.ProductSuppliers
ADD CONSTRAINT CK_ProductSuppliers_Cost
CHECK (CurrentUnitCost >= 0);
GO


ALTER TABLE dbo.ProductSuppliers
ADD CONSTRAINT CK_ProductSuppliers_MinimumOrderQuantity
CHECK (MinimumOrderQuantity > 0);
GO


/*=============================================================================
17. CAMPAIGN CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.MarketingCampaigns
ADD CONSTRAINT CK_MarketingCampaigns_Dates
CHECK (EndDate >= StartDate);
GO


ALTER TABLE dbo.MarketingCampaigns
ADD CONSTRAINT CK_MarketingCampaigns_Cost
CHECK (CampaignCost >= 0);
GO


ALTER TABLE dbo.CampaignCustomers
ADD CONSTRAINT CK_CampaignCustomers_ExperimentGroup
CHECK
(
    ExperimentGroup IN
    (
        'Control',
        'Treatment',
        'Not Applicable'
    )
);
GO


ALTER TABLE dbo.CampaignCustomers
ADD CONSTRAINT CK_CampaignCustomers_ConversionDate
CHECK
(
    ConversionDate IS NULL
    OR ConversionDate >= AssignedDate
);
GO


/*=============================================================================
18. PROMOTION CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Promotions
ADD CONSTRAINT CK_Promotions_Dates
CHECK (EndDate >= StartDate);
GO


ALTER TABLE dbo.Promotions
ADD CONSTRAINT CK_Promotions_DiscountValue
CHECK (DiscountValue >= 0);
GO


ALTER TABLE dbo.Promotions
ADD CONSTRAINT CK_Promotions_MinimumSpend
CHECK
(
    MinimumSpend IS NULL
    OR MinimumSpend >= 0
);
GO


/*=============================================================================
19. PROCUREMENT CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.PurchaseOrders
ADD CONSTRAINT CK_PurchaseOrders_Dates
CHECK (ExpectedDeliveryDate >= OrderDate);
GO


ALTER TABLE dbo.PurchaseOrders
ADD CONSTRAINT CK_PurchaseOrders_Status
CHECK
(
    PurchaseOrderStatus IN
    (
        'Open',
        'Partially Received',
        'Received',
        'Cancelled'
    )
);
GO


ALTER TABLE dbo.PurchaseOrderItems
ADD CONSTRAINT CK_PurchaseOrderItems_Quantity
CHECK (OrderedQuantity > 0);
GO


ALTER TABLE dbo.PurchaseOrderItems
ADD CONSTRAINT CK_PurchaseOrderItems_Cost
CHECK (UnitPurchaseCost >= 0);
GO


ALTER TABLE dbo.PurchaseOrderItems
ADD CONSTRAINT CK_PurchaseOrderItems_Amount
CHECK (OrderedAmount >= 0);
GO


ALTER TABLE dbo.GoodsReceipts
ADD CONSTRAINT CK_GoodsReceipts_Quantities
CHECK
(
    ReceivedQuantity >= 0
    AND RejectedQuantity >= 0
    AND RejectedQuantity <= ReceivedQuantity
);
GO


/*=============================================================================
20. ORDER CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Orders
ADD CONSTRAINT CK_Orders_Status
CHECK
(
    OrderStatus IN
    (
        'Completed',
        'Cancelled'
    )
);
GO


/*=============================================================================
21. ORDER ITEM CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_Quantity
CHECK (Quantity > 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_UnitListPrice
CHECK (UnitListPrice >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_DiscountRate
CHECK
(
    DiscountRate >= 0
    AND DiscountRate <= 1
);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_DiscountAmount
CHECK (DiscountAmount >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_UnitSellingPrice
CHECK (UnitSellingPrice >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_UnitCost
CHECK (UnitCost >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_GrossSales
CHECK (GrossSalesAmount >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_NetSales
CHECK (NetSalesAmount >= 0);
GO


ALTER TABLE dbo.OrderItems
ADD CONSTRAINT CK_OrderItems_COGS
CHECK (COGSAmount >= 0);
GO


/*=============================================================================
22. PAYMENT CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Payments
ADD CONSTRAINT CK_Payments_Amount
CHECK (Amount >= 0);
GO


ALTER TABLE dbo.Payments
ADD CONSTRAINT CK_Payments_Status
CHECK
(
    PaymentStatus IN
    (
        'Successful',
        'Failed',
        'Refunded',
        'Partially Refunded'
    )
);
GO


ALTER TABLE dbo.Payments
ADD CONSTRAINT CK_Payments_Method
CHECK
(
    PaymentMethod IN
    (
        'Credit Card',
        'Debit Card',
        'Digital Wallet',
        'Cash',
        'Buy Now Pay Later'
    )
);
GO


/*=============================================================================
23. SHIPMENT CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Shipments
ADD CONSTRAINT CK_Shipments_ShippingFee
CHECK (ShippingFee >= 0);
GO


ALTER TABLE dbo.Shipments
ADD CONSTRAINT CK_Shipments_DeliveryAttempts
CHECK (DeliveryAttemptCount >= 0);
GO


ALTER TABLE dbo.Shipments
ADD CONSTRAINT CK_Shipments_DeliveryDates
CHECK
(
    DeliveredDateTime IS NULL
    OR DeliveredDateTime >= ShippedDateTime
);
GO


ALTER TABLE dbo.Shipments
ADD CONSTRAINT CK_Shipments_Status
CHECK
(
    ShipmentStatus IN
    (
        'Shipped',
        'Delivered',
        'Delayed',
        'Failed Delivery'
    )
);
GO


/*=============================================================================
24. RETURN CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Returns
ADD CONSTRAINT CK_Returns_Quantity
CHECK (ReturnQuantity > 0);
GO


ALTER TABLE dbo.Returns
ADD CONSTRAINT CK_Returns_RefundAmount
CHECK (RefundAmount >= 0);
GO


ALTER TABLE dbo.Returns
ADD CONSTRAINT CK_Returns_Reason
CHECK
(
    ReturnReason IN
    (
        'Defective',
        'Wrong Item',
        'Changed Mind',
        'Size/Fit',
        'Damaged',
        'Not as Expected'
    )
);
GO


ALTER TABLE dbo.Returns
ADD CONSTRAINT CK_Returns_Channel
CHECK
(
    ReturnChannel IN
    (
        'Store',
        'Courier'
    )
);
GO


ALTER TABLE dbo.Returns
ADD CONSTRAINT CK_Returns_Condition
CHECK
(
    ReturnCondition IN
    (
        'Resellable',
        'Damaged',
        'Defective'
    )
);
GO


/*=============================================================================
25. INVENTORY CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT CK_InventorySnapshots_Quantities
CHECK
(
    OnHandQuantity >= 0
    AND ReservedQuantity >= 0
    AND AvailableQuantity >= 0
    AND ReorderPoint >= 0
    AND SafetyStock >= 0
);
GO


ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT CK_InventorySnapshots_AvailableQuantity
CHECK
(
    AvailableQuantity = OnHandQuantity - ReservedQuantity
);
GO


ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT CK_InventorySnapshots_Location
CHECK
(
       (StoreID IS NOT NULL AND WarehouseID IS NULL)
    OR (StoreID IS NULL AND WarehouseID IS NOT NULL)
);
GO


ALTER TABLE dbo.InventorySnapshots
ADD CONSTRAINT CK_InventorySnapshots_UnitCost
CHECK (UnitCost >= 0);
GO


/*=============================================================================
26. CALENDAR CHECK CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Calendar
ADD CONSTRAINT CK_Calendar_Quarter
CHECK (Quarter BETWEEN 1 AND 4);
GO


ALTER TABLE dbo.Calendar
ADD CONSTRAINT CK_Calendar_Month
CHECK (MonthNumber BETWEEN 1 AND 12);
GO


ALTER TABLE dbo.Calendar
ADD CONSTRAINT CK_Calendar_DayOfMonth
CHECK (DayOfMonth BETWEEN 1 AND 31);
GO


ALTER TABLE dbo.Calendar
ADD CONSTRAINT CK_Calendar_DayOfWeek
CHECK (DayOfWeekNumber BETWEEN 1 AND 7);
GO


/*=============================================================================
27. DOMAIN CONSTRAINTS
=============================================================================*/

ALTER TABLE dbo.Brands
ADD CONSTRAINT CK_Brands_BrandTier
CHECK
(
    BrandTier IN
    (
        'Value',
        'Mid-Market',
        'Premium'
    )
);
GO


ALTER TABLE dbo.Suppliers
ADD CONSTRAINT CK_Suppliers_SupplierTier
CHECK
(
    SupplierTier IN
    (
        'Strategic',
        'Preferred',
        'Standard'
    )
);
GO


ALTER TABLE dbo.CustomerAddresses
ADD CONSTRAINT CK_CustomerAddresses_AddressType
CHECK
(
    AddressType IN
    (
        'Home',
        'Work'
    )
);
GO


/*=============================================================================
28. VERIFY FOREIGN KEYS
=============================================================================*/

SELECT
    fk.name AS ForeignKeyName,
    OBJECT_SCHEMA_NAME(fk.parent_object_id) AS SchemaName,
    OBJECT_NAME(fk.parent_object_id) AS ChildTable,
    OBJECT_NAME(fk.referenced_object_id) AS ParentTable
FROM sys.foreign_keys AS fk
WHERE OBJECT_SCHEMA_NAME(fk.parent_object_id) = 'dbo'
ORDER BY ChildTable, ForeignKeyName;
GO


/*=============================================================================
29. VERIFY CONSTRAINT COUNTS
=============================================================================*/

SELECT
    'Foreign Keys' AS ConstraintType,
    COUNT(*) AS ConstraintCount
FROM sys.foreign_keys
WHERE OBJECT_SCHEMA_NAME(parent_object_id) = 'dbo'

UNION ALL

SELECT
    'Check Constraints',
    COUNT(*)
FROM sys.check_constraints
WHERE OBJECT_SCHEMA_NAME(parent_object_id) = 'dbo'

UNION ALL

SELECT
    'Unique Constraints',
    COUNT(*)
FROM sys.key_constraints
WHERE type = 'UQ'
  AND OBJECT_SCHEMA_NAME(parent_object_id) = 'dbo';
GO