/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 06_analysis_queries.sql
Purpose      : Core Sales, Commercial, Time, Geographic, Store and Channel Analysis
Schema       : dbo

Business Rules
--------------
1. Commercial KPIs use Completed orders only unless explicitly stated.
2. Revenue = dbo.OrderItems.NetSalesAmount before returns.
3. COGS = dbo.OrderItems.COGSAmount.
4. Gross Profit = dbo.OrderItems.GrossProfitAmount.
5. Historical transaction values are used instead of current product prices/costs.
6. Returns, Payments and Shipments are not joined directly to sales measures here
   to prevent row multiplication.
7. Raw numeric metrics are retained for calculations, sorting and BI tools.
8. Display columns use:
      K = Thousand
      M = Million
      B = Billion
      % = Percentage
9. Specialized RFM, Cohort, Customer, Product, Marketing and Profitability
   analyses are implemented in scripts 07 through 12.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. EXECUTIVE COMMERCIAL SUMMARY

Business Question:
What are the main commercial KPIs for completed orders?

Grain:
One row.
=============================================================================*/

WITH CommercialMetrics AS
(
    SELECT
        COUNT(DISTINCT ord.CustomerID)       AS TotalPurchasingCustomers,
        COUNT(DISTINCT ord.OrderID)          AS TotalCompletedOrders,
        COUNT(item.OrderItemID)              AS TotalOrderItemRows,
        SUM(item.Quantity)                   AS TotalUnitsSold,
        SUM(item.GrossSalesAmount)           AS TotalGrossSales,
        SUM(item.DiscountAmount)             AS TotalDiscountAmount,
        SUM(item.NetSalesAmount)             AS TotalRevenue,
        SUM(item.COGSAmount)                 AS TotalCOGS,
        SUM(item.GrossProfitAmount)          AS TotalGrossProfit
    FROM dbo.Orders AS ord
    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID
    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    TotalPurchasingCustomers,

    CASE
        WHEN TotalPurchasingCustomers >= 1000000
            THEN CONCAT(
                CAST(TotalPurchasingCustomers / 1000000.0 AS DECIMAL(10,2)), 'M'
            )
        WHEN TotalPurchasingCustomers >= 1000
            THEN CONCAT(
                CAST(TotalPurchasingCustomers / 1000.0 AS DECIMAL(10,2)), 'K'
            )
        ELSE CAST(TotalPurchasingCustomers AS VARCHAR(30))
    END AS PurchasingCustomersDisplay,

    TotalCompletedOrders,

    CASE
        WHEN TotalCompletedOrders >= 1000000
            THEN CONCAT(
                CAST(TotalCompletedOrders / 1000000.0 AS DECIMAL(10,2)), 'M'
            )
        WHEN TotalCompletedOrders >= 1000
            THEN CONCAT(
                CAST(TotalCompletedOrders / 1000.0 AS DECIMAL(10,2)), 'K'
            )
        ELSE CAST(TotalCompletedOrders AS VARCHAR(30))
    END AS CompletedOrdersDisplay,

    TotalOrderItemRows,
    TotalUnitsSold,

    CASE
        WHEN TotalUnitsSold >= 1000000
            THEN CONCAT(
                CAST(TotalUnitsSold / 1000000.0 AS DECIMAL(10,2)), 'M'
            )
        WHEN TotalUnitsSold >= 1000
            THEN CONCAT(
                CAST(TotalUnitsSold / 1000.0 AS DECIMAL(10,2)), 'K'
            )
        ELSE CAST(TotalUnitsSold AS VARCHAR(30))
    END AS UnitsSoldDisplay,

    TotalGrossSales,

    CASE
        WHEN ABS(TotalGrossSales) >= 1000000000
            THEN CONCAT(CAST(TotalGrossSales / 1000000000.0 AS DECIMAL(10,2)), 'B')
        WHEN ABS(TotalGrossSales) >= 1000000
            THEN CONCAT(CAST(TotalGrossSales / 1000000.0 AS DECIMAL(10,2)), 'M')
        WHEN ABS(TotalGrossSales) >= 1000
            THEN CONCAT(CAST(TotalGrossSales / 1000.0 AS DECIMAL(10,2)), 'K')
        ELSE CAST(CAST(TotalGrossSales AS DECIMAL(18,2)) AS VARCHAR(30))
    END AS GrossSalesDisplay,

    TotalDiscountAmount,

    CASE
        WHEN ABS(TotalDiscountAmount) >= 1000000
            THEN CONCAT(CAST(TotalDiscountAmount / 1000000.0 AS DECIMAL(10,2)), 'M')
        WHEN ABS(TotalDiscountAmount) >= 1000
            THEN CONCAT(CAST(TotalDiscountAmount / 1000.0 AS DECIMAL(10,2)), 'K')
        ELSE CAST(CAST(TotalDiscountAmount AS DECIMAL(18,2)) AS VARCHAR(30))
    END AS DiscountAmountDisplay,

    TotalRevenue,

    CASE
        WHEN ABS(TotalRevenue) >= 1000000000
            THEN CONCAT(CAST(TotalRevenue / 1000000000.0 AS DECIMAL(10,2)), 'B')
        WHEN ABS(TotalRevenue) >= 1000000
            THEN CONCAT(CAST(TotalRevenue / 1000000.0 AS DECIMAL(10,2)), 'M')
        WHEN ABS(TotalRevenue) >= 1000
            THEN CONCAT(CAST(TotalRevenue / 1000.0 AS DECIMAL(10,2)), 'K')
        ELSE CAST(CAST(TotalRevenue AS DECIMAL(18,2)) AS VARCHAR(30))
    END AS RevenueDisplay,

    TotalCOGS,
    TotalGrossProfit,

    CASE
        WHEN ABS(TotalGrossProfit) >= 1000000000
            THEN CONCAT(CAST(TotalGrossProfit / 1000000000.0 AS DECIMAL(10,2)), 'B')
        WHEN ABS(TotalGrossProfit) >= 1000000
            THEN CONCAT(CAST(TotalGrossProfit / 1000000.0 AS DECIMAL(10,2)), 'M')
        WHEN ABS(TotalGrossProfit) >= 1000
            THEN CONCAT(CAST(TotalGrossProfit / 1000.0 AS DECIMAL(10,2)), 'K')
        ELSE CAST(CAST(TotalGrossProfit AS DECIMAL(18,2)) AS VARCHAR(30))
    END AS GrossProfitDisplay,

    CAST(
        TotalRevenue / NULLIF(TotalCompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        TotalRevenue / NULLIF(TotalUnitsSold, 0)
        AS DECIMAL(18,2)
    ) AS AverageSellingPrice,

    CAST(
        100.0 * TotalGrossProfit / NULLIF(TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay,

    CAST(
        100.0 * TotalDiscountAmount / NULLIF(TotalGrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 * TotalDiscountAmount / NULLIF(TotalGrossSales, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS EffectiveDiscountRateDisplay

FROM CommercialMetrics;
GO


/*=============================================================================
2. DAILY SALES PERFORMANCE

Grain:
One row per calendar date.

Important:
Calendar is the driving table so zero-sales days remain visible.
=============================================================================*/

SELECT
    cal.[Date]                              AS SalesDate,
    cal.DayOfWeekName,
    cal.IsWeekend,
    cal.IsUAEPublicHoliday,
    cal.HolidayName,
    cal.RetailSeason,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    COALESCE(SUM(item.Quantity), 0)         AS TotalUnitsSold,
    COALESCE(SUM(item.NetSalesAmount), 0)   AS TotalRevenue,
    COALESCE(SUM(item.GrossProfitAmount), 0) AS TotalGrossProfit

FROM dbo.Calendar AS cal

LEFT JOIN dbo.Orders AS ord
    ON CAST(ord.OrderDateTime AS DATE) = cal.[Date]
   AND ord.OrderStatus = 'Completed'

LEFT JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

GROUP BY
    cal.[Date],
    cal.DayOfWeekName,
    cal.IsWeekend,
    cal.IsUAEPublicHoliday,
    cal.HolidayName,
    cal.RetailSeason

ORDER BY SalesDate;
GO


/*=============================================================================
3. WEEKLY SALES PERFORMANCE
=============================================================================*/

SELECT
    cal.[Year]                              AS SalesYear,
    cal.WeekOfYear                          AS SalesWeekOfYear,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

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
    cal.WeekOfYear

ORDER BY
    SalesYear,
    SalesWeekOfYear;
GO


/*=============================================================================
4. MONTHLY SALES PERFORMANCE
=============================================================================*/

SELECT
    cal.[Year]                              AS SalesYear,
    cal.MonthNumber                        AS SalesMonthNumber,
    cal.MonthName                          AS SalesMonthName,
    cal.YearMonth                          AS SalesYearMonth,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CASE
        WHEN ABS(SUM(item.NetSalesAmount)) >= 1000000000
            THEN CONCAT(
                CAST(SUM(item.NetSalesAmount) / 1000000000.0 AS DECIMAL(10,2)), 'B'
            )
        WHEN ABS(SUM(item.NetSalesAmount)) >= 1000000
            THEN CONCAT(
                CAST(SUM(item.NetSalesAmount) / 1000000.0 AS DECIMAL(10,2)), 'M'
            )
        WHEN ABS(SUM(item.NetSalesAmount)) >= 1000
            THEN CONCAT(
                CAST(SUM(item.NetSalesAmount) / 1000.0 AS DECIMAL(10,2)), 'K'
            )
        ELSE CAST(
            CAST(SUM(item.NetSalesAmount) AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS RevenueDisplay,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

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
    cal.YearMonth

ORDER BY
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
5. QUARTERLY SALES PERFORMANCE
=============================================================================*/

SELECT
    cal.[Year]                              AS SalesYear,
    cal.Quarter                             AS SalesQuarter,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    cal.[Year],
    cal.Quarter

ORDER BY
    SalesYear,
    SalesQuarter;
GO


/*=============================================================================
6. YEARLY SALES PERFORMANCE
=============================================================================*/

SELECT
    cal.[Year]                              AS SalesYear,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY cal.[Year]

ORDER BY SalesYear;
GO


/*=============================================================================
7. MONTH-OVER-MONTH GROWTH
=============================================================================*/

WITH MonthlyPerformance AS
(
    SELECT
        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,
        SUM(item.NetSalesAmount)           AS TotalRevenue,
        SUM(item.GrossProfitAmount)        AS TotalGrossProfit
    FROM dbo.Orders AS ord
    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID
    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)
    WHERE ord.OrderStatus = 'Completed'
    GROUP BY
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
MonthlyComparison AS
(
    SELECT
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,
        TotalGrossProfit,

        LAG(TotalRevenue) OVER
        (
            ORDER BY SalesYear, SalesMonthNumber
        ) AS PreviousMonthRevenue,

        LAG(TotalGrossProfit) OVER
        (
            ORDER BY SalesYear, SalesMonthNumber
        ) AS PreviousMonthGrossProfit

    FROM MonthlyPerformance
)
SELECT
    SalesYearMonth,
    TotalRevenue,
    PreviousMonthRevenue,

    CAST(
        100.0 * (TotalRevenue - PreviousMonthRevenue)
        / NULLIF(PreviousMonthRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueMoMGrowthPct,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousMonthRevenue)
            / NULLIF(PreviousMonthRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueMoMGrowthDisplay,

    TotalGrossProfit,
    PreviousMonthGrossProfit,

    CONCAT(
        CAST(
            100.0 * (TotalGrossProfit - PreviousMonthGrossProfit)
            / NULLIF(PreviousMonthGrossProfit, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossProfitMoMGrowthDisplay

FROM MonthlyComparison

ORDER BY
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
8. QUARTER-OVER-QUARTER GROWTH
=============================================================================*/

WITH QuarterlyPerformance AS
(
    SELECT
        cal.[Year]                          AS SalesYear,
        cal.Quarter                         AS SalesQuarter,
        SUM(item.NetSalesAmount)           AS TotalRevenue,
        SUM(item.GrossProfitAmount)        AS TotalGrossProfit
    FROM dbo.Orders AS ord
    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID
    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)
    WHERE ord.OrderStatus = 'Completed'
    GROUP BY
        cal.[Year],
        cal.Quarter
),
QuarterlyComparison AS
(
    SELECT
        SalesYear,
        SalesQuarter,
        TotalRevenue,
        TotalGrossProfit,

        LAG(TotalRevenue) OVER
        (
            ORDER BY SalesYear, SalesQuarter
        ) AS PreviousQuarterRevenue

    FROM QuarterlyPerformance
)
SELECT
    SalesYear,
    SalesQuarter,
    TotalRevenue,
    PreviousQuarterRevenue,

    CAST(
        100.0 * (TotalRevenue - PreviousQuarterRevenue)
        / NULLIF(PreviousQuarterRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueQoQGrowthPct,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousQuarterRevenue)
            / NULLIF(PreviousQuarterRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueQoQGrowthDisplay

FROM QuarterlyComparison

ORDER BY
    SalesYear,
    SalesQuarter;
GO


/*=============================================================================
9. MONTHLY YEAR-OVER-YEAR GROWTH
=============================================================================*/

WITH MonthlyPerformance AS
(
    SELECT
        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,
        SUM(item.NetSalesAmount)           AS TotalRevenue
    FROM dbo.Orders AS ord
    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID
    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)
    WHERE ord.OrderStatus = 'Completed'
    GROUP BY
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
YearOverYearComparison AS
(
    SELECT
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,

        LAG(TotalRevenue) OVER
        (
            PARTITION BY SalesMonthNumber
            ORDER BY SalesYear
        ) AS PreviousYearRevenue

    FROM MonthlyPerformance
)
SELECT
    SalesYearMonth,
    TotalRevenue,
    PreviousYearRevenue,

    CAST(
        100.0 * (TotalRevenue - PreviousYearRevenue)
        / NULLIF(PreviousYearRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueYoYGrowthPct,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousYearRevenue)
            / NULLIF(PreviousYearRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueYoYGrowthDisplay

FROM YearOverYearComparison

ORDER BY
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
10. YTD REVENUE AND GROSS PROFIT
=============================================================================*/

WITH MonthlyPerformance AS
(
    SELECT
        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,
        SUM(item.NetSalesAmount)           AS MonthlyRevenue,
        SUM(item.GrossProfitAmount)        AS MonthlyGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
)
SELECT
    SalesYear,
    SalesYearMonth,
    MonthlyRevenue,

    SUM(MonthlyRevenue) OVER
    (
        PARTITION BY SalesYear
        ORDER BY SalesMonthNumber
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS YTDRevenue,

    MonthlyGrossProfit,

    SUM(MonthlyGrossProfit) OVER
    (
        PARTITION BY SalesYear
        ORDER BY SalesMonthNumber
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS YTDGrossProfit

FROM MonthlyPerformance

ORDER BY
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
11. DAILY 7-DAY AND 30-DAY MOVING AVERAGES
=============================================================================*/

WITH DailyPerformance AS
(
    SELECT
        cal.[Date] AS SalesDate,
        COALESCE(SUM(item.NetSalesAmount), 0) AS DailyRevenue

    FROM dbo.Calendar AS cal

    LEFT JOIN dbo.Orders AS ord
        ON CAST(ord.OrderDateTime AS DATE) = cal.[Date]
       AND ord.OrderStatus = 'Completed'

    LEFT JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    GROUP BY cal.[Date]
)
SELECT
    SalesDate,
    DailyRevenue,

    CAST(
        AVG(CAST(DailyRevenue AS DECIMAL(38,4))) OVER
        (
            ORDER BY SalesDate
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        )
        AS DECIMAL(18,2)
    ) AS Revenue7DayMovingAverage,

    CAST(
        AVG(CAST(DailyRevenue AS DECIMAL(38,4))) OVER
        (
            ORDER BY SalesDate
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        )
        AS DECIMAL(18,2)
    ) AS Revenue30DayMovingAverage

FROM DailyPerformance

ORDER BY SalesDate;
GO


/*=============================================================================
12. DAY-OF-WEEK PERFORMANCE
=============================================================================*/

WITH DayOfWeekPerformance AS
(
    SELECT
        cal.DayOfWeekNumber,
        cal.DayOfWeekName,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        cal.DayOfWeekNumber,
        cal.DayOfWeekName
)
SELECT
    DayOfWeekNumber,
    DayOfWeekName,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueShareDisplay

FROM DayOfWeekPerformance

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
13. WEEKDAY VS WEEKEND PERFORMANCE
=============================================================================*/

SELECT
    CASE
        WHEN cal.IsWeekend = 1 THEN 'Weekend'
        ELSE 'Weekday'
    END AS DayType,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(COUNT(DISTINCT ord.OrderID), 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY cal.IsWeekend

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
14. UAE PUBLIC HOLIDAY VS NORMAL DAY

Important:
RevenuePerDay normalizes for different numbers of calendar days.
=============================================================================*/

WITH HolidayDailyPerformance AS
(
    SELECT
        cal.[Date],

        CASE
            WHEN cal.IsUAEPublicHoliday = 1 THEN 'Public Holiday'
            ELSE 'Normal Day'
        END AS DayType,

        COALESCE(SUM(item.NetSalesAmount), 0) AS DailyRevenue,
        COUNT(DISTINCT ord.OrderID) AS DailyOrders

    FROM dbo.Calendar AS cal

    LEFT JOIN dbo.Orders AS ord
        ON CAST(ord.OrderDateTime AS DATE) = cal.[Date]
       AND ord.OrderStatus = 'Completed'

    LEFT JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    GROUP BY
        cal.[Date],
        cal.IsUAEPublicHoliday
)
SELECT
    DayType,
    COUNT(*)                                AS TotalCalendarDays,
    SUM(DailyOrders)                        AS TotalOrders,
    SUM(DailyRevenue)                       AS TotalRevenue,

    CAST(
        AVG(CAST(DailyRevenue AS DECIMAL(38,4)))
        AS DECIMAL(18,2)
    ) AS AverageRevenuePerDay,

    CAST(
        AVG(CAST(DailyOrders AS DECIMAL(18,4)))
        AS DECIMAL(18,2)
    ) AS AverageOrdersPerDay

FROM HolidayDailyPerformance

GROUP BY DayType

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
15. RETAIL SEASON PERFORMANCE
=============================================================================*/

WITH RetailSeasonPerformance AS
(
    SELECT
        COALESCE(cal.RetailSeason, 'Unclassified') AS RetailSeason,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY COALESCE(cal.RetailSeason, 'Unclassified')
)
SELECT
    RetailSeason,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueShareDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM RetailSeasonPerformance

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
16. BILLING EMIRATE PERFORMANCE

Geographic Definition:
Uses Orders.BillingEmirateID.
=============================================================================*/

WITH EmiratePerformance AS
(
    SELECT
        emirate.EmirateID,
        emirate.EmirateName,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Emirates AS emirate
        ON ord.BillingEmirateID = emirate.EmirateID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        emirate.EmirateID,
        emirate.EmirateName
)
SELECT
    EmirateID,
    EmirateName,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueShareDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay,

    RANK() OVER
    (
        ORDER BY TotalRevenue DESC
    ) AS RevenueRank

FROM EmiratePerformance

ORDER BY RevenueRank;
GO


/*=============================================================================
17. EMIRATE MONTHLY GROWTH
=============================================================================*/

WITH EmirateMonthlyPerformance AS
(
    SELECT
        emirate.EmirateID,
        emirate.EmirateName,
        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,
        SUM(item.NetSalesAmount)           AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Emirates AS emirate
        ON ord.BillingEmirateID = emirate.EmirateID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        emirate.EmirateID,
        emirate.EmirateName,
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
EmirateGrowth AS
(
    SELECT
        EmirateID,
        EmirateName,
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,

        LAG(TotalRevenue) OVER
        (
            PARTITION BY EmirateID
            ORDER BY SalesYear, SalesMonthNumber
        ) AS PreviousMonthRevenue

    FROM EmirateMonthlyPerformance
)
SELECT
    EmirateName,
    SalesYearMonth,
    TotalRevenue,
    PreviousMonthRevenue,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousMonthRevenue)
            / NULLIF(PreviousMonthRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueMoMGrowthDisplay

FROM EmirateGrowth

ORDER BY
    EmirateName,
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
18. STORE PERFORMANCE AND RANKING
=============================================================================*/

WITH StorePerformance AS
(
    SELECT
        store.StoreID,
        store.StoreName,
        store.StoreType,
        store.StoreSizeSqM,
        emirate.EmirateName,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Stores AS store

    INNER JOIN dbo.Emirates AS emirate
        ON store.EmirateID = emirate.EmirateID

    INNER JOIN dbo.Orders AS ord
        ON store.StoreID = ord.StoreID

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        store.StoreID,
        store.StoreName,
        store.StoreType,
        store.StoreSizeSqM,
        emirate.EmirateName
)
SELECT
    StoreID,
    StoreName,
    EmirateName,
    StoreType,

    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        TotalRevenue / NULLIF(StoreSizeSqM, 0)
        AS DECIMAL(18,2)
    ) AS RevenuePerSquareMeter,

    CAST(
        TotalGrossProfit / NULLIF(StoreSizeSqM, 0)
        AS DECIMAL(18,2)
    ) AS GrossProfitPerSquareMeter,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay,

    RANK() OVER
    (
        ORDER BY TotalRevenue DESC
    ) AS RevenueRank,

    RANK() OVER
    (
        ORDER BY TotalGrossProfit DESC
    ) AS GrossProfitRank,

    RANK() OVER
    (
        ORDER BY TotalRevenue / NULLIF(StoreSizeSqM, 0) DESC
    ) AS RevenueProductivityRank

FROM StorePerformance

ORDER BY RevenueRank;
GO


/*=============================================================================
19. STORE MONTH-OVER-MONTH GROWTH
=============================================================================*/

WITH StoreMonthlyPerformance AS
(
    SELECT
        store.StoreID,
        store.StoreName,

        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,

        SUM(item.NetSalesAmount)           AS TotalRevenue

    FROM dbo.Stores AS store

    INNER JOIN dbo.Orders AS ord
        ON store.StoreID = ord.StoreID

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        store.StoreID,
        store.StoreName,
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
StoreGrowth AS
(
    SELECT
        StoreID,
        StoreName,
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,

        LAG(TotalRevenue) OVER
        (
            PARTITION BY StoreID
            ORDER BY SalesYear, SalesMonthNumber
        ) AS PreviousMonthRevenue

    FROM StoreMonthlyPerformance
)
SELECT
    StoreID,
    StoreName,
    SalesYearMonth,
    TotalRevenue,
    PreviousMonthRevenue,

    CAST(
        100.0 * (TotalRevenue - PreviousMonthRevenue)
        / NULLIF(PreviousMonthRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueMoMGrowthPct,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousMonthRevenue)
            / NULLIF(PreviousMonthRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueMoMGrowthDisplay,

    CASE
        WHEN PreviousMonthRevenue IS NULL THEN 'No Prior Period'
        WHEN TotalRevenue > PreviousMonthRevenue THEN 'Growing'
        WHEN TotalRevenue < PreviousMonthRevenue THEN 'Declining'
        ELSE 'Stable'
    END AS GrowthClassification

FROM StoreGrowth

ORDER BY
    StoreID,
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
20. SALES CHANNEL PERFORMANCE
=============================================================================*/

WITH ChannelPerformance AS
(
    SELECT
        channel.ChannelID,
        channel.ChannelName,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.SalesChannels AS channel

    INNER JOIN dbo.Orders AS ord
        ON channel.ChannelID = ord.ChannelID

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        channel.ChannelID,
        channel.ChannelName
)
SELECT
    ChannelID,
    ChannelName,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        100.0 * TotalRevenue
        / NULLIF(SUM(TotalRevenue) OVER (), 0)
        AS DECIMAL(10,2)
    ) AS RevenueSharePct,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueShareDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM ChannelPerformance

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
21. MONTHLY CHANNEL MIX
=============================================================================*/

WITH MonthlyChannelPerformance AS
(
    SELECT
        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,

        channel.ChannelID,
        channel.ChannelName,

        SUM(item.NetSalesAmount)           AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.SalesChannels AS channel
        ON ord.ChannelID = channel.ChannelID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth,
        channel.ChannelID,
        channel.ChannelName
)
SELECT
    SalesYearMonth,
    ChannelName,
    TotalRevenue,

    CAST(
        100.0 * TotalRevenue
        / NULLIF(
            SUM(TotalRevenue) OVER
            (
                PARTITION BY SalesYear, SalesMonthNumber
            ),
            0
        )
        AS DECIMAL(10,2)
    ) AS MonthlyRevenueSharePct,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(
                SUM(TotalRevenue) OVER
                (
                    PARTITION BY SalesYear, SalesMonthNumber
                ),
                0
            )
            AS DECIMAL(10,2)
        ), '%'
    ) AS MonthlyRevenueShareDisplay

FROM MonthlyChannelPerformance

ORDER BY
    SalesYear,
    SalesMonthNumber,
    TotalRevenue DESC;
GO


/*=============================================================================
22. CHANNEL MONTH-OVER-MONTH GROWTH
=============================================================================*/

WITH MonthlyChannelPerformance AS
(
    SELECT
        channel.ChannelID,
        channel.ChannelName,

        cal.[Year]                          AS SalesYear,
        cal.MonthNumber                    AS SalesMonthNumber,
        cal.YearMonth                      AS SalesYearMonth,

        SUM(item.NetSalesAmount)           AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.SalesChannels AS channel
        ON ord.ChannelID = channel.ChannelID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        channel.ChannelID,
        channel.ChannelName,
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
ChannelGrowth AS
(
    SELECT
        ChannelID,
        ChannelName,
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,

        LAG(TotalRevenue) OVER
        (
            PARTITION BY ChannelID
            ORDER BY SalesYear, SalesMonthNumber
        ) AS PreviousMonthRevenue

    FROM MonthlyChannelPerformance
)
SELECT
    ChannelName,
    SalesYearMonth,
    TotalRevenue,
    PreviousMonthRevenue,

    CONCAT(
        CAST(
            100.0 * (TotalRevenue - PreviousMonthRevenue)
            / NULLIF(PreviousMonthRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueMoMGrowthDisplay

FROM ChannelGrowth

ORDER BY
    ChannelName,
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
23. DEPARTMENT PERFORMANCE
=============================================================================*/

WITH DepartmentPerformance AS
(
    SELECT
        department.DepartmentID,
        department.DepartmentName,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

    INNER JOIN dbo.Departments AS department
        ON category.DepartmentID = department.DepartmentID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        department.DepartmentID,
        department.DepartmentName
)
SELECT
    DepartmentID,
    DepartmentName,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueContributionDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM DepartmentPerformance

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
24. CATEGORY PERFORMANCE
=============================================================================*/

SELECT
    department.DepartmentName,
    category.CategoryID,
    category.CategoryName,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    COUNT(DISTINCT ord.CustomerID)          AS TotalCustomers,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Subcategories AS subcategory
    ON product.SubcategoryID = subcategory.SubcategoryID

INNER JOIN dbo.Categories AS category
    ON subcategory.CategoryID = category.CategoryID

INNER JOIN dbo.Departments AS department
    ON category.DepartmentID = department.DepartmentID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    department.DepartmentName,
    category.CategoryID,
    category.CategoryName

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
25. BRAND CONTRIBUTION
=============================================================================*/

WITH BrandPerformance AS
(
    SELECT
        brand.BrandID,
        brand.BrandName,
        brand.BrandTier,

        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Brands AS brand
        ON product.BrandID = brand.BrandID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        brand.BrandID,
        brand.BrandName,
        brand.BrandTier
)
SELECT
    BrandID,
    BrandName,
    BrandTier,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueContributionDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(SUM(TotalGrossProfit) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossProfitContributionDisplay,

    RANK() OVER
    (
        ORDER BY TotalRevenue DESC
    ) AS RevenueRank

FROM BrandPerformance

ORDER BY RevenueRank;
GO


/*=============================================================================
26. TOP 20 PRODUCTS - CORE OVERVIEW

Detailed Product Analytics:
10_product_analytics.sql
=============================================================================*/

SELECT TOP (20)
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName,
    subcategory.SubcategoryName,
    category.CategoryName,
    department.DepartmentName,

    COUNT(DISTINCT ord.OrderID)             AS TotalOrders,
    SUM(item.Quantity)                      AS TotalUnitsSold,
    SUM(item.NetSalesAmount)                AS TotalRevenue,
    SUM(item.GrossProfitAmount)             AS TotalGrossProfit,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS GrossMarginDisplay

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

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName,
    subcategory.SubcategoryName,
    category.CategoryName,
    department.DepartmentName

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
27. STORE REVENUE CONCENTRATION
=============================================================================*/

WITH StoreRevenue AS
(
    SELECT
        store.StoreID,
        store.StoreName,
        SUM(item.NetSalesAmount) AS TotalRevenue

    FROM dbo.Stores AS store

    INNER JOIN dbo.Orders AS ord
        ON store.StoreID = ord.StoreID

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        store.StoreID,
        store.StoreName
),
StoreContribution AS
(
    SELECT
        StoreID,
        StoreName,
        TotalRevenue,

        SUM(TotalRevenue) OVER () AS CompanyStoreRevenue,

        SUM(TotalRevenue) OVER
        (
            ORDER BY TotalRevenue DESC, StoreID
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS CumulativeRevenue

    FROM StoreRevenue
)
SELECT
    StoreID,
    StoreName,
    TotalRevenue,

    CAST(
        100.0 * TotalRevenue
        / NULLIF(CompanyStoreRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueContributionPct,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(CompanyStoreRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueContributionDisplay,

    CONCAT(
        CAST(
            100.0 * CumulativeRevenue
            / NULLIF(CompanyStoreRevenue, 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS CumulativeRevenueContributionDisplay

FROM StoreContribution

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
28. ORDER VALUE DISTRIBUTION
=============================================================================*/

WITH OrderValue AS
(
    SELECT
        ord.OrderID,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.OrderID
),
OrderValueClassification AS
(
    SELECT
        OrderID,
        OrderRevenue,

        CASE
            WHEN OrderRevenue < 100  THEN '< 100'
            WHEN OrderRevenue < 250  THEN '100 - 249'
            WHEN OrderRevenue < 500  THEN '250 - 499'
            WHEN OrderRevenue < 1000 THEN '500 - 999'
            WHEN OrderRevenue < 2500 THEN '1K - 2.49K'
            ELSE '2.5K+'
        END AS OrderValueBand,

        CASE
            WHEN OrderRevenue < 100  THEN 1
            WHEN OrderRevenue < 250  THEN 2
            WHEN OrderRevenue < 500  THEN 3
            WHEN OrderRevenue < 1000 THEN 4
            WHEN OrderRevenue < 2500 THEN 5
            ELSE 6
        END AS OrderValueBandSort

    FROM OrderValue
)
SELECT
    OrderValueBand,

    COUNT(*)                                AS TotalOrders,
    SUM(OrderRevenue)                       AS TotalRevenue,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS OrderShareDisplay,

    CONCAT(
        CAST(
            100.0 * SUM(OrderRevenue)
            / NULLIF(SUM(SUM(OrderRevenue)) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS RevenueShareDisplay

FROM OrderValueClassification

GROUP BY
    OrderValueBand,
    OrderValueBandSort

ORDER BY OrderValueBandSort;
GO


/*=============================================================================
29. BASKET SIZE SUMMARY
=============================================================================*/

WITH OrderBasket AS
(
    SELECT
        ord.OrderID,
        SUM(item.Quantity)                  AS BasketUnits,
        COUNT(item.OrderItemID)             AS BasketLines,
        COUNT(DISTINCT item.ProductID)      AS DistinctProducts,
        SUM(item.NetSalesAmount)            AS BasketRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.OrderID
)
SELECT
    COUNT(*)                                AS TotalCompletedOrders,

    CAST(
        AVG(BasketUnits * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageUnitsPerOrder,

    CAST(
        AVG(BasketLines * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageLinesPerOrder,

    CAST(
        AVG(DistinctProducts * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageDistinctProductsPerOrder,

    CAST(
        AVG(BasketRevenue)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    MIN(BasketRevenue) AS MinimumOrderValue,
    MAX(BasketRevenue) AS MaximumOrderValue

FROM OrderBasket;
GO


/*=============================================================================
30. ORDER STATUS DISTRIBUTION

Unlike commercial KPIs, this intentionally includes all order statuses.
=============================================================================*/

WITH OrderStatusSummary AS
(
    SELECT
        ord.OrderStatus,
        COUNT(*) AS TotalOrders
    FROM dbo.Orders AS ord
    GROUP BY ord.OrderStatus
)
SELECT
    OrderStatus,
    TotalOrders,

    CAST(
        100.0 * TotalOrders
        / NULLIF(SUM(TotalOrders) OVER (), 0)
        AS DECIMAL(10,2)
    ) AS OrderSharePct,

    CONCAT(
        CAST(
            100.0 * TotalOrders
            / NULLIF(SUM(TotalOrders) OVER (), 0)
            AS DECIMAL(10,2)
        ), '%'
    ) AS OrderShareDisplay

FROM OrderStatusSummary

ORDER BY TotalOrders DESC;
GO


/*=============================================================================
31. SALES BY ORDER HOUR

Business Question:
At what hours of the day does customer purchasing peak?

Grain:
One row per hour.
=============================================================================*/

WITH HourlyPerformance AS
(
    SELECT
        DATEPART(HOUR, ord.OrderDateTime)   AS OrderHour,

        COUNT(DISTINCT ord.OrderID)         AS TotalOrders,
        COUNT(DISTINCT ord.CustomerID)      AS TotalCustomers,
        SUM(item.Quantity)                  AS TotalUnitsSold,
        SUM(item.NetSalesAmount)            AS TotalRevenue,
        SUM(item.GrossProfitAmount)         AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY DATEPART(HOUR, ord.OrderDateTime)
)
SELECT
    OrderHour,
    TotalOrders,
    TotalCustomers,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        TotalRevenue / NULLIF(TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    RANK() OVER
    (
        ORDER BY TotalRevenue DESC
    ) AS RevenueRank

FROM HourlyPerformance

ORDER BY OrderHour;
GO


/*=============================================================================
32. CUSTOMER TYPE MONTHLY SALES
Business Question:
How much monthly revenue comes from first-time vs existing customers?

Definition:
New Customer = the customer's first completed order occurs in that month.

This is a core commercial overview. Detailed customer behavior remains in 09.
=============================================================================*/

WITH CompletedOrders AS
(
    SELECT
        ord.OrderID,
        ord.CustomerID,
        CAST(ord.OrderDateTime AS DATE) AS OrderDate

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
CustomerFirstPurchase AS
(
    SELECT
        CustomerID,
        MIN(OrderDate) AS FirstPurchaseDate
    FROM CompletedOrders
    GROUP BY CustomerID
),
OrderRevenue AS
(
    SELECT
        completedOrder.OrderID,
        completedOrder.CustomerID,
        completedOrder.OrderDate,
        SUM(item.NetSalesAmount) AS OrderRevenue

    FROM CompletedOrders AS completedOrder

    INNER JOIN dbo.OrderItems AS item
        ON completedOrder.OrderID = item.OrderID

    GROUP BY
        completedOrder.OrderID,
        completedOrder.CustomerID,
        completedOrder.OrderDate
)
SELECT
    cal.YearMonth AS SalesYearMonth,

    CASE
        WHEN YEAR(orderRevenue.OrderDate) = YEAR(firstPurchase.FirstPurchaseDate)
         AND MONTH(orderRevenue.OrderDate) = MONTH(firstPurchase.FirstPurchaseDate)
            THEN 'New Customer'
        ELSE 'Existing Customer'
    END AS CustomerType,

    COUNT(DISTINCT orderRevenue.CustomerID) AS TotalCustomers,
    COUNT(orderRevenue.OrderID)             AS TotalOrders,
    SUM(orderRevenue.OrderRevenue)          AS TotalRevenue

FROM OrderRevenue AS orderRevenue

INNER JOIN CustomerFirstPurchase AS firstPurchase
    ON orderRevenue.CustomerID = firstPurchase.CustomerID

INNER JOIN dbo.Calendar AS cal
    ON orderRevenue.OrderDate = cal.[Date]

GROUP BY
    cal.[Year],
    cal.MonthNumber,
    cal.YearMonth,

    CASE
        WHEN YEAR(orderRevenue.OrderDate) = YEAR(firstPurchase.FirstPurchaseDate)
         AND MONTH(orderRevenue.OrderDate) = MONTH(firstPurchase.FirstPurchaseDate)
            THEN 'New Customer'
        ELSE 'Existing Customer'
    END

ORDER BY
    cal.[Year],
    cal.MonthNumber,
    CustomerType;
GO


/*=============================================================================
33. SALES ANOMALY IDENTIFICATION

Purpose:
Flag suspicious commercial records for investigation.

Important:
These records are NOT automatically considered data errors.
=============================================================================*/

SELECT
    ord.OrderNumber,
    ord.OrderDateTime,

    item.OrderItemID,

    product.SKU,
    product.ProductName,

    item.Quantity,
    item.UnitListPrice,
    item.UnitSellingPrice,

    item.DiscountRate,

    CONCAT(
        CAST(
            item.DiscountRate * 100.0
            AS DECIMAL(10,2)
        ), '%'
    ) AS DiscountRateDisplay,

    item.NetSalesAmount,
    item.COGSAmount,
    item.GrossProfitAmount,

    CASE
        WHEN item.GrossProfitAmount < 0
            THEN 'Negative Gross Profit'

        WHEN item.DiscountRate >= 0.30
            THEN 'High Discount'

        WHEN item.Quantity >= 20
            THEN 'High Quantity'

        ELSE 'Normal'
    END AS AnomalyClassification

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

WHERE
    ord.OrderStatus = 'Completed'
    AND
    (
           item.GrossProfitAmount < 0
        OR item.DiscountRate >= 0.30
        OR item.Quantity >= 20
    )

ORDER BY
    item.GrossProfitAmount ASC,
    item.Quantity DESC;
GO


/*=============================================================================
END OF SCRIPT

06_analysis_queries.sql Coverage
--------------------------------
01. Executive Commercial Summary
02. Daily Sales
03. Weekly Sales
04. Monthly Sales
05. Quarterly Sales
06. Yearly Sales
07. Month-over-Month Growth
08. Quarter-over-Quarter Growth
09. Year-over-Year Growth
10. YTD Revenue / Profit
11. 7-Day / 30-Day Moving Average
12. Day-of-Week Performance
13. Weekday vs Weekend
14. UAE Public Holiday Analysis
15. Retail Season Analysis
16. Emirate Performance
17. Emirate Growth
18. Store Performance / Ranking / Productivity
19. Store Growth
20. Channel Performance
21. Channel Mix
22. Channel Growth
23. Department Performance
24. Category Performance
25. Brand Contribution
26. Top Products Overview
27. Store Revenue Concentration
28. Order Value Distribution
29. Basket Size
30. Order Status / Cancellation Distribution
31. Hourly Sales
32. New vs Existing Customer Revenue
33. Sales Anomaly Identification

Next Script:
07_rfm_analysis.sql
=============================================================================*/