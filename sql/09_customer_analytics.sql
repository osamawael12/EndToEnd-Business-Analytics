/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 09_customer_analytics.sql
Purpose      : Customer Value, Behavior, Inactivity, Returns and Pareto Analysis
Schema       : dbo

Business Rules
--------------
1. Commercial purchase metrics include Completed orders only.
2. Revenue = OrderItems.NetSalesAmount before returns.
3. Gross Profit = OrderItems.GrossProfitAmount before returns.
4. Cancelled orders are excluded from customer commercial metrics.
5. Returns are aggregated separately before joining to sales.
6. Analysis Date = one day after the latest completed order date.
7. Loyalty comparisons represent association, not causation.
8. Historical transaction values are used instead of current prices/costs.
9. Raw numeric values are retained for downstream analysis.
10. K / M / B and % display columns are added where useful.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. CUSTOMER 360 SUMMARY

Business Question:
What is the commercial profile of every purchasing customer?

Grain:
One row per purchasing customer.
=============================================================================*/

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


WITH OrderSummary AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate,

        SUM(item.Quantity) AS OrderUnits,
        SUM(item.GrossSalesAmount) AS OrderGrossSales,
        SUM(item.DiscountAmount) AS OrderDiscountAmount,
        SUM(item.NetSalesAmount) AS OrderRevenue,
        SUM(item.COGSAmount) AS OrderCOGS,
        SUM(item.GrossProfitAmount) AS OrderGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE)
),
CustomerMetrics AS
(
    SELECT
        orderSummary.CustomerID,

        MIN(orderSummary.OrderDate) AS FirstPurchaseDate,
        MAX(orderSummary.OrderDate) AS LastPurchaseDate,

        COUNT(*) AS TotalCompletedOrders,
        SUM(orderSummary.OrderUnits) AS TotalUnitsPurchased,
        SUM(orderSummary.OrderGrossSales) AS TotalGrossSales,
        SUM(orderSummary.OrderDiscountAmount) AS TotalDiscountAmount,
        SUM(orderSummary.OrderRevenue) AS LifetimeRevenue,
        SUM(orderSummary.OrderCOGS) AS LifetimeCOGS,
        SUM(orderSummary.OrderGrossProfit) AS LifetimeGrossProfit

    FROM OrderSummary AS orderSummary

    GROUP BY orderSummary.CustomerID
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    customer.JoinDate,
    customer.AcquisitionChannel,
    customer.PreferredLanguage,
    customer.IsLoyaltyMember,
    customer.LoyaltyJoinDate,
    customer.IsActive,

    metrics.FirstPurchaseDate,
    metrics.LastPurchaseDate,

    @AnalysisDate AS AnalysisDate,

    DATEDIFF(
        DAY,
        metrics.LastPurchaseDate,
        @AnalysisDate
    ) AS DaysSinceLastPurchase,

    DATEDIFF(
        DAY,
        metrics.FirstPurchaseDate,
        @AnalysisDate
    ) AS PurchaseTenureDays,

    metrics.TotalCompletedOrders,
    metrics.TotalUnitsPurchased,
    metrics.TotalGrossSales,
    metrics.TotalDiscountAmount,
    metrics.LifetimeRevenue,
    metrics.LifetimeCOGS,
    metrics.LifetimeGrossProfit,

    CAST(
        metrics.LifetimeRevenue
        / NULLIF(metrics.TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        metrics.TotalUnitsPurchased * 1.0
        / NULLIF(metrics.TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageUnitsPerOrder,

    CAST(
        100.0 * metrics.TotalDiscountAmount
        / NULLIF(metrics.TotalGrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 * metrics.TotalDiscountAmount
            / NULLIF(metrics.TotalGrossSales, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS EffectiveDiscountRateDisplay,

    CAST(
        100.0 * metrics.LifetimeGrossProfit
        / NULLIF(metrics.LifetimeRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * metrics.LifetimeGrossProfit
            / NULLIF(metrics.LifetimeRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay,

    CASE
        WHEN ABS(metrics.LifetimeRevenue) >= 1000000000
            THEN CONCAT(
                CAST(
                    metrics.LifetimeRevenue / 1000000000.0
                    AS DECIMAL(10,2)
                ),
                'B'
            )

        WHEN ABS(metrics.LifetimeRevenue) >= 1000000
            THEN CONCAT(
                CAST(
                    metrics.LifetimeRevenue / 1000000.0
                    AS DECIMAL(10,2)
                ),
                'M'
            )

        WHEN ABS(metrics.LifetimeRevenue) >= 1000
            THEN CONCAT(
                CAST(
                    metrics.LifetimeRevenue / 1000.0
                    AS DECIMAL(10,2)
                ),
                'K'
            )

        ELSE CAST(
            CAST(metrics.LifetimeRevenue AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS LifetimeRevenueDisplay

FROM CustomerMetrics AS metrics

INNER JOIN dbo.Customers AS customer
    ON metrics.CustomerID = customer.CustomerID

ORDER BY
    metrics.LifetimeRevenue DESC;
GO


/*=============================================================================
2. CUSTOMER FIRST PURCHASE PROFILE

Business Question:
What did each customer's first completed purchase look like?

Grain:
One row per purchasing customer.
=============================================================================*/

WITH CompletedOrderValue AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        ord.OrderNumber,
        ord.OrderDateTime,
        ord.ChannelID,
        ord.StoreID,
        ord.BillingEmirateID,

        SUM(item.Quantity) AS OrderUnits,
        SUM(item.NetSalesAmount) AS OrderRevenue,
        SUM(item.GrossProfitAmount) AS OrderGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CustomerID,
        ord.OrderNumber,
        ord.OrderDateTime,
        ord.ChannelID,
        ord.StoreID,
        ord.BillingEmirateID
),
RankedOrders AS
(
    SELECT
        orderValue.OrderID,
        orderValue.CustomerID,
        orderValue.OrderNumber,
        orderValue.OrderDateTime,
        orderValue.ChannelID,
        orderValue.StoreID,
        orderValue.BillingEmirateID,
        orderValue.OrderUnits,
        orderValue.OrderRevenue,
        orderValue.OrderGrossProfit,

        ROW_NUMBER() OVER
        (
            PARTITION BY orderValue.CustomerID
            ORDER BY
                orderValue.OrderDateTime,
                orderValue.OrderID
        ) AS PurchaseSequence

    FROM CompletedOrderValue AS orderValue
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    rankedOrder.OrderID AS FirstOrderID,
    rankedOrder.OrderNumber AS FirstOrderNumber,

    rankedOrder.OrderDateTime
        AS FirstPurchaseDateTime,

    channel.ChannelName
        AS FirstPurchaseChannel,

    COALESCE(
        store.StoreName,
        'No Physical Store'
    ) AS FirstPurchaseStore,

    emirate.EmirateName
        AS FirstPurchaseBillingEmirate,

    rankedOrder.OrderUnits
        AS FirstPurchaseUnits,

    rankedOrder.OrderRevenue
        AS FirstPurchaseRevenue,

    rankedOrder.OrderGrossProfit
        AS FirstPurchaseGrossProfit

FROM RankedOrders AS rankedOrder

INNER JOIN dbo.Customers AS customer
    ON rankedOrder.CustomerID = customer.CustomerID

INNER JOIN dbo.SalesChannels AS channel
    ON rankedOrder.ChannelID = channel.ChannelID

LEFT JOIN dbo.Stores AS store
    ON rankedOrder.StoreID = store.StoreID

INNER JOIN dbo.Emirates AS emirate
    ON rankedOrder.BillingEmirateID = emirate.EmirateID

WHERE rankedOrder.PurchaseSequence = 1

ORDER BY
    rankedOrder.OrderDateTime,
    customer.CustomerID;
GO


/*=============================================================================
3. FIRST-TO-SECOND PURCHASE ANALYSIS

Business Question:
How long does it take customers to make their second completed purchase?

Grain:
One row per customer with at least two completed orders.
=============================================================================*/

WITH RankedOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderID,
        ord.OrderDateTime,

        ROW_NUMBER() OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY
                ord.OrderDateTime,
                ord.OrderID
        ) AS PurchaseSequence

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
FirstSecondPurchase AS
(
    SELECT
        CustomerID,

        MAX(
            CASE
                WHEN PurchaseSequence = 1
                    THEN OrderDateTime
            END
        ) AS FirstPurchaseDateTime,

        MAX(
            CASE
                WHEN PurchaseSequence = 2
                    THEN OrderDateTime
            END
        ) AS SecondPurchaseDateTime

    FROM RankedOrders

    WHERE PurchaseSequence <= 2

    GROUP BY CustomerID
)
SELECT
    CustomerID,
    FirstPurchaseDateTime,
    SecondPurchaseDateTime,

    DATEDIFF(
        DAY,
        FirstPurchaseDateTime,
        SecondPurchaseDateTime
    ) AS DaysToSecondPurchase

FROM FirstSecondPurchase

WHERE SecondPurchaseDateTime IS NOT NULL

ORDER BY
    DaysToSecondPurchase,
    CustomerID;
GO


/*=============================================================================
4. TIME TO SECOND PURCHASE SUMMARY
=============================================================================*/

WITH RankedOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderID,
        ord.OrderDateTime,

        ROW_NUMBER() OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY
                ord.OrderDateTime,
                ord.OrderID
        ) AS PurchaseSequence

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
FirstSecondPurchase AS
(
    SELECT
        CustomerID,

        MAX(
            CASE WHEN PurchaseSequence = 1
                 THEN OrderDateTime
            END
        ) AS FirstPurchaseDateTime,

        MAX(
            CASE WHEN PurchaseSequence = 2
                 THEN OrderDateTime
            END
        ) AS SecondPurchaseDateTime

    FROM RankedOrders

    WHERE PurchaseSequence <= 2

    GROUP BY CustomerID
),
RepeatTiming AS
(
    SELECT
        CustomerID,

        DATEDIFF(
            DAY,
            FirstPurchaseDateTime,
            SecondPurchaseDateTime
        ) AS DaysToSecondPurchase

    FROM FirstSecondPurchase

    WHERE SecondPurchaseDateTime IS NOT NULL
)
SELECT
    COUNT(*) AS CustomersWithSecondPurchase,

    CAST(
        AVG(DaysToSecondPurchase * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageDaysToSecondPurchase,

    MIN(DaysToSecondPurchase)
        AS MinimumDaysToSecondPurchase,

    MAX(DaysToSecondPurchase)
        AS MaximumDaysToSecondPurchase

FROM RepeatTiming;
GO


/*=============================================================================
5. REPEAT PURCHASE DISTRIBUTION

Business Question:
How many customers have 1, 2, 3-5 or 6+ completed orders?
=============================================================================*/

WITH CustomerOrderFrequency AS
(
    SELECT
        ord.CustomerID,
        COUNT(*) AS TotalCompletedOrders

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
FrequencyBands AS
(
    SELECT
        CustomerID,
        TotalCompletedOrders,

        CASE
            WHEN TotalCompletedOrders = 1
                THEN '1 Order'

            WHEN TotalCompletedOrders = 2
                THEN '2 Orders'

            WHEN TotalCompletedOrders BETWEEN 3 AND 5
                THEN '3-5 Orders'

            ELSE '6+ Orders'
        END AS PurchaseFrequencyBand,

        CASE
            WHEN TotalCompletedOrders = 1 THEN 1
            WHEN TotalCompletedOrders = 2 THEN 2
            WHEN TotalCompletedOrders BETWEEN 3 AND 5 THEN 3
            ELSE 4
        END AS FrequencyBandSort

    FROM CustomerOrderFrequency
)
SELECT
    PurchaseFrequencyBand,
    COUNT(*) AS TotalCustomers,

    CAST(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0)
        AS DECIMAL(10,2)
    ) AS CustomerSharePct,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay

FROM FrequencyBands

GROUP BY
    PurchaseFrequencyBand,
    FrequencyBandSort

ORDER BY FrequencyBandSort;
GO


/*=============================================================================
6. ONE-TIME VS REPEAT CUSTOMER VALUE
=============================================================================*/

WITH CustomerValue AS
(
    SELECT
        ord.CustomerID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.Quantity)
            AS TotalUnitsPurchased,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerTypeSummary AS
(
    SELECT
        CASE
            WHEN TotalCompletedOrders = 1
                THEN 'One-Time Customer'
            ELSE 'Repeat Customer'
        END AS CustomerType,

        COUNT(*) AS TotalCustomers,
        SUM(TotalCompletedOrders) AS TotalOrders,
        SUM(TotalUnitsPurchased) AS TotalUnitsPurchased,
        SUM(LifetimeRevenue) AS TotalRevenue,
        SUM(LifetimeGrossProfit) AS TotalGrossProfit

    FROM CustomerValue

    GROUP BY
        CASE
            WHEN TotalCompletedOrders = 1
                THEN 'One-Time Customer'
            ELSE 'Repeat Customer'
        END
)
SELECT
    CustomerType,
    TotalCustomers,
    TotalOrders,
    TotalUnitsPurchased,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue
        / NULLIF(TotalCustomers, 0)
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer,

    CAST(
        TotalOrders * 1.0
        / NULLIF(TotalCustomers, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    CAST(
        TotalRevenue
        / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CONCAT(
        CAST(
            100.0 * TotalCustomers
            / NULLIF(SUM(TotalCustomers) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueShareDisplay

FROM CustomerTypeSummary

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
7. CUSTOMER PURCHASE INTERVALS

Technique:
LAG()

Grain:
One row per completed purchase after the customer's first purchase.
=============================================================================*/

WITH CustomerOrders AS
(
    SELECT
        ord.CustomerID,
        ord.OrderID,
        ord.OrderNumber,
        ord.OrderDateTime,

        LAG(ord.OrderDateTime) OVER
        (
            PARTITION BY ord.CustomerID
            ORDER BY
                ord.OrderDateTime,
                ord.OrderID
        ) AS PreviousPurchaseDateTime

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    CustomerID,
    OrderID,
    OrderNumber,
    PreviousPurchaseDateTime,
    OrderDateTime AS CurrentPurchaseDateTime,

    DATEDIFF(
        DAY,
        PreviousPurchaseDateTime,
        OrderDateTime
    ) AS DaysSincePreviousPurchase

FROM CustomerOrders

WHERE PreviousPurchaseDateTime IS NOT NULL

ORDER BY
    CustomerID,
    CurrentPurchaseDateTime;
GO


/*=============================================================================
8. CUSTOMER INACTIVITY CLASSIFICATION

Thresholds:
0-30   = Recently Active
31-60  = Active
61-90  = Cooling
91-180 = At Risk
181+   = Inactive
=============================================================================*/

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


WITH CustomerActivity AS
(
    SELECT
        ord.CustomerID,

        MIN(CAST(ord.OrderDateTime AS DATE))
            AS FirstPurchaseDate,

        MAX(CAST(ord.OrderDateTime AS DATE))
            AS LastPurchaseDate,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerInactivity AS
(
    SELECT
        CustomerID,
        FirstPurchaseDate,
        LastPurchaseDate,
        TotalCompletedOrders,
        LifetimeRevenue,
        LifetimeGrossProfit,

        DATEDIFF(
            DAY,
            LastPurchaseDate,
            @AnalysisDate
        ) AS DaysSinceLastPurchase

    FROM CustomerActivity
)
SELECT
    customer.CustomerID,
    customer.CustomerNumber,

    CONCAT(
        customer.FirstName,
        ' ',
        customer.LastName
    ) AS CustomerName,

    inactivity.FirstPurchaseDate,
    inactivity.LastPurchaseDate,

    @AnalysisDate AS AnalysisDate,

    inactivity.DaysSinceLastPurchase,
    inactivity.TotalCompletedOrders,
    inactivity.LifetimeRevenue,
    inactivity.LifetimeGrossProfit,

    CASE
        WHEN inactivity.DaysSinceLastPurchase <= 30
            THEN 'Recently Active'

        WHEN inactivity.DaysSinceLastPurchase <= 60
            THEN 'Active'

        WHEN inactivity.DaysSinceLastPurchase <= 90
            THEN 'Cooling'

        WHEN inactivity.DaysSinceLastPurchase <= 180
            THEN 'At Risk'

        ELSE 'Inactive'
    END AS CustomerActivityStatus

FROM CustomerInactivity AS inactivity

INNER JOIN dbo.Customers AS customer
    ON inactivity.CustomerID = customer.CustomerID

ORDER BY
    inactivity.DaysSinceLastPurchase DESC,
    inactivity.LifetimeRevenue DESC;
GO


/*=============================================================================
9. INACTIVITY SEGMENT SUMMARY
=============================================================================*/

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


WITH CustomerMetrics AS
(
    SELECT
        ord.CustomerID,

        DATEDIFF(
            DAY,
            MAX(CAST(ord.OrderDateTime AS DATE)),
            @AnalysisDate
        ) AS DaysSinceLastPurchase,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
ActivityClassification AS
(
    SELECT
        CustomerID,
        TotalCompletedOrders,
        LifetimeRevenue,

        CASE
            WHEN DaysSinceLastPurchase <= 30
                THEN 'Recently Active'

            WHEN DaysSinceLastPurchase <= 60
                THEN 'Active'

            WHEN DaysSinceLastPurchase <= 90
                THEN 'Cooling'

            WHEN DaysSinceLastPurchase <= 180
                THEN 'At Risk'

            ELSE 'Inactive'
        END AS CustomerActivityStatus

    FROM CustomerMetrics
)
SELECT
    CustomerActivityStatus,

    COUNT(*) AS TotalCustomers,

    SUM(TotalCompletedOrders)
        AS TotalHistoricalOrders,

    SUM(LifetimeRevenue)
        AS TotalHistoricalRevenue,

    CAST(
        AVG(TotalCompletedOrders * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    CAST(
        AVG(LifetimeRevenue)
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay,

    CONCAT(
        CAST(
            100.0 * SUM(LifetimeRevenue)
            / NULLIF(SUM(SUM(LifetimeRevenue)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS HistoricalRevenueShareDisplay

FROM ActivityClassification

GROUP BY CustomerActivityStatus

ORDER BY TotalHistoricalRevenue DESC;
GO


/*=============================================================================
10. CUSTOMER CHANNEL MIX

Grain:
One row per Customer + Sales Channel.
=============================================================================*/

WITH CustomerChannelPerformance AS
(
    SELECT
        ord.CustomerID,

        channel.ChannelID,
        channel.ChannelName,

        COUNT(DISTINCT ord.OrderID)
            AS ChannelOrders,

        SUM(item.NetSalesAmount)
            AS ChannelRevenue,

        SUM(item.GrossProfitAmount)
            AS ChannelGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.SalesChannels AS channel
        ON ord.ChannelID = channel.ChannelID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.CustomerID,
        channel.ChannelID,
        channel.ChannelName
)
SELECT
    CustomerID,
    ChannelID,
    ChannelName,
    ChannelOrders,
    ChannelRevenue,
    ChannelGrossProfit,

    CAST(
        100.0 * ChannelOrders
        / NULLIF(
            SUM(ChannelOrders) OVER
            (
                PARTITION BY CustomerID
            ),
            0
        )
        AS DECIMAL(10,2)
    ) AS CustomerOrderMixPct,

    CAST(
        100.0 * ChannelRevenue
        / NULLIF(
            SUM(ChannelRevenue) OVER
            (
                PARTITION BY CustomerID
            ),
            0
        )
        AS DECIMAL(10,2)
    ) AS CustomerRevenueMixPct,

    CONCAT(
        CAST(
            100.0 * ChannelRevenue
            / NULLIF(
                SUM(ChannelRevenue) OVER
                (
                    PARTITION BY CustomerID
                ),
                0
            )
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerRevenueMixDisplay

FROM CustomerChannelPerformance

ORDER BY
    CustomerID,
    ChannelRevenue DESC;
GO


/*=============================================================================
11. CUSTOMER PRODUCT AND CATEGORY DIVERSITY
=============================================================================*/

SELECT
    ord.CustomerID,

    COUNT(DISTINCT department.DepartmentID)
        AS DistinctDepartmentsPurchased,

    COUNT(DISTINCT category.CategoryID)
        AS DistinctCategoriesPurchased,

    COUNT(DISTINCT subcategory.SubcategoryID)
        AS DistinctSubcategoriesPurchased,

    COUNT(DISTINCT brand.BrandID)
        AS DistinctBrandsPurchased,

    COUNT(DISTINCT product.ProductID)
        AS DistinctProductsPurchased,

    SUM(item.NetSalesAmount)
        AS LifetimeRevenue

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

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

WHERE ord.OrderStatus = 'Completed'

GROUP BY ord.CustomerID

ORDER BY
    DistinctCategoriesPurchased DESC,
    LifetimeRevenue DESC;
GO


/*=============================================================================
12. CUSTOMER DISCOUNT BEHAVIOR
=============================================================================*/

SELECT
    ord.CustomerID,

    COUNT(DISTINCT ord.OrderID)
        AS TotalCompletedOrders,

    COUNT(
        DISTINCT CASE
            WHEN item.DiscountAmount > 0
                THEN ord.OrderID
        END
    ) AS OrdersUsingDiscount,

    SUM(item.GrossSalesAmount)
        AS TotalGrossSales,

    SUM(item.DiscountAmount)
        AS TotalDiscountAmount,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    CAST(
        100.0 * SUM(item.DiscountAmount)
        / NULLIF(SUM(item.GrossSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 *
            COUNT(
                DISTINCT CASE
                    WHEN item.DiscountAmount > 0
                        THEN ord.OrderID
                END
            )
            / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS DiscountOrderUsageDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

WHERE ord.OrderStatus = 'Completed'

GROUP BY ord.CustomerID

ORDER BY
    EffectiveDiscountRatePct DESC,
    TotalRevenue DESC;
GO


/*=============================================================================
13. CUSTOMER RETURN BEHAVIOR

Important:
Sales and returns are aggregated independently before joining.
=============================================================================*/

WITH CustomerSales AS
(
    SELECT
        ord.CustomerID,

        SUM(item.Quantity)
            AS TotalUnitsPurchased,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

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
    sales.CustomerID,

    sales.TotalUnitsPurchased,

    COALESCE(
        customerReturns.TotalReturnedUnits,
        0
    ) AS TotalReturnedUnits,

    CAST(
        100.0 *
        COALESCE(customerReturns.TotalReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsPurchased, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    CONCAT(
        CAST(
            100.0 *
            COALESCE(customerReturns.TotalReturnedUnits, 0)
            / NULLIF(sales.TotalUnitsPurchased, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS UnitReturnRateDisplay,

    sales.RevenueBeforeReturns,

    COALESCE(
        customerReturns.TotalRefundAmount,
        0
    ) AS TotalRefundAmount,

    sales.RevenueBeforeReturns
        - COALESCE(customerReturns.TotalRefundAmount, 0)
        AS RevenueAfterReturns,

    sales.GrossProfitBeforeReturns

FROM CustomerSales AS sales

LEFT JOIN CustomerReturns AS customerReturns
    ON sales.CustomerID = customerReturns.CustomerID

ORDER BY
    UnitReturnRatePct DESC,
    TotalRefundAmount DESC;
GO


/*=============================================================================
14. CUSTOMER REVENUE PARETO ANALYSIS

Business Question:
How concentrated is company revenue among customers?
=============================================================================*/

WITH CustomerRevenue AS
(
    SELECT
        ord.CustomerID,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerPareto AS
(
    SELECT
        CustomerID,
        LifetimeRevenue,

        ROW_NUMBER() OVER
        (
            ORDER BY
                LifetimeRevenue DESC,
                CustomerID
        ) AS CustomerRevenueRank,

        COUNT(*) OVER ()
            AS TotalCustomerCount,

        SUM(LifetimeRevenue) OVER ()
            AS CompanyRevenue,

        SUM(LifetimeRevenue) OVER
        (
            ORDER BY
                LifetimeRevenue DESC,
                CustomerID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeRevenue

    FROM CustomerRevenue
)
SELECT
    CustomerID,
    CustomerRevenueRank,
    LifetimeRevenue,

    CAST(
        100.0 * CustomerRevenueRank
        / NULLIF(TotalCustomerCount, 0)
        AS DECIMAL(10,2)
    ) AS CumulativeCustomerPct,

    CONCAT(
        CAST(
            100.0 * CustomerRevenueRank
            / NULLIF(TotalCustomerCount, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CumulativeCustomerDisplay,

    CAST(
        100.0 * LifetimeRevenue
        / NULLIF(CompanyRevenue, 0)
        AS DECIMAL(10,4)
    ) AS RevenueContributionPct,

    CAST(
        100.0 * CumulativeRevenue
        / NULLIF(CompanyRevenue, 0)
        AS DECIMAL(10,2)
    ) AS CumulativeRevenuePct,

    CONCAT(
        CAST(
            100.0 * CumulativeRevenue
            / NULLIF(CompanyRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CumulativeRevenueDisplay

FROM CustomerPareto

ORDER BY CustomerRevenueRank;
GO


/*=============================================================================
15. CUSTOMER PARETO 80% THRESHOLD

Business Question:
What percentage of customers is required to reach at least 80% of revenue?
=============================================================================*/

WITH CustomerRevenue AS
(
    SELECT
        ord.CustomerID,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
ParetoBase AS
(
    SELECT
        CustomerID,
        LifetimeRevenue,

        ROW_NUMBER() OVER
        (
            ORDER BY
                LifetimeRevenue DESC,
                CustomerID
        ) AS CustomerRank,

        COUNT(*) OVER ()
            AS TotalCustomers,

        SUM(LifetimeRevenue) OVER ()
            AS TotalRevenue,

        SUM(LifetimeRevenue) OVER
        (
            ORDER BY
                LifetimeRevenue DESC,
                CustomerID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeRevenue

    FROM CustomerRevenue
),
ParetoThreshold AS
(
    SELECT TOP (1)
        CustomerRank,
        TotalCustomers,
        CumulativeRevenue,
        TotalRevenue

    FROM ParetoBase

    WHERE CumulativeRevenue >= TotalRevenue * 0.80

    ORDER BY CustomerRank
)
SELECT
    CustomerRank
        AS CustomersRequiredFor80PctRevenue,

    TotalCustomers,

    CAST(
        100.0 * CustomerRank
        / NULLIF(TotalCustomers, 0)
        AS DECIMAL(10,2)
    ) AS CustomerPopulationRequiredPct,

    CONCAT(
        CAST(
            100.0 * CustomerRank
            / NULLIF(TotalCustomers, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerPopulationRequiredDisplay,

    CONCAT(
        CAST(
            100.0 * CumulativeRevenue
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueCoveredDisplay

FROM ParetoThreshold;
GO


/*=============================================================================
16. CUSTOMER GROSS PROFIT PARETO ANALYSIS
=============================================================================*/

WITH CustomerProfit AS
(
    SELECT
        ord.CustomerID,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
ProfitPareto AS
(
    SELECT
        CustomerID,
        LifetimeGrossProfit,

        ROW_NUMBER() OVER
        (
            ORDER BY
                LifetimeGrossProfit DESC,
                CustomerID
        ) AS GrossProfitRank,

        SUM(LifetimeGrossProfit) OVER ()
            AS CompanyGrossProfit,

        SUM(LifetimeGrossProfit) OVER
        (
            ORDER BY
                LifetimeGrossProfit DESC,
                CustomerID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeGrossProfit

    FROM CustomerProfit
)
SELECT
    CustomerID,
    GrossProfitRank,
    LifetimeGrossProfit,

    CAST(
        100.0 * LifetimeGrossProfit
        / NULLIF(CompanyGrossProfit, 0)
        AS DECIMAL(10,4)
    ) AS GrossProfitContributionPct,

    CAST(
        100.0 * CumulativeGrossProfit
        / NULLIF(CompanyGrossProfit, 0)
        AS DECIMAL(10,2)
    ) AS CumulativeGrossProfitPct,

    CONCAT(
        CAST(
            100.0 * CumulativeGrossProfit
            / NULLIF(CompanyGrossProfit, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CumulativeGrossProfitDisplay

FROM ProfitPareto

ORDER BY GrossProfitRank;
GO


/*=============================================================================
17. LOYALTY MEMBER COMPARISON

Important:
Association only. This does not establish causal loyalty-program impact.
=============================================================================*/

WITH CustomerCommercialMetrics AS
(
    SELECT
        ord.CustomerID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.Quantity)
            AS TotalUnitsPurchased,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    CASE
        WHEN customer.IsLoyaltyMember = 1
            THEN 'Loyalty Member'
        ELSE 'Non-Loyalty Member'
    END AS LoyaltyStatus,

    COUNT(*) AS TotalCustomers,

    SUM(metrics.TotalCompletedOrders)
        AS TotalOrders,

    SUM(metrics.TotalUnitsPurchased)
        AS TotalUnitsPurchased,

    SUM(metrics.LifetimeRevenue)
        AS TotalRevenue,

    SUM(metrics.LifetimeGrossProfit)
        AS TotalGrossProfit,

    CAST(
        AVG(metrics.TotalCompletedOrders * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    CAST(
        AVG(metrics.LifetimeRevenue)
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer,

    CAST(
        SUM(metrics.LifetimeRevenue)
        / NULLIF(SUM(metrics.TotalCompletedOrders), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * SUM(metrics.LifetimeGrossProfit)
        / NULLIF(SUM(metrics.LifetimeRevenue), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(metrics.LifetimeGrossProfit)
            / NULLIF(SUM(metrics.LifetimeRevenue), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay

FROM CustomerCommercialMetrics AS metrics

INNER JOIN dbo.Customers AS customer
    ON metrics.CustomerID = customer.CustomerID

GROUP BY
    customer.IsLoyaltyMember

ORDER BY AverageRevenuePerCustomer DESC;
GO


/*=============================================================================
18. CUSTOMER PERFORMANCE BY ACQUISITION CHANNEL
=============================================================================*/

WITH CustomerValue AS
(
    SELECT
        ord.CustomerID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    customer.AcquisitionChannel,

    COUNT(*) AS TotalPurchasingCustomers,

    SUM(customerValue.TotalCompletedOrders)
        AS TotalCompletedOrders,

    SUM(customerValue.LifetimeRevenue)
        AS TotalRevenue,

    SUM(customerValue.LifetimeGrossProfit)
        AS TotalGrossProfit,

    CAST(
        AVG(customerValue.TotalCompletedOrders * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerCustomer,

    CAST(
        AVG(customerValue.LifetimeRevenue)
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerCustomer,

    CONCAT(
        CAST(
            100.0 * SUM(customerValue.LifetimeRevenue)
            / NULLIF(
                SUM(SUM(customerValue.LifetimeRevenue)) OVER (),
                0
            )
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueContributionDisplay

FROM CustomerValue AS customerValue

INNER JOIN dbo.Customers AS customer
    ON customerValue.CustomerID = customer.CustomerID

GROUP BY customer.AcquisitionChannel

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
19. HIGH-VALUE INACTIVE CUSTOMER WATCHLIST

Definition:
- Customer belongs to top revenue quintile.
- Days since last completed purchase > 90.

Purpose:
Identify customers worth reviewing for reactivation activity.
=============================================================================*/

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


WITH CustomerMetrics AS
(
    SELECT
        ord.CustomerID,

        MAX(CAST(ord.OrderDateTime AS DATE))
            AS LastPurchaseDate,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue,

        SUM(item.GrossProfitAmount)
            AS LifetimeGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerValueTier AS
(
    SELECT
        CustomerID,
        LastPurchaseDate,
        TotalCompletedOrders,
        LifetimeRevenue,
        LifetimeGrossProfit,

        NTILE(5) OVER
        (
            ORDER BY
                LifetimeRevenue DESC,
                CustomerID
        ) AS RevenueQuintile

    FROM CustomerMetrics
)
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

    valueTier.LastPurchaseDate,

    DATEDIFF(
        DAY,
        valueTier.LastPurchaseDate,
        @AnalysisDate
    ) AS DaysSinceLastPurchase,

    valueTier.TotalCompletedOrders,
    valueTier.LifetimeRevenue,
    valueTier.LifetimeGrossProfit,

    CASE
        WHEN DATEDIFF(
            DAY,
            valueTier.LastPurchaseDate,
            @AnalysisDate
        ) > 180
            THEN 'Critical'

        ELSE 'High'
    END AS ReactivationPriority

FROM CustomerValueTier AS valueTier

INNER JOIN dbo.Customers AS customer
    ON valueTier.CustomerID = customer.CustomerID

WHERE
    valueTier.RevenueQuintile = 1

    AND DATEDIFF(
        DAY,
        valueTier.LastPurchaseDate,
        @AnalysisDate
    ) > 90

ORDER BY
    valueTier.LifetimeRevenue DESC;
GO


/*=============================================================================
20. CUSTOMER ANALYTICAL FEATURE DATASET

Purpose:
Reusable customer-level analytical result for:
- Customer segmentation
- Power BI
- Streamlit
- Future ML feature engineering

Grain:
One row per purchasing customer.
=============================================================================*/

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
            AS DistinctChannelsUsed

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CustomerProductDiversity AS
(
    SELECT
        ord.CustomerID,

        COUNT(DISTINCT product.ProductID)
            AS DistinctProductsPurchased,

        COUNT(DISTINCT category.CategoryID)
            AS DistinctCategoriesPurchased,

        COUNT(DISTINCT brand.BrandID)
            AS DistinctBrandsPurchased

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Brands AS brand
        ON product.BrandID = brand.BrandID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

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

    customer.AcquisitionChannel,
    customer.PreferredLanguage,
    customer.IsLoyaltyMember,

    commercial.FirstPurchaseDate,
    commercial.LastPurchaseDate,

    @AnalysisDate AS AnalysisDate,

    DATEDIFF(
        DAY,
        commercial.LastPurchaseDate,
        @AnalysisDate
    ) AS RecencyDays,

    DATEDIFF(
        DAY,
        commercial.FirstPurchaseDate,
        @AnalysisDate
    ) AS PurchaseTenureDays,

    commercial.TotalCompletedOrders,
    commercial.TotalUnitsPurchased,

    commercial.TotalGrossSales,
    commercial.TotalDiscountAmount,

    commercial.LifetimeRevenue,
    commercial.LifetimeCOGS,
    commercial.LifetimeGrossProfit,

    CAST(
        commercial.LifetimeRevenue
        / NULLIF(commercial.TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        commercial.TotalUnitsPurchased * 1.0
        / NULLIF(commercial.TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageUnitsPerOrder,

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

    commercial.DistinctChannelsUsed,

    diversity.DistinctProductsPurchased,
    diversity.DistinctCategoriesPurchased,
    diversity.DistinctBrandsPurchased,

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

INNER JOIN CustomerProductDiversity AS diversity
    ON commercial.CustomerID = diversity.CustomerID

LEFT JOIN CustomerReturns AS customerReturns
    ON commercial.CustomerID = customerReturns.CustomerID

ORDER BY
    commercial.LifetimeRevenue DESC;
GO


/*=============================================================================
21. CUSTOMER ANALYTICS VALIDATION

Expected:
1. EligiblePurchasingCustomers = CustomerSummaryRows
2. CustomerSummaryRevenue = CompletedOrderRevenue
=============================================================================*/

WITH EligibleCustomers AS
(
    SELECT DISTINCT
        ord.CustomerID

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerSummary AS
(
    SELECT
        ord.CustomerID,

        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
ValidationMetrics AS
(
    SELECT
        (
            SELECT COUNT(*)
            FROM EligibleCustomers
        ) AS EligiblePurchasingCustomers,

        (
            SELECT COUNT(*)
            FROM CustomerSummary
        ) AS CustomerSummaryRows,

        (
            SELECT SUM(LifetimeRevenue)
            FROM CustomerSummary
        ) AS CustomerSummaryRevenue,

        (
            SELECT SUM(item.NetSalesAmount)
            FROM dbo.Orders AS ord
            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID
            WHERE ord.OrderStatus = 'Completed'
        ) AS CompletedOrderRevenue
)
SELECT
    EligiblePurchasingCustomers,
    CustomerSummaryRows,
    CustomerSummaryRevenue,
    CompletedOrderRevenue,

    CustomerSummaryRevenue
        - CompletedOrderRevenue
        AS RevenueDifference,

    CASE
        WHEN
            EligiblePurchasingCustomers = CustomerSummaryRows

            AND

            ABS(
                CustomerSummaryRevenue
                - CompletedOrderRevenue
            ) < 0.01

        THEN 'PASS'

        ELSE 'CHECK'
    END AS CustomerAnalyticsValidationStatus

FROM ValidationMetrics;
GO


/*=============================================================================
END OF SCRIPT

09_customer_analytics.sql Coverage
----------------------------------
01. Customer 360 Summary
02. First Purchase Profile
03. First-to-Second Purchase Detail
04. Time to Second Purchase Summary
05. Repeat Purchase Distribution
06. One-Time vs Repeat Customer Value
07. Purchase Intervals using LAG()
08. Customer Inactivity Classification
09. Inactivity Segment Summary
10. Customer Channel Mix
11. Product / Category Diversity
12. Customer Discount Behavior
13. Customer Return Behavior
14. Revenue Pareto Analysis
15. Revenue Pareto 80% Threshold
16. Gross Profit Pareto Analysis
17. Loyalty Member Comparison
18. Acquisition Channel Analysis
19. High-Value Inactive Watchlist
20. Customer Analytical Feature Dataset
21. Customer Analytics Validation

Important Interpretations
-------------------------
- LifetimeRevenue is revenue BEFORE returns.
- RevenueAfterReturns deducts recorded refund amounts.
- Loyalty analysis is associative, not causal.
- Inactivity thresholds are analytical assumptions.
- Returns are aggregated separately to prevent duplicated sales.
- The feature dataset is customer-grain: one row per purchasing customer.

Next Script:
10_product_analytics.sql
=============================================================================*/