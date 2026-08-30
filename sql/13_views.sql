/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 13_views.sql
Purpose      : Reusable Trusted Analytical Views
Schema       : dbo

Design Principles
-----------------
1. Every view has a documented grain.
2. Completed sales logic is standardized.
3. Transaction-level economics are preserved.
4. Returns are pre-aggregated before joining to sales.
5. Views expose numeric values; presentation formatting belongs downstream.
6. Multi-row Payments / Returns / Shipments are never joined directly to
   OrderItems without prior aggregation.
7. Views are designed for SQL, Power BI and Streamlit consumption.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. vw_SalesDetail

Grain:
One row per completed OrderItem.

Purpose:
Trusted detailed sales view for commercial analysis.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_SalesDetail
AS

SELECT
    item.OrderItemID,
    ord.OrderID,
    ord.OrderNumber,

    ord.OrderDateTime,
    CAST(ord.OrderDateTime AS DATE) AS OrderDate,

    cal.[Year] AS SalesYear,
    cal.Quarter AS SalesQuarter,
    cal.MonthNumber AS SalesMonthNumber,
    cal.MonthName AS SalesMonthName,
    cal.YearMonth AS SalesYearMonth,
    cal.WeekOfYear AS SalesWeekOfYear,
    cal.DayOfWeekName,
    cal.IsWeekend,
    cal.IsUAEPublicHoliday,
    cal.HolidayName,
    cal.RetailSeason,

    ord.CustomerID,
    customer.CustomerNumber,
    customer.AcquisitionChannel,
    customer.IsLoyaltyMember,

    ord.ChannelID,
    channel.ChannelName,

    ord.StoreID,
    store.StoreName,
    store.StoreType,

    ord.BillingEmirateID,
    billingEmirate.EmirateName AS BillingEmirateName,

    ord.CampaignID,
    campaign.CampaignName,

    item.ProductID,
    product.SKU,
    product.ProductName,

    brand.BrandID,
    brand.BrandName,
    brand.BrandTier,

    subcategory.SubcategoryID,
    subcategory.SubcategoryName,

    category.CategoryID,
    category.CategoryName,

    department.DepartmentID,
    department.DepartmentName,

    item.PromotionID,
    promotion.PromotionName,
    promotion.PromotionType,

    item.Quantity,
    item.UnitListPrice,
    item.DiscountRate,
    item.DiscountAmount,
    item.UnitSellingPrice,
    item.UnitCost,

    item.GrossSalesAmount,
    item.NetSalesAmount,
    item.COGSAmount,
    item.GrossProfitAmount,

    CASE
        WHEN item.PromotionID IS NULL
            THEN 0
        ELSE 1
    END AS IsPromotionalSale

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

INNER JOIN dbo.Customers AS customer
    ON ord.CustomerID = customer.CustomerID

INNER JOIN dbo.SalesChannels AS channel
    ON ord.ChannelID = channel.ChannelID

LEFT JOIN dbo.Stores AS store
    ON ord.StoreID = store.StoreID

INNER JOIN dbo.Emirates AS billingEmirate
    ON ord.BillingEmirateID = billingEmirate.EmirateID

LEFT JOIN dbo.MarketingCampaigns AS campaign
    ON ord.CampaignID = campaign.CampaignID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

INNER JOIN dbo.Subcategories AS subcategory
    ON product.SubcategoryID = subcategory.SubcategoryID

INNER JOIN dbo.Categories AS category
    ON subcategory.CategoryID = category.CategoryID

INNER JOIN dbo.Departments AS department
    ON category.DepartmentID = department.DepartmentID

LEFT JOIN dbo.Promotions AS promotion
    ON item.PromotionID = promotion.PromotionID

WHERE ord.OrderStatus = 'Completed';
GO


/*=============================================================================
2. vw_OrderSummary

Grain:
One row per completed Order.

Purpose:
Safe order-level analysis without multiplying sales values.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_OrderSummary
AS

SELECT
    ord.OrderID,
    ord.OrderNumber,
    ord.OrderDateTime,
    CAST(ord.OrderDateTime AS DATE) AS OrderDate,

    ord.CustomerID,
    ord.ChannelID,
    channel.ChannelName,

    ord.StoreID,
    store.StoreName,

    ord.BillingEmirateID,
    emirate.EmirateName AS BillingEmirateName,

    ord.CampaignID,

    COUNT(item.OrderItemID)
        AS TotalOrderLines,

    COUNT(DISTINCT item.ProductID)
        AS DistinctProducts,

    SUM(item.Quantity)
        AS TotalUnits,

    SUM(item.GrossSalesAmount)
        AS TotalGrossSales,

    SUM(item.DiscountAmount)
        AS TotalDiscountAmount,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.COGSAmount)
        AS TotalCOGS,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.SalesChannels AS channel
    ON ord.ChannelID = channel.ChannelID

LEFT JOIN dbo.Stores AS store
    ON ord.StoreID = store.StoreID

INNER JOIN dbo.Emirates AS emirate
    ON ord.BillingEmirateID = emirate.EmirateID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    ord.OrderID,
    ord.OrderNumber,
    ord.OrderDateTime,
    ord.CustomerID,
    ord.ChannelID,
    channel.ChannelName,
    ord.StoreID,
    store.StoreName,
    ord.BillingEmirateID,
    emirate.EmirateName,
    ord.CampaignID;
GO


/*=============================================================================
3. vw_DailySales

Grain:
One row per Calendar Date.

Purpose:
Time-series reporting including zero-sales dates.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_DailySales
AS

SELECT
    cal.[Date] AS SalesDate,

    cal.[Year] AS SalesYear,
    cal.Quarter AS SalesQuarter,
    cal.MonthNumber AS SalesMonthNumber,
    cal.MonthName AS SalesMonthName,
    cal.YearMonth AS SalesYearMonth,
    cal.WeekOfYear AS SalesWeekOfYear,

    cal.DayOfWeekName,
    cal.IsWeekend,
    cal.IsUAEPublicHoliday,
    cal.HolidayName,
    cal.RetailSeason,

    COUNT(DISTINCT ord.OrderID)
        AS TotalOrders,

    COUNT(DISTINCT ord.CustomerID)
        AS TotalCustomers,

    COALESCE(SUM(item.Quantity), 0)
        AS TotalUnitsSold,

    COALESCE(SUM(item.GrossSalesAmount), 0)
        AS TotalGrossSales,

    COALESCE(SUM(item.DiscountAmount), 0)
        AS TotalDiscountAmount,

    COALESCE(SUM(item.NetSalesAmount), 0)
        AS TotalRevenue,

    COALESCE(SUM(item.COGSAmount), 0)
        AS TotalCOGS,

    COALESCE(SUM(item.GrossProfitAmount), 0)
        AS TotalGrossProfit

FROM dbo.Calendar AS cal

LEFT JOIN dbo.Orders AS ord
    ON CAST(ord.OrderDateTime AS DATE) = cal.[Date]
   AND ord.OrderStatus = 'Completed'

LEFT JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

GROUP BY
    cal.[Date],
    cal.[Year],
    cal.Quarter,
    cal.MonthNumber,
    cal.MonthName,
    cal.YearMonth,
    cal.WeekOfYear,
    cal.DayOfWeekName,
    cal.IsWeekend,
    cal.IsUAEPublicHoliday,
    cal.HolidayName,
    cal.RetailSeason;
GO


/*=============================================================================
4. vw_MonthlySales

Grain:
One row per YearMonth.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_MonthlySales
AS

SELECT
    cal.[Year] AS SalesYear,
    cal.MonthNumber AS SalesMonthNumber,
    cal.MonthName AS SalesMonthName,
    cal.YearMonth AS SalesYearMonth,

    COUNT(DISTINCT ord.OrderID)
        AS TotalOrders,

    COUNT(DISTINCT ord.CustomerID)
        AS TotalCustomers,

    SUM(item.Quantity)
        AS TotalUnitsSold,

    SUM(item.GrossSalesAmount)
        AS TotalGrossSales,

    SUM(item.DiscountAmount)
        AS TotalDiscountAmount,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.COGSAmount)
        AS TotalCOGS,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    cal.[Year],
    cal.MonthNumber,
    cal.MonthName,
    cal.YearMonth;
GO


/*=============================================================================
5. vw_CustomerSummary

Grain:
One row per Customer with at least one completed purchase.

Purpose:
Reusable customer commercial dataset.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_CustomerSummary
AS

WITH CustomerCommercial AS
(
    SELECT
        ord.CustomerID,

        MIN(CAST(ord.OrderDateTime AS DATE))
            AS FirstPurchaseDate,

        MAX(CAST(ord.OrderDateTime AS DATE))
            AS LastPurchaseDate,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.Quantity)
            AS TotalUnitsPurchased,

        SUM(item.GrossSalesAmount)
            AS TotalGrossSales,

        SUM(item.DiscountAmount)
            AS TotalDiscountAmount,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.COGSAmount)
            AS LifetimeCOGS,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit,

        COUNT(DISTINCT ord.ChannelID)
            AS DistinctChannelsUsed,

        COUNT(DISTINCT item.ProductID)
            AS DistinctProductsPurchased

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerReturns AS
(
    SELECT
        ord.CustomerID,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedUnits,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    customer.FirstName,
    customer.LastName,

    customer.JoinDate,
    customer.AcquisitionChannel,
    customer.PreferredLanguage,

    customer.IsLoyaltyMember,
    customer.LoyaltyJoinDate,
    customer.IsActive,

    commercial.FirstPurchaseDate,
    commercial.LastPurchaseDate,

    commercial.TotalCompletedOrders,
    commercial.TotalUnitsPurchased,

    commercial.TotalGrossSales,
    commercial.TotalDiscountAmount,
    commercial.LifetimeRevenue,
    commercial.LifetimeCOGS,
    commercial.LifetimeGrossProfit,

    commercial.DistinctChannelsUsed,
    commercial.DistinctProductsPurchased,

    CAST(
        commercial.LifetimeRevenue
        / NULLIF(commercial.TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * commercial.LifetimeGrossProfit
        / NULLIF(commercial.LifetimeRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        100.0 * commercial.TotalDiscountAmount
        / NULLIF(commercial.TotalGrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    COALESCE(
        customerReturns.TotalReturnedUnits,
        0
    ) AS TotalReturnedUnits,

    COALESCE(
        customerReturns.TotalRefundAmount,
        0
    ) AS TotalRefundAmount,

    CAST(
        100.0 *
        COALESCE(customerReturns.TotalReturnedUnits, 0)
        / NULLIF(commercial.TotalUnitsPurchased, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    commercial.LifetimeRevenue
        - COALESCE(customerReturns.TotalRefundAmount, 0)
        AS RevenueAfterReturns

FROM CustomerCommercial AS commercial

INNER JOIN dbo.Customers AS customer
    ON commercial.CustomerID = customer.CustomerID

LEFT JOIN CustomerReturns AS customerReturns
    ON commercial.CustomerID = customerReturns.CustomerID;
GO


/*=============================================================================
6. vw_ProductPerformance

Grain:
One row per Product.

Includes:
All master products, including products without completed sales.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_ProductPerformance
AS

WITH ProductSales AS
(
    SELECT
        item.ProductID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS TotalCustomers,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.GrossSalesAmount)
            AS TotalGrossSales,

        SUM(item.DiscountAmount)
            AS TotalDiscountAmount,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
ProductReturns AS
(
    SELECT
        item.ProductID,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedUnits,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    brand.BrandID,
    brand.BrandName,
    brand.BrandTier,

    subcategory.SubcategoryID,
    subcategory.SubcategoryName,

    category.CategoryID,
    category.CategoryName,

    department.DepartmentID,
    department.DepartmentName,

    product.StandardUnitCost,
    product.ListPrice,
    product.LaunchDate,
    product.DiscontinuedDate,
    product.IsActive,

    COALESCE(sales.TotalOrders, 0)
        AS TotalOrders,

    COALESCE(sales.TotalCustomers, 0)
        AS TotalCustomers,

    COALESCE(sales.TotalUnitsSold, 0)
        AS TotalUnitsSold,

    COALESCE(sales.TotalGrossSales, 0)
        AS TotalGrossSales,

    COALESCE(sales.TotalDiscountAmount, 0)
        AS TotalDiscountAmount,

    COALESCE(sales.TotalRevenue, 0)
        AS TotalRevenue,

    COALESCE(sales.TotalCOGS, 0)
        AS TotalCOGS,

    COALESCE(sales.TotalGrossProfit, 0)
        AS TotalGrossProfit,

    COALESCE(productReturns.TotalReturnedUnits, 0)
        AS TotalReturnedUnits,

    COALESCE(productReturns.TotalRefundAmount, 0)
        AS TotalRefundAmount,

    COALESCE(sales.TotalRevenue, 0)
        - COALESCE(productReturns.TotalRefundAmount, 0)
        AS RevenueAfterReturns,

    CAST(
        100.0 * COALESCE(sales.TotalGrossProfit, 0)
        / NULLIF(COALESCE(sales.TotalRevenue, 0), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        100.0 * COALESCE(productReturns.TotalReturnedUnits, 0)
        / NULLIF(COALESCE(sales.TotalUnitsSold, 0), 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct

FROM dbo.Products AS product

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

INNER JOIN dbo.Subcategories AS subcategory
    ON product.SubcategoryID = subcategory.SubcategoryID

INNER JOIN dbo.Categories AS category
    ON subcategory.CategoryID = category.CategoryID

INNER JOIN dbo.Departments AS department
    ON category.DepartmentID = department.DepartmentID

LEFT JOIN ProductSales AS sales
    ON product.ProductID = sales.ProductID

LEFT JOIN ProductReturns AS productReturns
    ON product.ProductID = productReturns.ProductID;
GO


/*=============================================================================
7. vw_StorePerformance

Grain:
One row per Store.

Important:
Only orders explicitly linked to StoreID contribute to store performance.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_StorePerformance
AS

WITH StoreSales AS
(
    SELECT
        ord.StoreID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS TotalCustomers,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.StoreID IS NOT NULL

    GROUP BY ord.StoreID
)
SELECT
    store.StoreID,
    store.StoreName,
    store.StoreType,

    store.EmirateID,
    emirate.EmirateName,

    store.OpeningDate,
    store.StoreSizeSqM,
    store.IsActive,

    COALESCE(sales.TotalOrders, 0)
        AS TotalOrders,

    COALESCE(sales.TotalCustomers, 0)
        AS TotalCustomers,

    COALESCE(sales.TotalUnitsSold, 0)
        AS TotalUnitsSold,

    COALESCE(sales.TotalRevenue, 0)
        AS TotalRevenue,

    COALESCE(sales.TotalGrossProfit, 0)
        AS TotalGrossProfit,

    CAST(
        COALESCE(sales.TotalRevenue, 0)
        / NULLIF(COALESCE(sales.TotalOrders, 0), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * COALESCE(sales.TotalGrossProfit, 0)
        / NULLIF(COALESCE(sales.TotalRevenue, 0), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        COALESCE(sales.TotalRevenue, 0)
        / NULLIF(store.StoreSizeSqM, 0)
        AS DECIMAL(18,2)
    ) AS RevenuePerSquareMeter,

    CAST(
        COALESCE(sales.TotalGrossProfit, 0)
        / NULLIF(store.StoreSizeSqM, 0)
        AS DECIMAL(18,2)
    ) AS GrossProfitPerSquareMeter

FROM dbo.Stores AS store

INNER JOIN dbo.Emirates AS emirate
    ON store.EmirateID = emirate.EmirateID

LEFT JOIN StoreSales AS sales
    ON store.StoreID = sales.StoreID;
GO


/*=============================================================================
8. vw_ReturnAnalysis

Grain:
One row per OrderItem that has at least one return.

Important:
Multiple Return records for the same OrderItem are aggregated.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_ReturnAnalysis
AS

WITH ReturnSummary AS
(
    SELECT
        ret.OrderItemID,

        COUNT(*) AS ReturnEvents,

        MIN(ret.ReturnDate)
            AS FirstReturnDate,

        MAX(ret.ReturnDate)
            AS LastReturnDate,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedQuantity,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    GROUP BY ret.OrderItemID
)
SELECT
    item.OrderItemID,

    ord.OrderID,
    ord.OrderNumber,
    ord.CustomerID,
    ord.ChannelID,
    channel.ChannelName,

    item.ProductID,
    product.SKU,
    product.ProductName,

    brand.BrandName,
    category.CategoryName,

    item.Quantity AS SoldQuantity,
    item.NetSalesAmount AS OriginalNetSales,
    item.GrossProfitAmount AS OriginalGrossProfit,

    returnSummary.ReturnEvents,
    returnSummary.FirstReturnDate,
    returnSummary.LastReturnDate,
    returnSummary.TotalReturnedQuantity,
    returnSummary.TotalRefundAmount,

    item.NetSalesAmount
        - returnSummary.TotalRefundAmount
        AS RevenueAfterReturns,

    CAST(
        100.0 * returnSummary.TotalReturnedQuantity
        / NULLIF(item.Quantity, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct

FROM ReturnSummary AS returnSummary

INNER JOIN dbo.OrderItems AS item
    ON returnSummary.OrderItemID = item.OrderItemID

INNER JOIN dbo.Orders AS ord
    ON item.OrderID = ord.OrderID

INNER JOIN dbo.SalesChannels AS channel
    ON ord.ChannelID = channel.ChannelID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

INNER JOIN dbo.Subcategories AS subcategory
    ON product.SubcategoryID = subcategory.SubcategoryID

INNER JOIN dbo.Categories AS category
    ON subcategory.CategoryID = category.CategoryID

WHERE ord.OrderStatus = 'Completed';
GO


/*=============================================================================
9. vw_InventoryStatus

Grain:
One row per Inventory Snapshot record.

Purpose:
Point-in-time inventory reporting.

Important:
Do NOT sum snapshots across dates to represent current inventory.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_InventoryStatus
AS

SELECT
    snapshot.InventorySnapshotID,
    snapshot.SnapshotDate,

    snapshot.ProductID,
    product.SKU,
    product.ProductName,

    snapshot.StoreID,
    store.StoreName,

    snapshot.WarehouseID,
    warehouse.WarehouseName,

    CASE
        WHEN snapshot.StoreID IS NOT NULL
            THEN 'Store'
        ELSE 'Warehouse'
    END AS LocationType,

    COALESCE(
        store.StoreName,
        warehouse.WarehouseName
    ) AS LocationName,

    snapshot.OnHandQuantity,
    snapshot.ReservedQuantity,
    snapshot.AvailableQuantity,

    snapshot.UnitCost,

    snapshot.OnHandQuantity
        * snapshot.UnitCost
        AS OnHandInventoryValue,

    snapshot.AvailableQuantity
        * snapshot.UnitCost
        AS AvailableInventoryValue,

    snapshot.ReorderPoint,
    snapshot.SafetyStock,

    CASE
        WHEN snapshot.AvailableQuantity = 0
            THEN 'Out of Stock'

        WHEN snapshot.AvailableQuantity <= snapshot.SafetyStock
            THEN 'Below Safety Stock'

        WHEN snapshot.AvailableQuantity <= snapshot.ReorderPoint
            THEN 'Reorder Required'

        ELSE 'Healthy'
    END AS InventoryStatus

FROM dbo.InventorySnapshots AS snapshot

INNER JOIN dbo.Products AS product
    ON snapshot.ProductID = product.ProductID

LEFT JOIN dbo.Stores AS store
    ON snapshot.StoreID = store.StoreID

LEFT JOIN dbo.Warehouses AS warehouse
    ON snapshot.WarehouseID = warehouse.WarehouseID;
GO


/*=============================================================================
10. vw_CurrentInventoryStatus

Grain:
One row per Product + Inventory Location.

Definition:
Latest available snapshot for each Product / Location combination.

Purpose:
Current/latest inventory reporting.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_CurrentInventoryStatus
AS

WITH RankedSnapshots AS
(
    SELECT
        snapshot.InventorySnapshotID,
        snapshot.SnapshotDate,
        snapshot.ProductID,
        snapshot.StoreID,
        snapshot.WarehouseID,
        snapshot.OnHandQuantity,
        snapshot.ReservedQuantity,
        snapshot.AvailableQuantity,
        snapshot.UnitCost,
        snapshot.ReorderPoint,
        snapshot.SafetyStock,

        ROW_NUMBER() OVER
        (
            PARTITION BY
                snapshot.ProductID,
                snapshot.StoreID,
                snapshot.WarehouseID

            ORDER BY
                snapshot.SnapshotDate DESC,
                snapshot.InventorySnapshotID DESC
        ) AS SnapshotRank

    FROM dbo.InventorySnapshots AS snapshot
)
SELECT
    ranked.InventorySnapshotID,
    ranked.SnapshotDate,

    ranked.ProductID,
    product.SKU,
    product.ProductName,

    ranked.StoreID,
    store.StoreName,

    ranked.WarehouseID,
    warehouse.WarehouseName,

    CASE
        WHEN ranked.StoreID IS NOT NULL
            THEN 'Store'
        ELSE 'Warehouse'
    END AS LocationType,

    COALESCE(
        store.StoreName,
        warehouse.WarehouseName
    ) AS LocationName,

    ranked.OnHandQuantity,
    ranked.ReservedQuantity,
    ranked.AvailableQuantity,

    ranked.UnitCost,

    ranked.OnHandQuantity
        * ranked.UnitCost
        AS OnHandInventoryValue,

    ranked.AvailableQuantity
        * ranked.UnitCost
        AS AvailableInventoryValue,

    ranked.ReorderPoint,
    ranked.SafetyStock,

    CASE
        WHEN ranked.AvailableQuantity = 0
            THEN 'Out of Stock'

        WHEN ranked.AvailableQuantity <= ranked.SafetyStock
            THEN 'Below Safety Stock'

        WHEN ranked.AvailableQuantity <= ranked.ReorderPoint
            THEN 'Reorder Required'

        ELSE 'Healthy'
    END AS InventoryStatus

FROM RankedSnapshots AS ranked

INNER JOIN dbo.Products AS product
    ON ranked.ProductID = product.ProductID

LEFT JOIN dbo.Stores AS store
    ON ranked.StoreID = store.StoreID

LEFT JOIN dbo.Warehouses AS warehouse
    ON ranked.WarehouseID = warehouse.WarehouseID

WHERE ranked.SnapshotRank = 1;
GO


/*=============================================================================
11. vw_PurchaseOrderPerformance

Grain:
One row per PurchaseOrderItem.

Purpose:
Procurement order and receipt performance.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_PurchaseOrderPerformance
AS

WITH ReceiptSummary AS
(
    SELECT
        receipt.PurchaseOrderItemID,

        MIN(receipt.ReceiptDate)
            AS FirstReceiptDate,

        MAX(receipt.ReceiptDate)
            AS FinalReceiptDate,

        SUM(receipt.ReceivedQuantity)
            AS TotalReceivedQuantity,

        SUM(receipt.RejectedQuantity)
            AS TotalRejectedQuantity

    FROM dbo.GoodsReceipts AS receipt

    GROUP BY receipt.PurchaseOrderItemID
)
SELECT
    purchaseOrder.PurchaseOrderID,
    purchaseOrder.PurchaseOrderNumber,

    purchaseItem.PurchaseOrderItemID,

    purchaseOrder.SupplierID,
    supplier.SupplierName,
    supplier.SupplierTier,

    purchaseOrder.WarehouseID,
    warehouse.WarehouseName,

    purchaseOrder.OrderDate,
    purchaseOrder.ExpectedDeliveryDate,
    purchaseOrder.PurchaseOrderStatus,

    purchaseItem.ProductID,
    product.SKU,
    product.ProductName,

    purchaseItem.OrderedQuantity,
    purchaseItem.UnitPurchaseCost,
    purchaseItem.OrderedAmount,

    COALESCE(
        receipt.TotalReceivedQuantity,
        0
    ) AS TotalReceivedQuantity,

    COALESCE(
        receipt.TotalRejectedQuantity,
        0
    ) AS TotalRejectedQuantity,

    purchaseItem.OrderedQuantity
        - COALESCE(receipt.TotalReceivedQuantity, 0)
        AS OutstandingQuantity,

    receipt.FirstReceiptDate,
    receipt.FinalReceiptDate,

    DATEDIFF(
        DAY,
        purchaseOrder.OrderDate,
        receipt.FirstReceiptDate
    ) AS FirstReceiptLeadTimeDays,

    DATEDIFF(
        DAY,
        purchaseOrder.OrderDate,
        receipt.FinalReceiptDate
    ) AS FinalReceiptLeadTimeDays,

    CASE
        WHEN receipt.FirstReceiptDate IS NULL
            THEN 'Not Received'

        WHEN receipt.FirstReceiptDate
            <= purchaseOrder.ExpectedDeliveryDate
            THEN 'First Receipt On Time'

        ELSE 'First Receipt Late'
    END AS FirstReceiptDeliveryStatus,

    CAST(
        100.0 * COALESCE(receipt.TotalReceivedQuantity, 0)
        / NULLIF(purchaseItem.OrderedQuantity, 0)
        AS DECIMAL(10,2)
    ) AS ReceiptRatePct,

    CAST(
        100.0 * COALESCE(receipt.TotalRejectedQuantity, 0)
        / NULLIF(COALESCE(receipt.TotalReceivedQuantity, 0), 0)
        AS DECIMAL(10,2)
    ) AS RejectionRatePct

FROM dbo.PurchaseOrderItems AS purchaseItem

INNER JOIN dbo.PurchaseOrders AS purchaseOrder
    ON purchaseItem.PurchaseOrderID
     = purchaseOrder.PurchaseOrderID

INNER JOIN dbo.Suppliers AS supplier
    ON purchaseOrder.SupplierID
     = supplier.SupplierID

INNER JOIN dbo.Warehouses AS warehouse
    ON purchaseOrder.WarehouseID
     = warehouse.WarehouseID

INNER JOIN dbo.Products AS product
    ON purchaseItem.ProductID
     = product.ProductID

LEFT JOIN ReceiptSummary AS receipt
    ON purchaseItem.PurchaseOrderItemID
     = receipt.PurchaseOrderItemID;
GO


/*=============================================================================
12. vw_SupplierPerformance

Grain:
One row per Supplier.

Purpose:
Supplier spend, fulfillment, lead-time and quality monitoring.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_SupplierPerformance
AS

WITH PurchaseItemBase AS
(
    SELECT
        purchaseOrder.SupplierID,
        purchaseOrder.PurchaseOrderID,
        purchaseOrder.OrderDate,
        purchaseOrder.ExpectedDeliveryDate,

        purchaseItem.PurchaseOrderItemID,
        purchaseItem.ProductID,
        purchaseItem.OrderedQuantity,
        purchaseItem.OrderedAmount

    FROM dbo.PurchaseOrders AS purchaseOrder

    INNER JOIN dbo.PurchaseOrderItems AS purchaseItem
        ON purchaseOrder.PurchaseOrderID
         = purchaseItem.PurchaseOrderID

    WHERE purchaseOrder.PurchaseOrderStatus <> 'Cancelled'
),
ReceiptSummary AS
(
    SELECT
        receipt.PurchaseOrderItemID,

        MIN(receipt.ReceiptDate)
            AS FirstReceiptDate,

        MAX(receipt.ReceiptDate)
            AS FinalReceiptDate,

        SUM(receipt.ReceivedQuantity)
            AS TotalReceivedQuantity,

        SUM(receipt.RejectedQuantity)
            AS TotalRejectedQuantity

    FROM dbo.GoodsReceipts AS receipt

    GROUP BY receipt.PurchaseOrderItemID
),
SupplierMetrics AS
(
    SELECT
        purchaseItem.SupplierID,

        COUNT(DISTINCT purchaseItem.PurchaseOrderID)
            AS TotalPurchaseOrders,

        COUNT(DISTINCT purchaseItem.ProductID)
            AS DistinctProductsOrdered,

        SUM(purchaseItem.OrderedQuantity)
            AS TotalOrderedQuantity,

        SUM(purchaseItem.OrderedAmount)
            AS TotalProcurementSpend,

        SUM(
            COALESCE(receipt.TotalReceivedQuantity, 0)
        ) AS TotalReceivedQuantity,

        SUM(
            COALESCE(receipt.TotalRejectedQuantity, 0)
        ) AS TotalRejectedQuantity,

        AVG(
            CAST(
                DATEDIFF(
                    DAY,
                    purchaseItem.OrderDate,
                    receipt.FirstReceiptDate
                )
                AS DECIMAL(18,2)
            )
        ) AS AverageFirstReceiptLeadTimeDays,

        SUM(
            CASE
                WHEN receipt.FirstReceiptDate
                    <= purchaseItem.ExpectedDeliveryDate
                    THEN 1
                ELSE 0
            END
        ) AS OnTimeReceivedLines,

        SUM(
            CASE
                WHEN receipt.FirstReceiptDate IS NOT NULL
                    THEN 1
                ELSE 0
            END
        ) AS ReceivedLines

    FROM PurchaseItemBase AS purchaseItem

    LEFT JOIN ReceiptSummary AS receipt
        ON purchaseItem.PurchaseOrderItemID
         = receipt.PurchaseOrderItemID

    GROUP BY purchaseItem.SupplierID
)
SELECT
    supplier.SupplierID,
    supplier.SupplierName,
    supplier.SupplierCountry,
    supplier.SupplierTier,
    supplier.StandardLeadTimeDays,
    supplier.IsActive,

    metrics.TotalPurchaseOrders,
    metrics.DistinctProductsOrdered,
    metrics.TotalOrderedQuantity,
    metrics.TotalProcurementSpend,
    metrics.TotalReceivedQuantity,
    metrics.TotalRejectedQuantity,

    metrics.AverageFirstReceiptLeadTimeDays,

    CAST(
        100.0 * metrics.TotalReceivedQuantity
        / NULLIF(metrics.TotalOrderedQuantity, 0)
        AS DECIMAL(10,2)
    ) AS ReceiptRatePct,

    CAST(
        100.0 * metrics.TotalRejectedQuantity
        / NULLIF(metrics.TotalReceivedQuantity, 0)
        AS DECIMAL(10,2)
    ) AS RejectionRatePct,

    CAST(
        100.0 * metrics.OnTimeReceivedLines
        / NULLIF(metrics.ReceivedLines, 0)
        AS DECIMAL(10,2)
    ) AS OnTimeFirstReceiptRatePct

FROM dbo.Suppliers AS supplier

LEFT JOIN SupplierMetrics AS metrics
    ON supplier.SupplierID = metrics.SupplierID;
GO


/*=============================================================================
13. vw_CampaignPerformance

Grain:
One row per Marketing Campaign.

Important:
Attributed revenue is not causal incremental revenue.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_CampaignPerformance
AS

WITH CampaignAudience AS
(
    SELECT
        campaignCustomer.CampaignID,

        COUNT(DISTINCT campaignCustomer.CustomerID)
            AS AssignedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.WasExposed = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ExposedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.Converted = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ConvertedCustomers

    FROM dbo.CampaignCustomers AS campaignCustomer

    GROUP BY campaignCustomer.CampaignID
),
CampaignSales AS
(
    SELECT
        ord.CampaignID,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS AttributedCustomers,

        SUM(item.NetSalesAmount)
            AS AttributedRevenue,

        SUM(item.GrossProfitAmount)
            AS AttributedGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.CampaignID IS NOT NULL

    GROUP BY ord.CampaignID
)
SELECT
    campaign.CampaignID,
    campaign.CampaignName,
    campaign.CampaignType,
    campaign.MarketingChannel,

    campaign.StartDate,
    campaign.EndDate,
    campaign.CampaignCost,

    campaign.IsExperiment,
    campaign.IsActive,

    COALESCE(audience.AssignedCustomers, 0)
        AS AssignedCustomers,

    COALESCE(audience.ExposedCustomers, 0)
        AS ExposedCustomers,

    COALESCE(audience.ConvertedCustomers, 0)
        AS ConvertedCustomers,

    CAST(
        100.0 * COALESCE(audience.ConvertedCustomers, 0)
        / NULLIF(COALESCE(audience.AssignedCustomers, 0), 0)
        AS DECIMAL(10,2)
    ) AS ConversionRatePct,

    COALESCE(sales.AttributedOrders, 0)
        AS AttributedOrders,

    COALESCE(sales.AttributedCustomers, 0)
        AS AttributedCustomers,

    COALESCE(sales.AttributedRevenue, 0)
        AS AttributedRevenue,

    COALESCE(sales.AttributedGrossProfit, 0)
        AS AttributedGrossProfit,

    COALESCE(sales.AttributedGrossProfit, 0)
        - campaign.CampaignCost
        AS GrossProfitAfterMarketingCost,

    CAST(
        100.0 * (
            COALESCE(sales.AttributedGrossProfit, 0)
            - campaign.CampaignCost
        )
        / NULLIF(campaign.CampaignCost, 0)
        AS DECIMAL(10,2)
    ) AS AttributedROMIPct

FROM dbo.MarketingCampaigns AS campaign

LEFT JOIN CampaignAudience AS audience
    ON campaign.CampaignID = audience.CampaignID

LEFT JOIN CampaignSales AS sales
    ON campaign.CampaignID = sales.CampaignID;
GO


/*=============================================================================
14. vw_FulfillmentPerformance

Grain:
One row per Shipment.

Purpose:
Delivery and carrier analysis.

Important:
An Order can have multiple Shipments.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_FulfillmentPerformance
AS

SELECT
    shipment.ShipmentID,
    shipment.OrderID,

    ord.OrderNumber,
    ord.CustomerID,
    ord.OrderDateTime,

    ord.BillingEmirateID,
    emirate.EmirateName AS BillingEmirateName,

    shipment.CarrierID,
    carrier.CarrierName,

    shipment.ShippedDateTime,
    shipment.PromisedDeliveryDate,
    shipment.DeliveredDateTime,

    shipment.ShippingFee,
    shipment.ShipmentStatus,
    shipment.DeliveryAttemptCount,

    DATEDIFF(
        DAY,
        shipment.ShippedDateTime,
        shipment.DeliveredDateTime
    ) AS DeliveryTimeDays,

    CASE
        WHEN shipment.DeliveredDateTime IS NULL
            THEN NULL

        WHEN
            CAST(shipment.DeliveredDateTime AS DATE)
            <= shipment.PromisedDeliveryDate
            THEN 1

        ELSE 0
    END AS IsDeliveredOnTime,

    CASE
        WHEN shipment.DeliveredDateTime IS NULL
            THEN 'Not Delivered'

        WHEN
            CAST(shipment.DeliveredDateTime AS DATE)
            <= shipment.PromisedDeliveryDate
            THEN 'On Time'

        ELSE 'Late'
    END AS DeliveryPerformanceStatus

FROM dbo.Shipments AS shipment

INNER JOIN dbo.Orders AS ord
    ON shipment.OrderID = ord.OrderID

INNER JOIN dbo.Carriers AS carrier
    ON shipment.CarrierID = carrier.CarrierID

INNER JOIN dbo.Emirates AS emirate
    ON ord.BillingEmirateID = emirate.EmirateID;
GO


/*=============================================================================
15. vw_CarrierPerformance

Grain:
One row per Carrier.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_CarrierPerformance
AS

SELECT
    carrier.CarrierID,
    carrier.CarrierName,

    COUNT(shipment.ShipmentID)
        AS TotalShipments,

    SUM(
        CASE
            WHEN shipment.DeliveredDateTime IS NOT NULL
                THEN 1
            ELSE 0
        END
    ) AS DeliveredShipments,

    SUM(
        CASE
            WHEN
                shipment.DeliveredDateTime IS NOT NULL
                AND CAST(shipment.DeliveredDateTime AS DATE)
                    <= shipment.PromisedDeliveryDate
                THEN 1
            ELSE 0
        END
    ) AS OnTimeDeliveredShipments,

    CAST(
        100.0 *
        SUM(
            CASE
                WHEN
                    shipment.DeliveredDateTime IS NOT NULL
                    AND CAST(shipment.DeliveredDateTime AS DATE)
                        <= shipment.PromisedDeliveryDate
                    THEN 1
                ELSE 0
            END
        )
        /
        NULLIF(
            SUM(
                CASE
                    WHEN shipment.DeliveredDateTime IS NOT NULL
                        THEN 1
                    ELSE 0
                END
            ),
            0
        )
        AS DECIMAL(10,2)
    ) AS OnTimeDeliveryRatePct,

    CAST(
        AVG(
            CASE
                WHEN shipment.DeliveredDateTime IS NOT NULL
                    THEN DATEDIFF(
                        DAY,
                        shipment.ShippedDateTime,
                        shipment.DeliveredDateTime
                    ) * 1.0
            END
        )
        AS DECIMAL(18,2)
    ) AS AverageDeliveryTimeDays,

    CAST(
        AVG(shipment.DeliveryAttemptCount * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageDeliveryAttempts,

    SUM(shipment.ShippingFee)
        AS TotalRecordedShippingFees

FROM dbo.Carriers AS carrier

LEFT JOIN dbo.Shipments AS shipment
    ON carrier.CarrierID = shipment.CarrierID

GROUP BY
    carrier.CarrierID,
    carrier.CarrierName;
GO


/*=============================================================================
16. vw_PaymentPerformance

Grain:
One row per Payment event.

Purpose:
Safe payment-event analysis.

Important:
Do not sum this view with order sales without respecting Payment grain.
=============================================================================*/

CREATE OR ALTER VIEW dbo.vw_PaymentPerformance
AS

SELECT
    payment.PaymentID,
    payment.OrderID,

    ord.OrderNumber,
    ord.CustomerID,
    ord.ChannelID,
    channel.ChannelName,

    payment.PaymentDateTime,
    payment.PaymentMethod,
    payment.PaymentStatus,
    payment.Amount,
    payment.TransactionReference

FROM dbo.Payments AS payment

INNER JOIN dbo.Orders AS ord
    ON payment.OrderID = ord.OrderID

INNER JOIN dbo.SalesChannels AS channel
    ON ord.ChannelID = channel.ChannelID;
GO


/*=============================================================================
17. VIEW VERIFICATION
=============================================================================*/

SELECT
    schemaInfo.name AS SchemaName,
    viewInfo.name AS ViewName

FROM sys.views AS viewInfo

INNER JOIN sys.schemas AS schemaInfo
    ON viewInfo.schema_id = schemaInfo.schema_id

WHERE
    schemaInfo.name = 'dbo'

    AND viewInfo.name IN
    (
        'vw_SalesDetail',
        'vw_OrderSummary',
        'vw_DailySales',
        'vw_MonthlySales',
        'vw_CustomerSummary',
        'vw_ProductPerformance',
        'vw_StorePerformance',
        'vw_ReturnAnalysis',
        'vw_InventoryStatus',
        'vw_CurrentInventoryStatus',
        'vw_PurchaseOrderPerformance',
        'vw_SupplierPerformance',
        'vw_CampaignPerformance',
        'vw_FulfillmentPerformance',
        'vw_CarrierPerformance',
        'vw_PaymentPerformance'
    )

ORDER BY ViewName;
GO


/*=============================================================================
18. VIEW CONTROL COUNTS

Expected:
- SalesDetail rows = completed-order OrderItem rows
- OrderSummary rows = completed orders having OrderItems
- CustomerSummary rows = customers with completed purchases
=============================================================================*/

SELECT
    'vw_SalesDetail' AS ViewName,
    COUNT(*) AS RowCount
FROM dbo.vw_SalesDetail

UNION ALL

SELECT
    'vw_OrderSummary',
    COUNT(*)
FROM dbo.vw_OrderSummary

UNION ALL

SELECT
    'vw_CustomerSummary',
    COUNT(*)
FROM dbo.vw_CustomerSummary

UNION ALL

SELECT
    'vw_ProductPerformance',
    COUNT(*)
FROM dbo.vw_ProductPerformance

UNION ALL

SELECT
    'vw_StorePerformance',
    COUNT(*)
FROM dbo.vw_StorePerformance

UNION ALL

SELECT
    'vw_CurrentInventoryStatus',
    COUNT(*)
FROM dbo.vw_CurrentInventoryStatus

UNION ALL

SELECT
    'vw_SupplierPerformance',
    COUNT(*)
FROM dbo.vw_SupplierPerformance

UNION ALL

SELECT
    'vw_CampaignPerformance',
    COUNT(*)
FROM dbo.vw_CampaignPerformance;
GO


/*=============================================================================
19. SALES VIEW RECONCILIATION

Expected:
vw_SalesDetail revenue = source completed-order revenue.
=============================================================================*/

WITH ViewMetrics AS
(
    SELECT
        COUNT(*) AS ViewOrderItemRows,
        SUM(NetSalesAmount) AS ViewRevenue,
        SUM(COGSAmount) AS ViewCOGS,
        SUM(GrossProfitAmount) AS ViewGrossProfit

    FROM dbo.vw_SalesDetail
),
SourceMetrics AS
(
    SELECT
        COUNT(*) AS SourceOrderItemRows,
        SUM(item.NetSalesAmount) AS SourceRevenue,
        SUM(item.COGSAmount) AS SourceCOGS,
        SUM(item.GrossProfitAmount) AS SourceGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    viewMetrics.ViewOrderItemRows,
    sourceMetrics.SourceOrderItemRows,

    viewMetrics.ViewRevenue,
    sourceMetrics.SourceRevenue,

    viewMetrics.ViewCOGS,
    sourceMetrics.SourceCOGS,

    viewMetrics.ViewGrossProfit,
    sourceMetrics.SourceGrossProfit,

    CASE
        WHEN
            viewMetrics.ViewOrderItemRows
                = sourceMetrics.SourceOrderItemRows

            AND ABS(
                viewMetrics.ViewRevenue
                - sourceMetrics.SourceRevenue
            ) < 0.01

            AND ABS(
                viewMetrics.ViewCOGS
                - sourceMetrics.SourceCOGS
            ) < 0.01

            AND ABS(
                viewMetrics.ViewGrossProfit
                - sourceMetrics.SourceGrossProfit
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS SalesViewValidationStatus

FROM ViewMetrics AS viewMetrics

CROSS JOIN SourceMetrics AS sourceMetrics;
GO


/*=============================================================================
END OF SCRIPT

13_views.sql

Views Created
-------------
01. dbo.vw_SalesDetail
    Grain: One row per completed OrderItem

02. dbo.vw_OrderSummary
    Grain: One row per completed Order

03. dbo.vw_DailySales
    Grain: One row per Calendar Date

04. dbo.vw_MonthlySales
    Grain: One row per active sales month

05. dbo.vw_CustomerSummary
    Grain: One row per purchasing Customer

06. dbo.vw_ProductPerformance
    Grain: One row per Product

07. dbo.vw_StorePerformance
    Grain: One row per Store

08. dbo.vw_ReturnAnalysis
    Grain: One row per returned OrderItem

09. dbo.vw_InventoryStatus
    Grain: One row per Inventory Snapshot

10. dbo.vw_CurrentInventoryStatus
    Grain: One row per Product / Location latest snapshot

11. dbo.vw_PurchaseOrderPerformance
    Grain: One row per PurchaseOrderItem

12. dbo.vw_SupplierPerformance
    Grain: One row per Supplier

13. dbo.vw_CampaignPerformance
    Grain: One row per Campaign

14. dbo.vw_FulfillmentPerformance
    Grain: One row per Shipment

15. dbo.vw_CarrierPerformance
    Grain: One row per Carrier

16. dbo.vw_PaymentPerformance
    Grain: One row per Payment event

Next Script:
14_stored_procedures.sql
=============================================================================*/