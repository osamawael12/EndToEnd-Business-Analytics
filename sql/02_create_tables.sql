/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 02_create_tables.sql
Purpose      : Create the physical project tables
Schema       : dbo

Notes:
- Primary Keys are created here.
- Foreign Keys will be created in 03_constraints.sql.
- CHECK constraints will be created in 03_constraints.sql.
- Indexes will be created in 04_indexes.sql.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. Calendar
=============================================================================*/

CREATE TABLE dbo.Calendar
(
    [Date]              DATE            NOT NULL,
    [Year]              SMALLINT        NOT NULL,
    Quarter             TINYINT         NOT NULL,
    MonthNumber         TINYINT         NOT NULL,
    MonthName           VARCHAR(20)     NOT NULL,
    YearMonth           CHAR(7)         NOT NULL,
    WeekOfYear          TINYINT         NOT NULL,
    DayOfMonth          TINYINT         NOT NULL,
    DayOfWeekNumber     TINYINT         NOT NULL,
    DayOfWeekName       VARCHAR(20)     NOT NULL,
    IsWeekend           BIT             NOT NULL,
    IsUAEPublicHoliday  BIT             NOT NULL,
    HolidayName         VARCHAR(100)    NULL,
    RetailSeason        VARCHAR(50)     NULL,

    CONSTRAINT PK_Calendar
        PRIMARY KEY ([Date])
);
GO


/*=============================================================================
2. Emirates
=============================================================================*/

CREATE TABLE dbo.Emirates
(
    EmirateID       TINYINT         NOT NULL,
    EmirateName     VARCHAR(50)     NOT NULL,
    EmirateCode     VARCHAR(10)     NOT NULL,

    CONSTRAINT PK_Emirates
        PRIMARY KEY (EmirateID)
);
GO


/*=============================================================================
3. Sales Channels
=============================================================================*/

CREATE TABLE dbo.SalesChannels
(
    ChannelID       TINYINT         NOT NULL,
    ChannelName     VARCHAR(30)     NOT NULL,

    CONSTRAINT PK_SalesChannels
        PRIMARY KEY (ChannelID)
);
GO


/*=============================================================================
4. Departments
=============================================================================*/

CREATE TABLE dbo.Departments
(
    DepartmentID    SMALLINT        NOT NULL,
    DepartmentName  VARCHAR(100)    NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Departments
        PRIMARY KEY (DepartmentID)
);
GO


/*=============================================================================
5. Categories
=============================================================================*/

CREATE TABLE dbo.Categories
(
    CategoryID      INT             NOT NULL,
    DepartmentID    SMALLINT        NOT NULL,
    CategoryName    VARCHAR(100)    NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Categories
        PRIMARY KEY (CategoryID)
);
GO


/*=============================================================================
6. Subcategories
=============================================================================*/

CREATE TABLE dbo.Subcategories
(
    SubcategoryID       INT             NOT NULL,
    CategoryID          INT             NOT NULL,
    SubcategoryName     VARCHAR(100)    NOT NULL,
    IsActive            BIT             NOT NULL,

    CONSTRAINT PK_Subcategories
        PRIMARY KEY (SubcategoryID)
);
GO


/*=============================================================================
7. Brands
=============================================================================*/

CREATE TABLE dbo.Brands
(
    BrandID         INT             NOT NULL,
    BrandName       VARCHAR(100)    NOT NULL,
    BrandTier       VARCHAR(30)     NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Brands
        PRIMARY KEY (BrandID)
);
GO


/*=============================================================================
8. Products
=============================================================================*/

CREATE TABLE dbo.Products
(
    ProductID           INT             NOT NULL,
    SKU                 VARCHAR(40)     NOT NULL,
    ProductName         VARCHAR(200)    NOT NULL,
    SubcategoryID       INT             NOT NULL,
    BrandID             INT             NOT NULL,
    StandardUnitCost    DECIMAL(18,2)   NOT NULL,
    ListPrice           DECIMAL(18,2)   NOT NULL,
    LaunchDate          DATE            NOT NULL,
    DiscontinuedDate    DATE            NULL,
    WeightKg            DECIMAL(10,3)   NULL,
    IsActive            BIT             NOT NULL,

    CONSTRAINT PK_Products
        PRIMARY KEY (ProductID)
);
GO


/*=============================================================================
9. Suppliers
=============================================================================*/

CREATE TABLE dbo.Suppliers
(
    SupplierID              INT             NOT NULL,
    SupplierName            VARCHAR(150)    NOT NULL,
    SupplierCountry         VARCHAR(80)     NOT NULL,
    SupplierTier            VARCHAR(20)     NOT NULL,
    StandardLeadTimeDays    SMALLINT        NOT NULL,
    IsActive                BIT             NOT NULL,

    CONSTRAINT PK_Suppliers
        PRIMARY KEY (SupplierID)
);
GO


/*=============================================================================
10. Product Suppliers
=============================================================================*/

CREATE TABLE dbo.ProductSuppliers
(
    ProductSupplierID       BIGINT          NOT NULL,
    ProductID               INT             NOT NULL,
    SupplierID              INT             NOT NULL,
    SupplierProductCode     VARCHAR(50)     NOT NULL,
    CurrentUnitCost         DECIMAL(18,2)   NOT NULL,
    IsPrimarySupplier       BIT             NOT NULL,
    MinimumOrderQuantity    INT             NOT NULL,

    CONSTRAINT PK_ProductSuppliers
        PRIMARY KEY (ProductSupplierID)
);
GO


/*=============================================================================
11. Stores
=============================================================================*/

CREATE TABLE dbo.Stores
(
    StoreID         INT             NOT NULL,
    StoreName       VARCHAR(100)    NOT NULL,
    EmirateID       TINYINT         NOT NULL,
    StoreType       VARCHAR(30)     NOT NULL,
    OpeningDate     DATE            NOT NULL,
    StoreSizeSqM    DECIMAL(10,2)   NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Stores
        PRIMARY KEY (StoreID)
);
GO


/*=============================================================================
12. Warehouses
=============================================================================*/

CREATE TABLE dbo.Warehouses
(
    WarehouseID     SMALLINT        NOT NULL,
    WarehouseName   VARCHAR(100)    NOT NULL,
    EmirateID       TINYINT         NOT NULL,
    OpeningDate     DATE            NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Warehouses
        PRIMARY KEY (WarehouseID)
);
GO


/*=============================================================================
13. Customers
=============================================================================*/

CREATE TABLE dbo.Customers
(
    CustomerID          INT             NOT NULL,
    CustomerNumber      VARCHAR(30)     NOT NULL,
    FirstName           VARCHAR(80)     NOT NULL,
    LastName            VARCHAR(80)     NOT NULL,
    Gender              VARCHAR(20)     NULL,
    DateOfBirth         DATE            NULL,
    NationalityGroup    VARCHAR(50)     NULL,
    JoinDate            DATE            NOT NULL,
    AcquisitionChannel  VARCHAR(50)     NOT NULL,
    PreferredLanguage   VARCHAR(20)     NOT NULL,
    IsLoyaltyMember     BIT             NOT NULL,
    LoyaltyJoinDate     DATE            NULL,
    IsActive            BIT             NOT NULL,

    CONSTRAINT PK_Customers
        PRIMARY KEY (CustomerID)
);
GO


/*=============================================================================
14. Customer Addresses
=============================================================================*/

CREATE TABLE dbo.CustomerAddresses
(
    AddressID       BIGINT          NOT NULL,
    CustomerID      INT             NOT NULL,
    EmirateID       TINYINT         NOT NULL,
    CityArea        VARCHAR(100)    NOT NULL,
    AddressType     VARCHAR(20)     NOT NULL,
    IsDefault       BIT             NOT NULL,

    CONSTRAINT PK_CustomerAddresses
        PRIMARY KEY (AddressID)
);
GO


/*=============================================================================
15. Marketing Campaigns
=============================================================================*/

CREATE TABLE dbo.MarketingCampaigns
(
    CampaignID          INT             NOT NULL,
    CampaignName        VARCHAR(150)    NOT NULL,
    CampaignType        VARCHAR(50)     NOT NULL,
    MarketingChannel    VARCHAR(50)     NOT NULL,
    StartDate           DATE            NOT NULL,
    EndDate             DATE            NOT NULL,
    CampaignCost        DECIMAL(18,2)   NOT NULL,
    IsExperiment        BIT             NOT NULL,
    IsActive            BIT             NOT NULL,

    CONSTRAINT PK_MarketingCampaigns
        PRIMARY KEY (CampaignID)
);
GO


/*=============================================================================
16. Campaign Customers
=============================================================================*/

CREATE TABLE dbo.CampaignCustomers
(
    CampaignCustomerID  BIGINT          NOT NULL,
    CampaignID          INT             NOT NULL,
    CustomerID          INT             NOT NULL,
    ExperimentGroup     VARCHAR(20)     NOT NULL,
    AssignedDate        DATE            NOT NULL,
    WasExposed          BIT             NOT NULL,
    Converted           BIT             NOT NULL,
    ConversionDate      DATE            NULL,

    CONSTRAINT PK_CampaignCustomers
        PRIMARY KEY (CampaignCustomerID)
);
GO


/*=============================================================================
17. Promotions
=============================================================================*/

CREATE TABLE dbo.Promotions
(
    PromotionID     INT             NOT NULL,
    PromotionName   VARCHAR(150)    NOT NULL,
    PromotionType   VARCHAR(50)     NOT NULL,
    StartDate       DATE            NOT NULL,
    EndDate         DATE            NOT NULL,
    DiscountValue   DECIMAL(18,4)   NOT NULL,
    MinimumSpend    DECIMAL(18,2)   NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Promotions
        PRIMARY KEY (PromotionID)
);
GO


/*=============================================================================
18. Purchase Orders
=============================================================================*/

CREATE TABLE dbo.PurchaseOrders
(
    PurchaseOrderID         BIGINT          NOT NULL,
    PurchaseOrderNumber     VARCHAR(40)     NOT NULL,
    SupplierID              INT             NOT NULL,
    WarehouseID             SMALLINT        NOT NULL,
    OrderDate               DATE            NOT NULL,
    ExpectedDeliveryDate    DATE            NOT NULL,
    PurchaseOrderStatus     VARCHAR(30)     NOT NULL,

    CONSTRAINT PK_PurchaseOrders
        PRIMARY KEY (PurchaseOrderID)
);
GO


/*=============================================================================
19. Purchase Order Items
=============================================================================*/

CREATE TABLE dbo.PurchaseOrderItems
(
    PurchaseOrderItemID     BIGINT          NOT NULL,
    PurchaseOrderID         BIGINT          NOT NULL,
    ProductID               INT             NOT NULL,
    OrderedQuantity         INT             NOT NULL,
    UnitPurchaseCost        DECIMAL(18,2)   NOT NULL,
    OrderedAmount           DECIMAL(18,2)   NOT NULL,

    CONSTRAINT PK_PurchaseOrderItems
        PRIMARY KEY (PurchaseOrderItemID)
);
GO


/*=============================================================================
20. Goods Receipts
=============================================================================*/

CREATE TABLE dbo.GoodsReceipts
(
    GoodsReceiptID          BIGINT          NOT NULL,
    PurchaseOrderItemID     BIGINT          NOT NULL,
    ReceiptDate             DATE            NOT NULL,
    ReceivedQuantity        INT             NOT NULL,
    RejectedQuantity        INT             NOT NULL,
    RejectionReason         VARCHAR(100)    NULL,

    CONSTRAINT PK_GoodsReceipts
        PRIMARY KEY (GoodsReceiptID)
);
GO


/*=============================================================================
21. Orders
=============================================================================*/

CREATE TABLE dbo.Orders
(
    OrderID             BIGINT          NOT NULL,
    OrderNumber         VARCHAR(40)     NOT NULL,
    CustomerID          INT             NOT NULL,
    OrderDateTime       DATETIME2(0)    NOT NULL,
    ChannelID           TINYINT         NOT NULL,
    StoreID             INT             NULL,
    BillingEmirateID    TINYINT         NOT NULL,
    ShippingAddressID   BIGINT          NULL,
    CampaignID          INT             NULL,
    OrderStatus         VARCHAR(30)     NOT NULL,

    CONSTRAINT PK_Orders
        PRIMARY KEY (OrderID)
);
GO


/*=============================================================================
22. Order Items
=============================================================================*/

CREATE TABLE dbo.OrderItems
(
    OrderItemID         BIGINT          NOT NULL,
    OrderID             BIGINT          NOT NULL,
    ProductID           INT             NOT NULL,
    PromotionID         INT             NULL,
    Quantity            INT             NOT NULL,
    UnitListPrice       DECIMAL(18,2)   NOT NULL,
    DiscountRate        DECIMAL(9,4)    NOT NULL,
    DiscountAmount      DECIMAL(18,2)   NOT NULL,
    UnitSellingPrice    DECIMAL(18,2)   NOT NULL,
    UnitCost            DECIMAL(18,2)   NOT NULL,
    GrossSalesAmount    DECIMAL(18,2)   NOT NULL,
    NetSalesAmount      DECIMAL(18,2)   NOT NULL,
    COGSAmount          DECIMAL(18,2)   NOT NULL,
    GrossProfitAmount   DECIMAL(18,2)   NOT NULL,

    CONSTRAINT PK_OrderItems
        PRIMARY KEY (OrderItemID)
);
GO


/*=============================================================================
23. Payments
=============================================================================*/

CREATE TABLE dbo.Payments
(
    PaymentID               BIGINT          NOT NULL,
    OrderID                 BIGINT          NOT NULL,
    PaymentDateTime         DATETIME2(0)    NOT NULL,
    PaymentMethod           VARCHAR(40)     NOT NULL,
    PaymentStatus           VARCHAR(30)     NOT NULL,
    Amount                  DECIMAL(18,2)   NOT NULL,
    TransactionReference    VARCHAR(80)     NOT NULL,

    CONSTRAINT PK_Payments
        PRIMARY KEY (PaymentID)
);
GO


/*=============================================================================
24. Carriers
=============================================================================*/

CREATE TABLE dbo.Carriers
(
    CarrierID       SMALLINT        NOT NULL,
    CarrierName     VARCHAR(100)    NOT NULL,
    IsActive        BIT             NOT NULL,

    CONSTRAINT PK_Carriers
        PRIMARY KEY (CarrierID)
);
GO


/*=============================================================================
25. Shipments
=============================================================================*/

CREATE TABLE dbo.Shipments
(
    ShipmentID              BIGINT          NOT NULL,
    OrderID                 BIGINT          NOT NULL,
    CarrierID               SMALLINT        NOT NULL,
    ShippedDateTime         DATETIME2(0)    NOT NULL,
    PromisedDeliveryDate    DATE            NOT NULL,
    DeliveredDateTime       DATETIME2(0)    NULL,
    ShippingFee             DECIMAL(18,2)   NOT NULL,
    ShipmentStatus          VARCHAR(30)     NOT NULL,
    DeliveryAttemptCount    SMALLINT        NOT NULL,

    CONSTRAINT PK_Shipments
        PRIMARY KEY (ShipmentID)
);
GO


/*=============================================================================
26. Returns
=============================================================================*/

CREATE TABLE dbo.Returns
(
    ReturnID            BIGINT          NOT NULL,
    OrderItemID         BIGINT          NOT NULL,
    ReturnDate          DATE            NOT NULL,
    ReturnQuantity      INT             NOT NULL,
    ReturnReason        VARCHAR(80)     NOT NULL,
    ReturnChannel       VARCHAR(30)     NOT NULL,
    RefundAmount        DECIMAL(18,2)   NOT NULL,
    ReturnCondition     VARCHAR(30)     NOT NULL,

    CONSTRAINT PK_Returns
        PRIMARY KEY (ReturnID)
);
GO


/*=============================================================================
27. Inventory Snapshots
=============================================================================*/

CREATE TABLE dbo.InventorySnapshots
(
    InventorySnapshotID     BIGINT          NOT NULL,
    SnapshotDate            DATE            NOT NULL,
    ProductID               INT             NOT NULL,
    StoreID                 INT             NULL,
    WarehouseID             SMALLINT        NULL,
    OnHandQuantity          INT             NOT NULL,
    ReservedQuantity        INT             NOT NULL,
    AvailableQuantity       INT             NOT NULL,
    UnitCost                DECIMAL(18,2)   NOT NULL,
    ReorderPoint            INT             NOT NULL,
    SafetyStock             INT             NOT NULL,

    CONSTRAINT PK_InventorySnapshots
        PRIMARY KEY (InventorySnapshotID)
);
GO


/*=============================================================================
Verification
=============================================================================*/

SELECT
    s.name AS SchemaName,
    t.name AS TableName
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
WHERE s.name = 'dbo'
ORDER BY t.name;
GO


SELECT
    COUNT(*) AS ProjectTableCount
FROM sys.tables AS t
INNER JOIN sys.schemas AS s
    ON t.schema_id = s.schema_id
WHERE s.name = 'dbo'
  AND t.name IN
  (
      'Calendar',
      'Emirates',
      'SalesChannels',
      'Departments',
      'Categories',
      'Subcategories',
      'Brands',
      'Products',
      'Suppliers',
      'ProductSuppliers',
      'Stores',
      'Warehouses',
      'Customers',
      'CustomerAddresses',
      'MarketingCampaigns',
      'CampaignCustomers',
      'Promotions',
      'PurchaseOrders',
      'PurchaseOrderItems',
      'GoodsReceipts',
      'Orders',
      'OrderItems',
      'Payments',
      'Carriers',
      'Shipments',
      'Returns',
      'InventorySnapshots'
  );
GO