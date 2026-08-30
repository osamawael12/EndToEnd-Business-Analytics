/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 14_stored_procedures.sql
Purpose      : Parameterized Reusable Analytical Stored Procedures
Schema       : dbo

Design Principles
-----------------
1. Stored procedures consume trusted analytical views where appropriate.
2. Parameters are optional unless business logic requires them.
3. Invalid date ranges are rejected.
4. Raw numeric values are returned for downstream BI / Streamlit use.
5. Completed-order logic is inherited from trusted sales views.
6. Queries preserve the documented grain.
7. Procedures avoid dynamic SQL unless analytically necessary.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. usp_GetSalesPerformance

Purpose:
Return sales KPIs for a configurable date range and optional commercial filters.

Parameters:
@StartDate
@EndDate
@EmirateID
@StoreID
@ChannelID
@CategoryID

Grain:
One summary row.
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetSalesPerformance
    @StartDate      DATE        = NULL,
    @EndDate        DATE        = NULL,
    @EmirateID      TINYINT     = NULL,
    @StoreID        INT         = NULL,
    @ChannelID      TINYINT     = NULL,
    @CategoryID     INT         = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50001, 'StartDate cannot be later than EndDate.', 1;
    END;


    SELECT
        COUNT(DISTINCT sales.OrderID)
            AS TotalOrders,

        COUNT(DISTINCT sales.CustomerID)
            AS TotalCustomers,

        COUNT(sales.OrderItemID)
            AS TotalOrderItemRows,

        COALESCE(SUM(sales.Quantity), 0)
            AS TotalUnitsSold,

        COALESCE(SUM(sales.GrossSalesAmount), 0)
            AS TotalGrossSales,

        COALESCE(SUM(sales.DiscountAmount), 0)
            AS TotalDiscountAmount,

        COALESCE(SUM(sales.NetSalesAmount), 0)
            AS TotalRevenue,

        COALESCE(SUM(sales.COGSAmount), 0)
            AS TotalCOGS,

        COALESCE(SUM(sales.GrossProfitAmount), 0)
            AS TotalGrossProfit,

        CAST(
            COALESCE(SUM(sales.NetSalesAmount), 0)
            / NULLIF(COUNT(DISTINCT sales.OrderID), 0)
            AS DECIMAL(18,2)
        ) AS AverageOrderValue,

        CAST(
            100.0 * COALESCE(SUM(sales.GrossProfitAmount), 0)
            / NULLIF(COALESCE(SUM(sales.NetSalesAmount), 0), 0)
            AS DECIMAL(10,2)
        ) AS GrossMarginPct,

        CAST(
            100.0 * COALESCE(SUM(sales.DiscountAmount), 0)
            / NULLIF(COALESCE(SUM(sales.GrossSalesAmount), 0), 0)
            AS DECIMAL(10,2)
        ) AS EffectiveDiscountRatePct

    FROM dbo.vw_SalesDetail AS sales

    WHERE
        (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
        AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)
        AND (@EmirateID IS NULL OR sales.BillingEmirateID = @EmirateID)
        AND (@StoreID IS NULL OR sales.StoreID = @StoreID)
        AND (@ChannelID IS NULL OR sales.ChannelID = @ChannelID)
        AND (@CategoryID IS NULL OR sales.CategoryID = @CategoryID);
END;
GO


/*=============================================================================
2. usp_GetSalesTrend

Purpose:
Return monthly sales performance for a configurable period.

Grain:
One row per month.
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetSalesTrend
    @StartDate      DATE        = NULL,
    @EndDate        DATE        = NULL,
    @ChannelID      TINYINT     = NULL,
    @EmirateID      TINYINT     = NULL,
    @CategoryID     INT         = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50002, 'StartDate cannot be later than EndDate.', 1;
    END;


    WITH MonthlyPerformance AS
    (
        SELECT
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS TotalCustomers,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
            AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)
            AND (@ChannelID IS NULL OR sales.ChannelID = @ChannelID)
            AND (@EmirateID IS NULL OR sales.BillingEmirateID = @EmirateID)
            AND (@CategoryID IS NULL OR sales.CategoryID = @CategoryID)

        GROUP BY
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth
    ),
    TrendComparison AS
    (
        SELECT
            SalesYear,
            SalesMonthNumber,
            SalesYearMonth,
            TotalOrders,
            TotalCustomers,
            TotalUnitsSold,
            TotalRevenue,
            TotalGrossProfit,

            LAG(TotalRevenue) OVER
            (
                ORDER BY
                    SalesYear,
                    SalesMonthNumber
            ) AS PreviousMonthRevenue

        FROM MonthlyPerformance
    )
    SELECT
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,

        TotalOrders,
        TotalCustomers,
        TotalUnitsSold,
        TotalRevenue,
        TotalGrossProfit,

        CAST(
            TotalRevenue
            / NULLIF(TotalOrders, 0)
            AS DECIMAL(18,2)
        ) AS AverageOrderValue,

        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ) AS GrossMarginPct,

        PreviousMonthRevenue,

        CAST(
            100.0 * (
                TotalRevenue - PreviousMonthRevenue
            )
            / NULLIF(PreviousMonthRevenue, 0)
            AS DECIMAL(10,2)
        ) AS RevenueMoMGrowthPct

    FROM TrendComparison

    ORDER BY
        SalesYear,
        SalesMonthNumber;
END;
GO


/*=============================================================================
3. usp_GetCustomerProfile

Purpose:
Return a customer master / commercial profile.

Parameter:
@CustomerID is required.

Grain:
One row per requested customer.
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetCustomerProfile
    @CustomerID INT
AS
BEGIN
    SET NOCOUNT ON;

    IF @CustomerID IS NULL
    BEGIN
        THROW 50003, 'CustomerID is required.', 1;
    END;


    IF NOT EXISTS
    (
        SELECT 1
        FROM dbo.Customers AS customer
        WHERE customer.CustomerID = @CustomerID
    )
    BEGIN
        THROW 50004, 'CustomerID does not exist.', 1;
    END;


    SELECT
        customer.CustomerID,
        customer.CustomerNumber,

        CONCAT(
            customer.FirstName,
            ' ',
            customer.LastName
        ) AS CustomerName,

        customer.Gender,
        customer.DateOfBirth,
        customer.NationalityGroup,

        customer.JoinDate,
        customer.AcquisitionChannel,
        customer.PreferredLanguage,

        customer.IsLoyaltyMember,
        customer.LoyaltyJoinDate,
        customer.IsActive,

        summary.FirstPurchaseDate,
        summary.LastPurchaseDate,

        summary.TotalCompletedOrders,
        summary.TotalUnitsPurchased,

        summary.TotalGrossSales,
        summary.TotalDiscountAmount,
        summary.LifetimeRevenue,
        summary.LifetimeCOGS,
        summary.LifetimeGrossProfit,

        summary.AverageOrderValue,
        summary.GrossMarginPct,
        summary.EffectiveDiscountRatePct,

        summary.DistinctChannelsUsed,
        summary.DistinctProductsPurchased,

        summary.TotalReturnedUnits,
        summary.TotalRefundAmount,
        summary.UnitReturnRatePct,
        summary.RevenueAfterReturns

    FROM dbo.Customers AS customer

    LEFT JOIN dbo.vw_CustomerSummary AS summary
        ON customer.CustomerID = summary.CustomerID

    WHERE customer.CustomerID = @CustomerID;


    /* Purchase history */

    SELECT
        orders.OrderID,
        orders.OrderNumber,
        orders.OrderDateTime,
        orders.ChannelName,
        orders.StoreName,
        orders.BillingEmirateName,

        orders.TotalOrderLines,
        orders.DistinctProducts,
        orders.TotalUnits,
        orders.TotalRevenue,
        orders.TotalGrossProfit

    FROM dbo.vw_OrderSummary AS orders

    WHERE orders.CustomerID = @CustomerID

    ORDER BY
        orders.OrderDateTime DESC,
        orders.OrderID DESC;
END;
GO


/*=============================================================================
4. usp_GetProductPerformance

Purpose:
Return product-level performance with optional date filters.

Parameters:
@ProductID is required.
@StartDate and @EndDate are optional.

Result Sets:
1. Product commercial summary
2. Monthly trend
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetProductPerformance
    @ProductID      INT,
    @StartDate      DATE = NULL,
    @EndDate        DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF @ProductID IS NULL
    BEGIN
        THROW 50005, 'ProductID is required.', 1;
    END;


    IF NOT EXISTS
    (
        SELECT 1
        FROM dbo.Products AS product
        WHERE product.ProductID = @ProductID
    )
    BEGIN
        THROW 50006, 'ProductID does not exist.', 1;
    END;


    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50007, 'StartDate cannot be later than EndDate.', 1;
    END;


    /* Result Set 1: Summary */

    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        brand.BrandName,
        subcategory.SubcategoryName,
        category.CategoryName,
        department.DepartmentName,

        COUNT(DISTINCT sales.OrderID)
            AS TotalOrders,

        COUNT(DISTINCT sales.CustomerID)
            AS TotalCustomers,

        COALESCE(SUM(sales.Quantity), 0)
            AS TotalUnitsSold,

        COALESCE(SUM(sales.GrossSalesAmount), 0)
            AS TotalGrossSales,

        COALESCE(SUM(sales.DiscountAmount), 0)
            AS TotalDiscountAmount,

        COALESCE(SUM(sales.NetSalesAmount), 0)
            AS TotalRevenue,

        COALESCE(SUM(sales.COGSAmount), 0)
            AS TotalCOGS,

        COALESCE(SUM(sales.GrossProfitAmount), 0)
            AS TotalGrossProfit,

        CAST(
            100.0 * COALESCE(SUM(sales.GrossProfitAmount), 0)
            / NULLIF(COALESCE(SUM(sales.NetSalesAmount), 0), 0)
            AS DECIMAL(10,2)
        ) AS GrossMarginPct

    FROM dbo.Products AS product

    INNER JOIN dbo.Brands AS brand
        ON product.BrandID = brand.BrandID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

    INNER JOIN dbo.Departments AS department
        ON category.DepartmentID = department.DepartmentID

    LEFT JOIN dbo.vw_SalesDetail AS sales
        ON product.ProductID = sales.ProductID
       AND (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
       AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)

    WHERE product.ProductID = @ProductID

    GROUP BY
        product.ProductID,
        product.SKU,
        product.ProductName,
        brand.BrandName,
        subcategory.SubcategoryName,
        category.CategoryName,
        department.DepartmentName;


    /* Result Set 2: Monthly Trend */

    SELECT
        sales.SalesYear,
        sales.SalesMonthNumber,
        sales.SalesYearMonth,

        SUM(sales.Quantity)
            AS TotalUnitsSold,

        SUM(sales.NetSalesAmount)
            AS TotalRevenue,

        SUM(sales.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.vw_SalesDetail AS sales

    WHERE
        sales.ProductID = @ProductID
        AND (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
        AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)

    GROUP BY
        sales.SalesYear,
        sales.SalesMonthNumber,
        sales.SalesYearMonth

    ORDER BY
        sales.SalesYear,
        sales.SalesMonthNumber;
END;
GO


/*=============================================================================
5. usp_GetStorePerformance

Purpose:
Return commercial performance for one store or all stores.

Parameters:
@StoreID optional
@StartDate optional
@EndDate optional
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetStorePerformance
    @StoreID        INT = NULL,
    @StartDate      DATE = NULL,
    @EndDate        DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50008, 'StartDate cannot be later than EndDate.', 1;
    END;


    IF @StoreID IS NOT NULL
       AND NOT EXISTS
       (
           SELECT 1
           FROM dbo.Stores AS store
           WHERE store.StoreID = @StoreID
       )
    BEGIN
        THROW 50009, 'StoreID does not exist.', 1;
    END;


    SELECT
        store.StoreID,
        store.StoreName,
        store.StoreType,

        emirate.EmirateName,

        store.StoreSizeSqM,

        COUNT(DISTINCT sales.OrderID)
            AS TotalOrders,

        COUNT(DISTINCT sales.CustomerID)
            AS TotalCustomers,

        COALESCE(SUM(sales.Quantity), 0)
            AS TotalUnitsSold,

        COALESCE(SUM(sales.NetSalesAmount), 0)
            AS TotalRevenue,

        COALESCE(SUM(sales.GrossProfitAmount), 0)
            AS TotalGrossProfit,

        CAST(
            COALESCE(SUM(sales.NetSalesAmount), 0)
            / NULLIF(COUNT(DISTINCT sales.OrderID), 0)
            AS DECIMAL(18,2)
        ) AS AverageOrderValue,

        CAST(
            100.0 * COALESCE(SUM(sales.GrossProfitAmount), 0)
            / NULLIF(COALESCE(SUM(sales.NetSalesAmount), 0), 0)
            AS DECIMAL(10,2)
        ) AS GrossMarginPct,

        CAST(
            COALESCE(SUM(sales.NetSalesAmount), 0)
            / NULLIF(store.StoreSizeSqM, 0)
            AS DECIMAL(18,2)
        ) AS RevenuePerSquareMeter,

        CAST(
            COALESCE(SUM(sales.GrossProfitAmount), 0)
            / NULLIF(store.StoreSizeSqM, 0)
            AS DECIMAL(18,2)
        ) AS GrossProfitPerSquareMeter

    FROM dbo.Stores AS store

    INNER JOIN dbo.Emirates AS emirate
        ON store.EmirateID = emirate.EmirateID

    LEFT JOIN dbo.vw_SalesDetail AS sales
        ON store.StoreID = sales.StoreID
       AND (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
       AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)

    WHERE
        (@StoreID IS NULL OR store.StoreID = @StoreID)

    GROUP BY
        store.StoreID,
        store.StoreName,
        store.StoreType,
        emirate.EmirateName,
        store.StoreSizeSqM

    ORDER BY TotalRevenue DESC;
END;
GO


/*=============================================================================
6. usp_GetInventoryRisk

Purpose:
Return latest inventory positions requiring attention.

Parameters:
@ProductID
@StoreID
@WarehouseID
@InventoryStatus

Possible InventoryStatus:
Out of Stock
Below Safety Stock
Reorder Required
Healthy
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetInventoryRisk
    @ProductID          INT             = NULL,
    @StoreID            INT             = NULL,
    @WarehouseID        SMALLINT        = NULL,
    @InventoryStatus    VARCHAR(30)     = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @StoreID IS NOT NULL
       AND @WarehouseID IS NOT NULL
    BEGIN
        THROW 50010,
        'StoreID and WarehouseID cannot both be supplied for one location filter.',
        1;
    END;


    IF @InventoryStatus IS NOT NULL
       AND @InventoryStatus NOT IN
       (
           'Out of Stock',
           'Below Safety Stock',
           'Reorder Required',
           'Healthy'
       )
    BEGIN
        THROW 50011, 'Invalid InventoryStatus.', 1;
    END;


    SELECT
        inventory.SnapshotDate,

        inventory.ProductID,
        inventory.SKU,
        inventory.ProductName,

        inventory.LocationType,
        inventory.StoreID,
        inventory.StoreName,
        inventory.WarehouseID,
        inventory.WarehouseName,
        inventory.LocationName,

        inventory.OnHandQuantity,
        inventory.ReservedQuantity,
        inventory.AvailableQuantity,

        inventory.UnitCost,

        inventory.OnHandInventoryValue,
        inventory.AvailableInventoryValue,

        inventory.ReorderPoint,
        inventory.SafetyStock,
        inventory.InventoryStatus

    FROM dbo.vw_CurrentInventoryStatus AS inventory

    WHERE
        (@ProductID IS NULL OR inventory.ProductID = @ProductID)
        AND (@StoreID IS NULL OR inventory.StoreID = @StoreID)
        AND (@WarehouseID IS NULL OR inventory.WarehouseID = @WarehouseID)

        AND
        (
            @InventoryStatus IS NULL
            OR inventory.InventoryStatus = @InventoryStatus
        )

    ORDER BY
        CASE inventory.InventoryStatus
            WHEN 'Out of Stock' THEN 1
            WHEN 'Below Safety Stock' THEN 2
            WHEN 'Reorder Required' THEN 3
            ELSE 4
        END,

        inventory.AvailableQuantity ASC,
        inventory.ProductID;
END;
GO


/*=============================================================================
7. usp_GetSupplierPerformance

Purpose:
Return supplier performance metrics.

Parameters:
@SupplierID optional
@SupplierTier optional
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetSupplierPerformance
    @SupplierID     INT         = NULL,
    @SupplierTier   VARCHAR(20) = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @SupplierID IS NOT NULL
       AND NOT EXISTS
       (
           SELECT 1
           FROM dbo.Suppliers AS supplier
           WHERE supplier.SupplierID = @SupplierID
       )
    BEGIN
        THROW 50012, 'SupplierID does not exist.', 1;
    END;


    IF @SupplierTier IS NOT NULL
       AND @SupplierTier NOT IN
       (
           'Strategic',
           'Preferred',
           'Standard'
       )
    BEGIN
        THROW 50013, 'Invalid SupplierTier.', 1;
    END;


    SELECT
        supplier.SupplierID,
        supplier.SupplierName,
        supplier.SupplierCountry,
        supplier.SupplierTier,
        supplier.StandardLeadTimeDays,
        supplier.IsActive,

        supplier.TotalPurchaseOrders,
        supplier.DistinctProductsOrdered,
        supplier.TotalOrderedQuantity,
        supplier.TotalProcurementSpend,
        supplier.TotalReceivedQuantity,
        supplier.TotalRejectedQuantity,

        supplier.AverageFirstReceiptLeadTimeDays,
        supplier.ReceiptRatePct,
        supplier.RejectionRatePct,
        supplier.OnTimeFirstReceiptRatePct

    FROM dbo.vw_SupplierPerformance AS supplier

    WHERE
        (@SupplierID IS NULL OR supplier.SupplierID = @SupplierID)
        AND
        (@SupplierTier IS NULL OR supplier.SupplierTier = @SupplierTier)

    ORDER BY
        supplier.TotalProcurementSpend DESC;
END;
GO


/*=============================================================================
8. usp_GetCampaignPerformance

Purpose:
Return campaign commercial and conversion performance.

Parameters:
@CampaignID
@MarketingChannel
@CampaignType
@IsExperiment
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetCampaignPerformance
    @CampaignID         INT             = NULL,
    @MarketingChannel   VARCHAR(50)     = NULL,
    @CampaignType       VARCHAR(50)     = NULL,
    @IsExperiment       BIT             = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @CampaignID IS NOT NULL
       AND NOT EXISTS
       (
           SELECT 1
           FROM dbo.MarketingCampaigns AS campaign
           WHERE campaign.CampaignID = @CampaignID
       )
    BEGIN
        THROW 50014, 'CampaignID does not exist.', 1;
    END;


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

        campaign.AssignedCustomers,
        campaign.ExposedCustomers,
        campaign.ConvertedCustomers,
        campaign.ConversionRatePct,

        campaign.AttributedOrders,
        campaign.AttributedCustomers,
        campaign.AttributedRevenue,
        campaign.AttributedGrossProfit,

        campaign.GrossProfitAfterMarketingCost,
        campaign.AttributedROMIPct

    FROM dbo.vw_CampaignPerformance AS campaign

    WHERE
        (@CampaignID IS NULL OR campaign.CampaignID = @CampaignID)

        AND
        (
            @MarketingChannel IS NULL
            OR campaign.MarketingChannel = @MarketingChannel
        )

        AND
        (
            @CampaignType IS NULL
            OR campaign.CampaignType = @CampaignType
        )

        AND
        (
            @IsExperiment IS NULL
            OR campaign.IsExperiment = @IsExperiment
        )

    ORDER BY
        campaign.AttributedRevenue DESC;
END;
GO


/*=============================================================================
9. usp_GetFulfillmentPerformance

Purpose:
Return shipment and delivery performance.

Parameters:
@StartDate
@EndDate
@CarrierID
@EmirateID
@DeliveryStatus
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetFulfillmentPerformance
    @StartDate          DATE            = NULL,
    @EndDate            DATE            = NULL,
    @CarrierID          SMALLINT        = NULL,
    @EmirateID          TINYINT         = NULL,
    @DeliveryStatus     VARCHAR(30)     = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50015, 'StartDate cannot be later than EndDate.', 1;
    END;


    IF @DeliveryStatus IS NOT NULL
       AND @DeliveryStatus NOT IN
       (
           'On Time',
           'Late',
           'Not Delivered'
       )
    BEGIN
        THROW 50016, 'Invalid DeliveryStatus.', 1;
    END;


    SELECT
        fulfillment.ShipmentID,
        fulfillment.OrderID,
        fulfillment.OrderNumber,
        fulfillment.CustomerID,

        fulfillment.BillingEmirateID,
        fulfillment.BillingEmirateName,

        fulfillment.CarrierID,
        fulfillment.CarrierName,

        fulfillment.ShippedDateTime,
        fulfillment.PromisedDeliveryDate,
        fulfillment.DeliveredDateTime,

        fulfillment.DeliveryTimeDays,
        fulfillment.IsDeliveredOnTime,

        fulfillment.ShippingFee,
        fulfillment.ShipmentStatus,
        fulfillment.DeliveryAttemptCount,

        fulfillment.DeliveryPerformanceStatus

    FROM dbo.vw_FulfillmentPerformance AS fulfillment

    WHERE
        (
            @StartDate IS NULL
            OR CAST(fulfillment.ShippedDateTime AS DATE) >= @StartDate
        )

        AND
        (
            @EndDate IS NULL
            OR CAST(fulfillment.ShippedDateTime AS DATE) <= @EndDate
        )

        AND
        (
            @CarrierID IS NULL
            OR fulfillment.CarrierID = @CarrierID
        )

        AND
        (
            @EmirateID IS NULL
            OR fulfillment.BillingEmirateID = @EmirateID
        )

        AND
        (
            @DeliveryStatus IS NULL
            OR fulfillment.DeliveryPerformanceStatus = @DeliveryStatus
        )

    ORDER BY
        fulfillment.ShippedDateTime DESC,
        fulfillment.ShipmentID DESC;
END;
GO


/*=============================================================================
10. usp_GetReturnAnalysis

Purpose:
Analyze returns using safely pre-aggregated return data.

Parameters:
@StartDate
@EndDate
@ProductID
@CategoryID
@ChannelID
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetReturnAnalysis
    @StartDate      DATE        = NULL,
    @EndDate        DATE        = NULL,
    @ProductID      INT         = NULL,
    @CategoryID     INT         = NULL,
    @ChannelID      TINYINT     = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50017, 'StartDate cannot be later than EndDate.', 1;
    END;


    SELECT
        returnAnalysis.ProductID,
        returnAnalysis.SKU,
        returnAnalysis.ProductName,
        returnAnalysis.BrandName,
        returnAnalysis.CategoryName,

        COUNT(DISTINCT returnAnalysis.OrderItemID)
            AS ReturnedOrderItems,

        SUM(returnAnalysis.SoldQuantity)
            AS SoldQuantityOnReturnedLines,

        SUM(returnAnalysis.TotalReturnedQuantity)
            AS TotalReturnedQuantity,

        SUM(returnAnalysis.OriginalNetSales)
            AS OriginalNetSalesOnReturnedLines,

        SUM(returnAnalysis.TotalRefundAmount)
            AS TotalRefundAmount,

        SUM(returnAnalysis.RevenueAfterReturns)
            AS RevenueAfterReturnsOnReturnedLines,

        CAST(
            100.0 * SUM(returnAnalysis.TotalReturnedQuantity)
            / NULLIF(SUM(returnAnalysis.SoldQuantity), 0)
            AS DECIMAL(10,2)
        ) AS ReturnedLineUnitReturnRatePct

    FROM dbo.vw_ReturnAnalysis AS returnAnalysis

    INNER JOIN dbo.Products AS product
        ON returnAnalysis.ProductID = product.ProductID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    WHERE
        (
            @StartDate IS NULL
            OR returnAnalysis.FirstReturnDate >= @StartDate
        )

        AND
        (
            @EndDate IS NULL
            OR returnAnalysis.FirstReturnDate <= @EndDate
        )

        AND
        (
            @ProductID IS NULL
            OR returnAnalysis.ProductID = @ProductID
        )

        AND
        (
            @CategoryID IS NULL
            OR subcategory.CategoryID = @CategoryID
        )

        AND
        (
            @ChannelID IS NULL
            OR returnAnalysis.ChannelID = @ChannelID
        )

    GROUP BY
        returnAnalysis.ProductID,
        returnAnalysis.SKU,
        returnAnalysis.ProductName,
        returnAnalysis.BrandName,
        returnAnalysis.CategoryName

    ORDER BY
        TotalRefundAmount DESC;
END;
GO


/*=============================================================================
11. usp_GetTopProducts

Purpose:
Return configurable top-N product performance.

Parameters:
@TopN
@StartDate
@EndDate
@CategoryID
@BrandID
@RankBy

RankBy:
Revenue
Profit
Units
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetTopProducts
    @TopN          INT          = 20,
    @StartDate     DATE         = NULL,
    @EndDate       DATE         = NULL,
    @CategoryID    INT          = NULL,
    @BrandID       INT          = NULL,
    @RankBy        VARCHAR(20)  = 'Revenue'
AS
BEGIN
    SET NOCOUNT ON;


    IF @TopN IS NULL
       OR @TopN <= 0
       OR @TopN > 1000
    BEGIN
        THROW 50018, 'TopN must be between 1 and 1000.', 1;
    END;


    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50019, 'StartDate cannot be later than EndDate.', 1;
    END;


    IF @RankBy NOT IN
    (
        'Revenue',
        'Profit',
        'Units'
    )
    BEGIN
        THROW 50020, 'RankBy must be Revenue, Profit or Units.', 1;
    END;


    WITH ProductPerformance AS
    (
        SELECT
            sales.ProductID,
            sales.SKU,
            sales.ProductName,

            sales.BrandID,
            sales.BrandName,

            sales.CategoryID,
            sales.CategoryName,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            (@StartDate IS NULL OR sales.OrderDate >= @StartDate)
            AND (@EndDate IS NULL OR sales.OrderDate <= @EndDate)
            AND (@CategoryID IS NULL OR sales.CategoryID = @CategoryID)
            AND (@BrandID IS NULL OR sales.BrandID = @BrandID)

        GROUP BY
            sales.ProductID,
            sales.SKU,
            sales.ProductName,
            sales.BrandID,
            sales.BrandName,
            sales.CategoryID,
            sales.CategoryName
    ),
    RankedProducts AS
    (
        SELECT
            ProductID,
            SKU,
            ProductName,
            BrandID,
            BrandName,
            CategoryID,
            CategoryName,

            TotalUnitsSold,
            TotalRevenue,
            TotalGrossProfit,

            CAST(
                100.0 * TotalGrossProfit
                / NULLIF(TotalRevenue, 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            ROW_NUMBER() OVER
            (
                ORDER BY
                    CASE
                        WHEN @RankBy = 'Revenue'
                            THEN TotalRevenue

                        WHEN @RankBy = 'Profit'
                            THEN TotalGrossProfit

                        WHEN @RankBy = 'Units'
                            THEN CAST(TotalUnitsSold AS DECIMAL(38,4))
                    END DESC,

                    ProductID
            ) AS PerformanceRank

        FROM ProductPerformance
    )
    SELECT
        PerformanceRank,

        ProductID,
        SKU,
        ProductName,

        BrandID,
        BrandName,

        CategoryID,
        CategoryName,

        TotalUnitsSold,
        TotalRevenue,
        TotalGrossProfit,
        GrossMarginPct

    FROM RankedProducts

    WHERE PerformanceRank <= @TopN

    ORDER BY PerformanceRank;
END;
GO


/*=============================================================================
12. usp_GetCustomerInactivity

Purpose:
Return customers whose last completed purchase exceeds an inactivity threshold.

Parameters:
@InactiveDays
@MinimumLifetimeRevenue
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetCustomerInactivity
    @InactiveDays               INT             = 90,
    @MinimumLifetimeRevenue     DECIMAL(18,2)   = 0
AS
BEGIN
    SET NOCOUNT ON;


    IF @InactiveDays IS NULL
       OR @InactiveDays < 0
    BEGIN
        THROW 50021, 'InactiveDays must be zero or greater.', 1;
    END;


    IF @MinimumLifetimeRevenue IS NULL
       OR @MinimumLifetimeRevenue < 0
    BEGIN
        THROW 50022, 'MinimumLifetimeRevenue cannot be negative.', 1;
    END;


    DECLARE @AnalysisDate DATE;

    SELECT
        @AnalysisDate =
            DATEADD(
                DAY,
                1,
                MAX(CAST(ord.OrderDateTime AS DATE))
            )
    FROM dbo.Orders AS ord
    WHERE ord.OrderStatus = 'Completed';


    SELECT
        customer.CustomerID,
        customer.CustomerNumber,

        CONCAT(
            customer.FirstName,
            ' ',
            customer.LastName
        ) AS CustomerName,

        customer.AcquisitionChannel,
        customer.IsLoyaltyMember,

        summary.FirstPurchaseDate,
        summary.LastPurchaseDate,

        DATEDIFF(
            DAY,
            summary.LastPurchaseDate,
            @AnalysisDate
        ) AS DaysSinceLastPurchase,

        summary.TotalCompletedOrders,
        summary.LifetimeRevenue,
        summary.LifetimeGrossProfit,

        CASE
            WHEN DATEDIFF(
                DAY,
                summary.LastPurchaseDate,
                @AnalysisDate
            ) > 180
                THEN 'Critical'

            WHEN DATEDIFF(
                DAY,
                summary.LastPurchaseDate,
                @AnalysisDate
            ) > 90
                THEN 'High'

            ELSE 'Monitor'
        END AS InactivityPriority

    FROM dbo.vw_CustomerSummary AS summary

    INNER JOIN dbo.Customers AS customer
        ON summary.CustomerID = customer.CustomerID

    WHERE
        DATEDIFF(
            DAY,
            summary.LastPurchaseDate,
            @AnalysisDate
        ) >= @InactiveDays

        AND summary.LifetimeRevenue >= @MinimumLifetimeRevenue

    ORDER BY
        summary.LifetimeRevenue DESC,
        DaysSinceLastPurchase DESC;
END;
GO


/*=============================================================================
13. usp_GetProcurementPerformance

Purpose:
Return Purchase Order Item performance with optional procurement filters.
=============================================================================*/

CREATE OR ALTER PROCEDURE dbo.usp_GetProcurementPerformance
    @StartDate      DATE        = NULL,
    @EndDate        DATE        = NULL,
    @SupplierID     INT         = NULL,
    @WarehouseID    SMALLINT    = NULL,
    @ProductID      INT         = NULL
AS
BEGIN
    SET NOCOUNT ON;


    IF @StartDate IS NOT NULL
       AND @EndDate IS NOT NULL
       AND @StartDate > @EndDate
    BEGIN
        THROW 50023, 'StartDate cannot be later than EndDate.', 1;
    END;


    SELECT
        procurement.PurchaseOrderID,
        procurement.PurchaseOrderNumber,
        procurement.PurchaseOrderItemID,

        procurement.SupplierID,
        procurement.SupplierName,
        procurement.SupplierTier,

        procurement.WarehouseID,
        procurement.WarehouseName,

        procurement.ProductID,
        procurement.SKU,
        procurement.ProductName,

        procurement.OrderDate,
        procurement.ExpectedDeliveryDate,
        procurement.PurchaseOrderStatus,

        procurement.OrderedQuantity,
        procurement.UnitPurchaseCost,
        procurement.OrderedAmount,

        procurement.TotalReceivedQuantity,
        procurement.TotalRejectedQuantity,
        procurement.OutstandingQuantity,

        procurement.FirstReceiptDate,
        procurement.FinalReceiptDate,

        procurement.FirstReceiptLeadTimeDays,
        procurement.FinalReceiptLeadTimeDays,

        procurement.FirstReceiptDeliveryStatus,
        procurement.ReceiptRatePct,
        procurement.RejectionRatePct

    FROM dbo.vw_PurchaseOrderPerformance AS procurement

    WHERE
        (@StartDate IS NULL OR procurement.OrderDate >= @StartDate)
        AND (@EndDate IS NULL OR procurement.OrderDate <= @EndDate)
        AND (@SupplierID IS NULL OR procurement.SupplierID = @SupplierID)
        AND (@WarehouseID IS NULL OR procurement.WarehouseID = @WarehouseID)
        AND (@ProductID IS NULL OR procurement.ProductID = @ProductID)

    ORDER BY
        procurement.OrderDate DESC,
        procurement.PurchaseOrderID DESC;
END;
GO


/*=============================================================================
14. PROCEDURE VERIFICATION
=============================================================================*/

SELECT
    schemaInfo.name AS SchemaName,
    procedureInfo.name AS ProcedureName,
    procedureInfo.create_date AS CreateDate,
    procedureInfo.modify_date AS ModifyDate

FROM sys.procedures AS procedureInfo

INNER JOIN sys.schemas AS schemaInfo
    ON procedureInfo.schema_id = schemaInfo.schema_id

WHERE
    schemaInfo.name = 'dbo'

    AND procedureInfo.name IN
    (
        'usp_GetSalesPerformance',
        'usp_GetSalesTrend',
        'usp_GetCustomerProfile',
        'usp_GetProductPerformance',
        'usp_GetStorePerformance',
        'usp_GetInventoryRisk',
        'usp_GetSupplierPerformance',
        'usp_GetCampaignPerformance',
        'usp_GetFulfillmentPerformance',
        'usp_GetReturnAnalysis',
        'usp_GetTopProducts',
        'usp_GetCustomerInactivity',
        'usp_GetProcurementPerformance'
    )

ORDER BY ProcedureName;
GO


/*=============================================================================
15. EXAMPLE EXECUTIONS

These examples are commented out intentionally.
Uncomment individually when testing.
=============================================================================*/

/*

-- Company sales
EXEC dbo.usp_GetSalesPerformance;


-- Sales for 2025
EXEC dbo.usp_GetSalesPerformance
    @StartDate = '2025-01-01',
    @EndDate   = '2025-12-31';


-- Sales by channel
EXEC dbo.usp_GetSalesPerformance
    @ChannelID = 1;


-- Monthly trend
EXEC dbo.usp_GetSalesTrend
    @StartDate = '2025-01-01',
    @EndDate   = '2025-12-31';


-- Customer profile
EXEC dbo.usp_GetCustomerProfile
    @CustomerID = 1001;


-- Product performance
EXEC dbo.usp_GetProductPerformance
    @ProductID = 100;


-- Store performance
EXEC dbo.usp_GetStorePerformance
    @StoreID = 1;


-- All inventory risks
EXEC dbo.usp_GetInventoryRisk;


-- Only out-of-stock inventory
EXEC dbo.usp_GetInventoryRisk
    @InventoryStatus = 'Out of Stock';


-- Supplier performance
EXEC dbo.usp_GetSupplierPerformance
    @SupplierTier = 'Strategic';


-- Campaign performance
EXEC dbo.usp_GetCampaignPerformance
    @IsExperiment = 1;


-- Late deliveries
EXEC dbo.usp_GetFulfillmentPerformance
    @DeliveryStatus = 'Late';


-- Returns
EXEC dbo.usp_GetReturnAnalysis;


-- Top 10 products by revenue
EXEC dbo.usp_GetTopProducts
    @TopN = 10,
    @RankBy = 'Revenue';


-- Top 10 products by gross profit
EXEC dbo.usp_GetTopProducts
    @TopN = 10,
    @RankBy = 'Profit';


-- High-value inactive customers
EXEC dbo.usp_GetCustomerInactivity
    @InactiveDays = 90,
    @MinimumLifetimeRevenue = 5000;


-- Procurement
EXEC dbo.usp_GetProcurementPerformance
    @SupplierID = 1;

*/
GO


/*=============================================================================
END OF SCRIPT

14_stored_procedures.sql

Procedures Created
------------------
01. dbo.usp_GetSalesPerformance
02. dbo.usp_GetSalesTrend
03. dbo.usp_GetCustomerProfile
04. dbo.usp_GetProductPerformance
05. dbo.usp_GetStorePerformance
06. dbo.usp_GetInventoryRisk
07. dbo.usp_GetSupplierPerformance
08. dbo.usp_GetCampaignPerformance
09. dbo.usp_GetFulfillmentPerformance
10. dbo.usp_GetReturnAnalysis
11. dbo.usp_GetTopProducts
12. dbo.usp_GetCustomerInactivity
13. dbo.usp_GetProcurementPerformance

Features Demonstrated
---------------------
- CREATE OR ALTER PROCEDURE
- Required parameters
- Optional parameters
- Date range filters
- Multi-dimensional filters
- Parameter validation
- THROW
- SET NOCOUNT ON
- Multiple result sets
- CTEs
- LAG
- ROW_NUMBER
- CASE-driven ranking
- Trusted analytical views
- BI / Streamlit-ready outputs

Next Script:
15_reconciliation.sql
=============================================================================*/