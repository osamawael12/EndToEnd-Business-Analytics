/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 12_profitability_analysis.sql
Purpose      : Revenue, Margin, Discount, Returns and Profitability Analysis
Schema       : dbo

Business Rules
--------------
1. Commercial metrics use Completed orders only.
2. RevenueBeforeReturns = OrderItems.NetSalesAmount.
3. COGS = OrderItems.COGSAmount.
4. GrossProfitBeforeReturns = OrderItems.GrossProfitAmount.
5. Returns are aggregated separately before joining to sales.
6. RevenueAfterReturns = RevenueBeforeReturns - RefundAmount.
7. GrossProfitAfterRefunds is an analytical estimate:
      GrossProfitBeforeReturns - RefundAmount
   because the schema does not explicitly record returned inventory cost,
   write-off cost or cost recovery.
8. Gross Profit is not equivalent to accounting net profit.
9. Shipping fees and marketing costs are shown separately where relevant.
10. Transaction-level cost is used instead of current Product cost.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. COMPANY PROFITABILITY SUMMARY

Business Question:
What is company-level revenue, COGS, gross profit and margin before returns?

Grain:
One row.
=============================================================================*/

WITH ProfitabilityMetrics AS
(
    SELECT
        COUNT(DISTINCT ord.OrderID)
            AS TotalCompletedOrders,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.GrossSalesAmount)
            AS TotalGrossSales,

        SUM(item.DiscountAmount)
            AS TotalDiscountAmount,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    TotalCompletedOrders,
    TotalUnitsSold,
    TotalGrossSales,
    TotalDiscountAmount,
    RevenueBeforeReturns,
    TotalCOGS,
    GrossProfitBeforeReturns,

    CAST(
        100.0 * TotalDiscountAmount
        / NULLIF(TotalGrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 * TotalDiscountAmount
            / NULLIF(TotalGrossSales, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS EffectiveDiscountRateDisplay,

    CAST(
        100.0 * GrossProfitBeforeReturns
        / NULLIF(RevenueBeforeReturns, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * GrossProfitBeforeReturns
            / NULLIF(RevenueBeforeReturns, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay,

    CASE
        WHEN ABS(RevenueBeforeReturns) >= 1000000000
            THEN CONCAT(
                CAST(RevenueBeforeReturns / 1000000000.0 AS DECIMAL(10,2)),
                'B'
            )
        WHEN ABS(RevenueBeforeReturns) >= 1000000
            THEN CONCAT(
                CAST(RevenueBeforeReturns / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )
        WHEN ABS(RevenueBeforeReturns) >= 1000
            THEN CONCAT(
                CAST(RevenueBeforeReturns / 1000.0 AS DECIMAL(10,2)),
                'K'
            )
        ELSE CAST(
            CAST(RevenueBeforeReturns AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS RevenueDisplay,

    CASE
        WHEN ABS(GrossProfitBeforeReturns) >= 1000000000
            THEN CONCAT(
                CAST(GrossProfitBeforeReturns / 1000000000.0 AS DECIMAL(10,2)),
                'B'
            )
        WHEN ABS(GrossProfitBeforeReturns) >= 1000000
            THEN CONCAT(
                CAST(GrossProfitBeforeReturns / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )
        WHEN ABS(GrossProfitBeforeReturns) >= 1000
            THEN CONCAT(
                CAST(GrossProfitBeforeReturns / 1000.0 AS DECIMAL(10,2)),
                'K'
            )
        ELSE CAST(
            CAST(GrossProfitBeforeReturns AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS GrossProfitDisplay

FROM ProfitabilityMetrics;
GO


/*=============================================================================
2. COMPANY RETURN-ADJUSTED PROFITABILITY

Business Question:
How do recorded refunds affect company revenue and gross profit?

Important:
GrossProfitAfterRefunds is an analytical estimate, not accounting net profit.
=============================================================================*/

WITH SalesSummary AS
(
    SELECT
        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ReturnSummary AS
(
    SELECT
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
)
SELECT
    sales.TotalUnitsSold,

    COALESCE(returns.TotalReturnedUnits, 0)
        AS TotalReturnedUnits,

    CAST(
        100.0 * COALESCE(returns.TotalReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    CONCAT(
        CAST(
            100.0 * COALESCE(returns.TotalReturnedUnits, 0)
            / NULLIF(sales.TotalUnitsSold, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS UnitReturnRateDisplay,

    sales.RevenueBeforeReturns,

    COALESCE(returns.TotalRefundAmount, 0)
        AS TotalRefundAmount,

    sales.RevenueBeforeReturns
        - COALESCE(returns.TotalRefundAmount, 0)
        AS RevenueAfterReturns,

    sales.TotalCOGS,

    sales.GrossProfitBeforeReturns,

    sales.GrossProfitBeforeReturns
        - COALESCE(returns.TotalRefundAmount, 0)
        AS GrossProfitAfterRefundsEstimate,

    CAST(
        100.0 * COALESCE(returns.TotalRefundAmount, 0)
        / NULLIF(sales.RevenueBeforeReturns, 0)
        AS DECIMAL(10,2)
    ) AS RefundToRevenuePct,

    CONCAT(
        CAST(
            100.0 * COALESCE(returns.TotalRefundAmount, 0)
            / NULLIF(sales.RevenueBeforeReturns, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RefundToRevenueDisplay,

    CAST(
        100.0 * (
            sales.GrossProfitBeforeReturns
            - COALESCE(returns.TotalRefundAmount, 0)
        )
        / NULLIF(
            sales.RevenueBeforeReturns
            - COALESCE(returns.TotalRefundAmount, 0),
            0
        )
        AS DECIMAL(10,2)
    ) AS EstimatedPostRefundMarginPct

FROM SalesSummary AS sales

CROSS JOIN ReturnSummary AS returns;
GO


/*=============================================================================
3. MONTHLY PROFITABILITY TREND
=============================================================================*/

SELECT
    cal.[Year] AS SalesYear,
    cal.MonthNumber AS SalesMonthNumber,
    cal.MonthName AS SalesMonthName,
    cal.YearMonth AS SalesYearMonth,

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
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ),
        '%'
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
4. MONTHLY GROSS PROFIT GROWTH

Technique:
LAG()
=============================================================================*/

WITH MonthlyProfitability AS
(
    SELECT
        cal.[Year] AS SalesYear,
        cal.MonthNumber AS SalesMonthNumber,
        cal.YearMonth AS SalesYearMonth,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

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
ProfitComparison AS
(
    SELECT
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,
        TotalGrossProfit,

        LAG(TotalGrossProfit) OVER
        (
            ORDER BY
                SalesYear,
                SalesMonthNumber
        ) AS PreviousMonthGrossProfit

    FROM MonthlyProfitability
)
SELECT
    SalesYearMonth,
    TotalRevenue,
    TotalGrossProfit,
    PreviousMonthGrossProfit,

    CAST(
        100.0 * (
            TotalGrossProfit - PreviousMonthGrossProfit
        )
        / NULLIF(PreviousMonthGrossProfit, 0)
        AS DECIMAL(10,2)
    ) AS GrossProfitMoMGrowthPct,

    CONCAT(
        CAST(
            100.0 * (
                TotalGrossProfit - PreviousMonthGrossProfit
            )
            / NULLIF(PreviousMonthGrossProfit, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossProfitMoMGrowthDisplay

FROM ProfitComparison

ORDER BY
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
5. DISCOUNT BAND PROFITABILITY

Business Question:
How do revenue and margin behave at different transaction discount levels?

Grain:
One row per discount band.
=============================================================================*/

WITH DiscountClassification AS
(
    SELECT
        item.OrderItemID,
        item.Quantity,
        item.GrossSalesAmount,
        item.DiscountAmount,
        item.NetSalesAmount,
        item.COGSAmount,
        item.GrossProfitAmount,

        CASE
            WHEN item.DiscountRate = 0
                THEN 'No Discount'

            WHEN item.DiscountRate <= 0.05
                THEN '0-5%'

            WHEN item.DiscountRate <= 0.10
                THEN '5-10%'

            WHEN item.DiscountRate <= 0.20
                THEN '10-20%'

            WHEN item.DiscountRate <= 0.30
                THEN '20-30%'

            ELSE '30%+'
        END AS DiscountBand,

        CASE
            WHEN item.DiscountRate = 0 THEN 1
            WHEN item.DiscountRate <= 0.05 THEN 2
            WHEN item.DiscountRate <= 0.10 THEN 3
            WHEN item.DiscountRate <= 0.20 THEN 4
            WHEN item.DiscountRate <= 0.30 THEN 5
            ELSE 6
        END AS DiscountBandSort

    FROM dbo.OrderItems AS item

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    DiscountBand,

    COUNT(*) AS OrderItemRows,

    SUM(Quantity) AS TotalUnitsSold,
    SUM(GrossSalesAmount) AS TotalGrossSales,
    SUM(DiscountAmount) AS TotalDiscountAmount,
    SUM(NetSalesAmount) AS TotalRevenue,
    SUM(COGSAmount) AS TotalCOGS,
    SUM(GrossProfitAmount) AS TotalGrossProfit,

    CAST(
        100.0 * SUM(DiscountAmount)
        / NULLIF(SUM(GrossSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CAST(
        100.0 * SUM(GrossProfitAmount)
        / NULLIF(SUM(NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(GrossProfitAmount)
            / NULLIF(SUM(NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay,

    CONCAT(
        CAST(
            100.0 * SUM(NetSalesAmount)
            / NULLIF(SUM(SUM(NetSalesAmount)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueContributionDisplay

FROM DiscountClassification

GROUP BY
    DiscountBand,
    DiscountBandSort

ORDER BY DiscountBandSort;
GO


/*=============================================================================
6. MARGIN BAND ANALYSIS

Business Question:
How much revenue is generated by high-, medium-, low-, and negative-margin
transaction lines?

Line Margin:
GrossProfitAmount / NetSalesAmount
=============================================================================*/

WITH MarginClassification AS
(
    SELECT
        item.OrderItemID,
        item.Quantity,
        item.NetSalesAmount,
        item.GrossProfitAmount,

        CASE
            WHEN item.GrossProfitAmount < 0
                THEN 'Negative Margin'

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.10
                THEN '0-10% Margin'

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.20
                THEN '10-20% Margin'

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.30
                THEN '20-30% Margin'

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.40
                THEN '30-40% Margin'

            ELSE '40%+ Margin'
        END AS MarginBand,

        CASE
            WHEN item.GrossProfitAmount < 0 THEN 1

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.10
                THEN 2

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.20
                THEN 3

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.30
                THEN 4

            WHEN
                1.0 * item.GrossProfitAmount
                / NULLIF(item.NetSalesAmount, 0) < 0.40
                THEN 5

            ELSE 6
        END AS MarginBandSort

    FROM dbo.OrderItems AS item

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    MarginBand,

    COUNT(*) AS OrderItemRows,
    SUM(Quantity) AS TotalUnitsSold,
    SUM(NetSalesAmount) AS TotalRevenue,
    SUM(GrossProfitAmount) AS TotalGrossProfit,

    CAST(
        100.0 * SUM(GrossProfitAmount)
        / NULLIF(SUM(NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * SUM(NetSalesAmount)
            / NULLIF(SUM(SUM(NetSalesAmount)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueShareDisplay

FROM MarginClassification

GROUP BY
    MarginBand,
    MarginBandSort

ORDER BY MarginBandSort;
GO


/*=============================================================================
7. PRODUCT PROFITABILITY RANKING
=============================================================================*/

WITH ProductProfitability AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        product.ProductID,
        product.SKU,
        product.ProductName
)
SELECT
    ProductID,
    SKU,
    ProductName,
    TotalUnitsSold,
    TotalRevenue,
    TotalCOGS,
    TotalGrossProfit,

    CAST(
        100.0 * TotalGrossProfit
        / NULLIF(TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    RANK() OVER
    (
        ORDER BY TotalGrossProfit DESC
    ) AS GrossProfitRank,

    RANK() OVER
    (
        ORDER BY
            1.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0) DESC
    ) AS GrossMarginRank

FROM ProductProfitability

ORDER BY GrossProfitRank;
GO


/*=============================================================================
8. PRODUCT RETURN-ADJUSTED PROFITABILITY

Important:
GrossProfitAfterRefundsEstimate subtracts refund value but does not model
inventory cost recovery or write-off.
=============================================================================*/

WITH ProductSales AS
(
    SELECT
        item.ProductID,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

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
            AS ReturnedUnits,

        SUM(ret.RefundAmount)
            AS RefundAmount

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

    sales.TotalUnitsSold,

    COALESCE(returns.ReturnedUnits, 0)
        AS ReturnedUnits,

    CAST(
        100.0 * COALESCE(returns.ReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    sales.RevenueBeforeReturns,

    COALESCE(returns.RefundAmount, 0)
        AS RefundAmount,

    sales.RevenueBeforeReturns
        - COALESCE(returns.RefundAmount, 0)
        AS RevenueAfterReturns,

    sales.GrossProfitBeforeReturns,

    sales.GrossProfitBeforeReturns
        - COALESCE(returns.RefundAmount, 0)
        AS GrossProfitAfterRefundsEstimate,

    CAST(
        100.0 * (
            sales.GrossProfitBeforeReturns
            - COALESCE(returns.RefundAmount, 0)
        )
        / NULLIF(
            sales.RevenueBeforeReturns
            - COALESCE(returns.RefundAmount, 0),
            0
        )
        AS DECIMAL(10,2)
    ) AS EstimatedPostRefundMarginPct

FROM ProductSales AS sales

INNER JOIN dbo.Products AS product
    ON sales.ProductID = product.ProductID

LEFT JOIN ProductReturns AS returns
    ON sales.ProductID = returns.ProductID

ORDER BY
    GrossProfitAfterRefundsEstimate DESC;
GO


/*=============================================================================
9. HIGH REVENUE / HIGH RETURNS / WEAK PROFITABILITY

Business Question:
Which commercially important products lose substantial value through refunds?

Method:
Revenue >= average product revenue
and return rate above average product return rate.
=============================================================================*/

WITH ProductSales AS
(
    SELECT
        item.ProductID,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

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
            AS ReturnedUnits,

        SUM(ret.RefundAmount)
            AS RefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
ProductMetrics AS
(
    SELECT
        sales.ProductID,
        sales.TotalUnitsSold,
        sales.RevenueBeforeReturns,
        sales.GrossProfitBeforeReturns,

        COALESCE(returns.ReturnedUnits, 0)
            AS ReturnedUnits,

        COALESCE(returns.RefundAmount, 0)
            AS RefundAmount,

        100.0 * COALESCE(returns.ReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
            AS UnitReturnRatePct,

        sales.GrossProfitBeforeReturns
        - COALESCE(returns.RefundAmount, 0)
            AS GrossProfitAfterRefundsEstimate

    FROM ProductSales AS sales

    LEFT JOIN ProductReturns AS returns
        ON sales.ProductID = returns.ProductID
),
Benchmarks AS
(
    SELECT
        AVG(RevenueBeforeReturns)
            AS AverageProductRevenue,

        AVG(UnitReturnRatePct)
            AS AverageProductReturnRatePct

    FROM ProductMetrics
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    metrics.TotalUnitsSold,
    metrics.ReturnedUnits,

    CAST(
        metrics.UnitReturnRatePct
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    metrics.RevenueBeforeReturns,
    metrics.RefundAmount,

    metrics.GrossProfitBeforeReturns,
    metrics.GrossProfitAfterRefundsEstimate,

    CASE
        WHEN metrics.GrossProfitAfterRefundsEstimate < 0
            THEN 'Critical'

        WHEN
            metrics.GrossProfitAfterRefundsEstimate
            < metrics.GrossProfitBeforeReturns * 0.50
            THEN 'High Profit Leakage'

        ELSE 'Review'
    END AS ProfitabilityRisk

FROM ProductMetrics AS metrics

CROSS JOIN Benchmarks AS benchmark

INNER JOIN dbo.Products AS product
    ON metrics.ProductID = product.ProductID

WHERE
    metrics.RevenueBeforeReturns
        >= benchmark.AverageProductRevenue

    AND metrics.UnitReturnRatePct
        > benchmark.AverageProductReturnRatePct

ORDER BY
    metrics.GrossProfitAfterRefundsEstimate ASC,
    metrics.RevenueBeforeReturns DESC;
GO


/*=============================================================================
10. CATEGORY PROFITABILITY
=============================================================================*/

SELECT
    department.DepartmentName,
    category.CategoryID,
    category.CategoryName,

    SUM(item.Quantity)
        AS TotalUnitsSold,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.COGSAmount)
        AS TotalCOGS,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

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
        ),
        '%'
    ) AS GrossMarginDisplay,

    RANK() OVER
    (
        ORDER BY SUM(item.GrossProfitAmount) DESC
    ) AS GrossProfitRank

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

ORDER BY GrossProfitRank;
GO


/*=============================================================================
11. BRAND PROFITABILITY
=============================================================================*/

SELECT
    brand.BrandID,
    brand.BrandName,
    brand.BrandTier,

    SUM(item.Quantity)
        AS TotalUnitsSold,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    RANK() OVER
    (
        ORDER BY SUM(item.GrossProfitAmount) DESC
    ) AS GrossProfitRank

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

ORDER BY GrossProfitRank;
GO


/*=============================================================================
12. STORE PROFITABILITY
=============================================================================*/

SELECT
    store.StoreID,
    store.StoreName,
    emirate.EmirateName,
    store.StoreSizeSqM,

    COUNT(DISTINCT ord.OrderID)
        AS TotalOrders,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        SUM(item.GrossProfitAmount)
        / NULLIF(store.StoreSizeSqM, 0)
        AS DECIMAL(18,2)
    ) AS GrossProfitPerSquareMeter,

    RANK() OVER
    (
        ORDER BY SUM(item.GrossProfitAmount) DESC
    ) AS GrossProfitRank,

    RANK() OVER
    (
        ORDER BY
            SUM(item.GrossProfitAmount)
            / NULLIF(store.StoreSizeSqM, 0) DESC
    ) AS ProfitProductivityRank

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
    emirate.EmirateName,
    store.StoreSizeSqM

ORDER BY GrossProfitRank;
GO


/*=============================================================================
13. SALES CHANNEL PROFITABILITY
=============================================================================*/

WITH ChannelProfitability AS
(
    SELECT
        channel.ChannelID,
        channel.ChannelName,

        COUNT(DISTINCT ord.OrderID)
            AS TotalOrders,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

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
    TotalRevenue,
    TotalCOGS,
    TotalGrossProfit,

    CAST(
        100.0 * TotalGrossProfit
        / NULLIF(TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(TotalRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay,

    CONCAT(
        CAST(
            100.0 * TotalGrossProfit
            / NULLIF(SUM(TotalGrossProfit) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossProfitContributionDisplay

FROM ChannelProfitability

ORDER BY TotalGrossProfit DESC;
GO


/*=============================================================================
14. BILLING EMIRATE PROFITABILITY
=============================================================================*/

SELECT
    emirate.EmirateID,
    emirate.EmirateName,

    COUNT(DISTINCT ord.OrderID)
        AS TotalOrders,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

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
        ),
        '%'
    ) AS GrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Emirates AS emirate
    ON ord.BillingEmirateID = emirate.EmirateID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    emirate.EmirateID,
    emirate.EmirateName

ORDER BY TotalGrossProfit DESC;
GO


/*=============================================================================
15. NEGATIVE GROSS PROFIT TRANSACTION LINES

Business Question:
Which completed transaction lines generated negative recorded gross profit?
=============================================================================*/

SELECT
    ord.OrderID,
    ord.OrderNumber,
    ord.OrderDateTime,

    item.OrderItemID,

    product.ProductID,
    product.SKU,
    product.ProductName,

    item.Quantity,
    item.UnitListPrice,
    item.UnitSellingPrice,
    item.UnitCost,
    item.DiscountRate,

    CONCAT(
        CAST(
            100.0 * item.DiscountRate
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS DiscountRateDisplay,

    item.NetSalesAmount,
    item.COGSAmount,
    item.GrossProfitAmount,

    CAST(
        100.0 * item.GrossProfitAmount
        / NULLIF(item.NetSalesAmount, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

WHERE
    ord.OrderStatus = 'Completed'
    AND item.GrossProfitAmount < 0

ORDER BY
    item.GrossProfitAmount ASC;
GO


/*=============================================================================
16. NEGATIVE-MARGIN PRODUCT SUMMARY
=============================================================================*/

SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    COUNT(item.OrderItemID)
        AS NegativeMarginLines,

    SUM(item.Quantity)
        AS NegativeMarginUnits,

    SUM(item.NetSalesAmount)
        AS NegativeMarginRevenue,

    SUM(item.GrossProfitAmount)
        AS NegativeGrossProfit,

    MIN(item.GrossProfitAmount)
        AS WorstLineGrossProfit

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

WHERE
    ord.OrderStatus = 'Completed'
    AND item.GrossProfitAmount < 0

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName

ORDER BY NegativeGrossProfit ASC;
GO


/*=============================================================================
17. DISCOUNT AND MARGIN RELATIONSHIP

Business Question:
Does margin differ across discount bands?

Interpretation:
Descriptive association only.
=============================================================================*/

WITH DiscountBandData AS
(
    SELECT
        CASE
            WHEN item.DiscountRate = 0
                THEN 'No Discount'

            WHEN item.DiscountRate <= 0.05
                THEN '0-5%'

            WHEN item.DiscountRate <= 0.10
                THEN '5-10%'

            WHEN item.DiscountRate <= 0.20
                THEN '10-20%'

            WHEN item.DiscountRate <= 0.30
                THEN '20-30%'

            ELSE '30%+'
        END AS DiscountBand,

        CASE
            WHEN item.DiscountRate = 0 THEN 1
            WHEN item.DiscountRate <= 0.05 THEN 2
            WHEN item.DiscountRate <= 0.10 THEN 3
            WHEN item.DiscountRate <= 0.20 THEN 4
            WHEN item.DiscountRate <= 0.30 THEN 5
            ELSE 6
        END AS DiscountBandSort,

        item.NetSalesAmount,
        item.GrossProfitAmount,
        item.Quantity

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    DiscountBand,

    COUNT(*) AS OrderItemRows,

    SUM(Quantity) AS TotalUnits,

    SUM(NetSalesAmount) AS TotalRevenue,

    SUM(GrossProfitAmount) AS TotalGrossProfit,

    CAST(
        AVG(
            100.0 * GrossProfitAmount
            / NULLIF(NetSalesAmount, 0)
        )
        AS DECIMAL(10,2)
    ) AS AverageLineMarginPct,

    CAST(
        100.0 * SUM(GrossProfitAmount)
        / NULLIF(SUM(NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS WeightedGrossMarginPct

FROM DiscountBandData

GROUP BY
    DiscountBand,
    DiscountBandSort

ORDER BY DiscountBandSort;
GO


/*=============================================================================
18. GROSS PROFIT CONTRIBUTION - PRODUCTS

Business Question:
How concentrated is company gross profit among products?
=============================================================================*/

WITH ProductProfit AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        product.ProductID,
        product.SKU,
        product.ProductName
),
ProfitContribution AS
(
    SELECT
        ProductID,
        SKU,
        ProductName,
        TotalGrossProfit,

        ROW_NUMBER() OVER
        (
            ORDER BY
                TotalGrossProfit DESC,
                ProductID
        ) AS GrossProfitRank,

        SUM(TotalGrossProfit) OVER ()
            AS CompanyGrossProfit,

        SUM(TotalGrossProfit) OVER
        (
            ORDER BY
                TotalGrossProfit DESC,
                ProductID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeGrossProfit

    FROM ProductProfit
)
SELECT
    ProductID,
    SKU,
    ProductName,
    GrossProfitRank,
    TotalGrossProfit,

    CAST(
        100.0 * TotalGrossProfit
        / NULLIF(CompanyGrossProfit, 0)
        AS DECIMAL(10,4)
    ) AS GrossProfitContributionPct,

    CONCAT(
        CAST(
            100.0 * CumulativeGrossProfit
            / NULLIF(CompanyGrossProfit, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CumulativeGrossProfitDisplay

FROM ProfitContribution

ORDER BY GrossProfitRank;
GO


/*=============================================================================
19. CAMPAIGN PROFITABILITY AFTER MARKETING COST

Important:
Still not accounting net profit.
=============================================================================*/

WITH CampaignCommercialPerformance AS
(
    SELECT
        campaign.CampaignID,
        campaign.CampaignName,
        campaign.CampaignCost,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

        COALESCE(SUM(item.NetSalesAmount), 0)
            AS AttributedRevenue,

        COALESCE(SUM(item.GrossProfitAmount), 0)
            AS AttributedGrossProfit

    FROM dbo.MarketingCampaigns AS campaign

    LEFT JOIN dbo.Orders AS ord
        ON campaign.CampaignID = ord.CampaignID
       AND ord.OrderStatus = 'Completed'

    LEFT JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    GROUP BY
        campaign.CampaignID,
        campaign.CampaignName,
        campaign.CampaignCost
)
SELECT
    CampaignID,
    CampaignName,

    CampaignCost,
    AttributedOrders,
    AttributedRevenue,
    AttributedGrossProfit,

    AttributedGrossProfit - CampaignCost
        AS ContributionAfterMarketingCost,

    CONCAT(
        CAST(
            100.0 * (
                AttributedGrossProfit - CampaignCost
            )
            / NULLIF(CampaignCost, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS AttributedROMIDisplay

FROM CampaignCommercialPerformance

ORDER BY
    ContributionAfterMarketingCost DESC;
GO


/*=============================================================================
20. SHIPPING FEE CONTEXT

Business Question:
What recorded shipping fees exist relative to e-commerce order revenue?

Important:
ShippingFee is not automatically treated as revenue or expense because the
business/accounting meaning is not explicitly defined in the schema.

Shipments are aggregated to OrderID before joining to order revenue.
=============================================================================*/

WITH OrderRevenue AS
(
    SELECT
        ord.OrderID,
        ord.ChannelID,

        SUM(item.NetSalesAmount)
            AS OrderRevenue,

        SUM(item.GrossProfitAmount)
            AS OrderGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.ChannelID
),
OrderShipping AS
(
    SELECT
        shipment.OrderID,

        SUM(shipment.ShippingFee)
            AS RecordedShippingFee,

        COUNT(*) AS ShipmentCount

    FROM dbo.Shipments AS shipment

    GROUP BY shipment.OrderID
)
SELECT
    channel.ChannelName,

    COUNT(DISTINCT revenue.OrderID)
        AS OrdersWithRevenue,

    SUM(revenue.OrderRevenue)
        AS TotalRevenue,

    SUM(revenue.OrderGrossProfit)
        AS TotalGrossProfit,

    SUM(
        COALESCE(shipping.RecordedShippingFee, 0)
    ) AS RecordedShippingFees,

    SUM(
        COALESCE(shipping.ShipmentCount, 0)
    ) AS TotalShipments

FROM OrderRevenue AS revenue

INNER JOIN dbo.SalesChannels AS channel
    ON revenue.ChannelID = channel.ChannelID

LEFT JOIN OrderShipping AS shipping
    ON revenue.OrderID = shipping.OrderID

GROUP BY channel.ChannelName

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
21. PROFITABILITY WATERFALL

Business Question:
How does gross sales flow through discount, COGS and refunds?

This is an analytical commercial waterfall, not a full income statement.
=============================================================================*/

WITH SalesTotals AS
(
    SELECT
        SUM(item.GrossSalesAmount)
            AS GrossSales,

        SUM(item.DiscountAmount)
            AS DiscountAmount,

        SUM(item.NetSalesAmount)
            AS NetSalesBeforeReturns,

        SUM(item.COGSAmount)
            AS COGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ReturnTotals AS
(
    SELECT
        COALESCE(SUM(ret.RefundAmount), 0)
            AS RefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    sales.GrossSales,
    sales.DiscountAmount,
    sales.NetSalesBeforeReturns,
    returns.RefundAmount,

    sales.NetSalesBeforeReturns
        - returns.RefundAmount
        AS RevenueAfterReturns,

    sales.COGS,
    sales.GrossProfitBeforeReturns,

    sales.GrossProfitBeforeReturns
        - returns.RefundAmount
        AS GrossProfitAfterRefundsEstimate

FROM SalesTotals AS sales

CROSS JOIN ReturnTotals AS returns;
GO


/*=============================================================================
22. PROFIT LEAKAGE SUMMARY

Business Question:
Where is recorded commercial value being reduced?

Components:
- Discounts
- Refunds
- Negative gross-profit lines

Important:
These components should not simply be added together as accounting loss.
The result provides management context.
=============================================================================*/

WITH SalesMetrics AS
(
    SELECT
        SUM(item.GrossSalesAmount)
            AS GrossSales,

        SUM(item.DiscountAmount)
            AS DiscountAmount,

        SUM(item.NetSalesAmount)
            AS NetSales,

        SUM(
            CASE
                WHEN item.GrossProfitAmount < 0
                    THEN ABS(item.GrossProfitAmount)
                ELSE 0
            END
        ) AS NegativeMarginMagnitude

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ReturnMetrics AS
(
    SELECT
        COALESCE(SUM(ret.RefundAmount), 0)
            AS RefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    sales.GrossSales,
    sales.DiscountAmount,

    CONCAT(
        CAST(
            100.0 * sales.DiscountAmount
            / NULLIF(sales.GrossSales, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS DiscountToGrossSalesDisplay,

    returns.RefundAmount,

    CONCAT(
        CAST(
            100.0 * returns.RefundAmount
            / NULLIF(sales.NetSales, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RefundToNetSalesDisplay,

    sales.NegativeMarginMagnitude

FROM SalesMetrics AS sales

CROSS JOIN ReturnMetrics AS returns;
GO


/*=============================================================================
23. ORDER-LEVEL PROFITABILITY

Business Question:
Which completed orders are most and least profitable?

Grain:
One row per completed order.
=============================================================================*/

SELECT
    ord.OrderID,
    ord.OrderNumber,
    ord.OrderDateTime,
    ord.CustomerID,

    channel.ChannelName,

    SUM(item.Quantity)
        AS TotalUnits,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.COGSAmount)
        AS TotalCOGS,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CASE
        WHEN SUM(item.GrossProfitAmount) < 0
            THEN 'Loss-Making Order'

        WHEN
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0) < 10
            THEN 'Low Margin Order'

        ELSE 'Positive Margin Order'
    END AS OrderProfitabilityClassification

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.SalesChannels AS channel
    ON ord.ChannelID = channel.ChannelID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    ord.OrderID,
    ord.OrderNumber,
    ord.OrderDateTime,
    ord.CustomerID,
    channel.ChannelName

ORDER BY TotalGrossProfit ASC;
GO


/*=============================================================================
24. PROFITABILITY VALIDATION

Expected:
Gross Profit should reconcile to:
Net Sales - COGS

This checks stored transaction economics.
=============================================================================*/

WITH StoredMetrics AS
(
    SELECT
        SUM(item.NetSalesAmount)
            AS TotalNetSales,

        SUM(item.COGSAmount)
            AS TotalCOGS,

        SUM(item.GrossProfitAmount)
            AS StoredGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    TotalNetSales,
    TotalCOGS,
    StoredGrossProfit,

    TotalNetSales - TotalCOGS
        AS CalculatedGrossProfit,

    StoredGrossProfit
        - (TotalNetSales - TotalCOGS)
        AS GrossProfitDifference,

    CASE
        WHEN
            ABS(
                StoredGrossProfit
                - (TotalNetSales - TotalCOGS)
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProfitabilityValidationStatus

FROM StoredMetrics;
GO


/*=============================================================================
25. ORDER ITEM FINANCIAL CONSISTENCY

Purpose:
Identify transaction lines where stored commercial values do not reconcile.

Expected:
GrossSalesAmount ≈ Quantity * UnitListPrice
NetSalesAmount ≈ GrossSalesAmount - DiscountAmount
COGSAmount ≈ Quantity * UnitCost
GrossProfitAmount ≈ NetSalesAmount - COGSAmount

Tolerance:
0.01 currency units.
=============================================================================*/

SELECT
    item.OrderItemID,
    item.OrderID,
    item.ProductID,

    item.Quantity,
    item.UnitListPrice,
    item.UnitSellingPrice,
    item.UnitCost,

    item.GrossSalesAmount,
    item.DiscountAmount,
    item.NetSalesAmount,
    item.COGSAmount,
    item.GrossProfitAmount,

    CAST(
        item.Quantity * item.UnitListPrice
        AS DECIMAL(18,2)
    ) AS CalculatedGrossSales,

    CAST(
        item.GrossSalesAmount
        - item.DiscountAmount
        AS DECIMAL(18,2)
    ) AS CalculatedNetSales,

    CAST(
        item.Quantity * item.UnitCost
        AS DECIMAL(18,2)
    ) AS CalculatedCOGS,

    CAST(
        item.NetSalesAmount
        - item.COGSAmount
        AS DECIMAL(18,2)
    ) AS CalculatedGrossProfit,

    CASE
        WHEN
            ABS(
                item.GrossSalesAmount
                - (item.Quantity * item.UnitListPrice)
            ) > 0.01
            THEN 'Gross Sales Mismatch'

        WHEN
            ABS(
                item.NetSalesAmount
                - (
                    item.GrossSalesAmount
                    - item.DiscountAmount
                )
            ) > 0.01
            THEN 'Net Sales Mismatch'

        WHEN
            ABS(
                item.COGSAmount
                - (item.Quantity * item.UnitCost)
            ) > 0.01
            THEN 'COGS Mismatch'

        WHEN
            ABS(
                item.GrossProfitAmount
                - (
                    item.NetSalesAmount
                    - item.COGSAmount
                )
            ) > 0.01
            THEN 'Gross Profit Mismatch'

        ELSE 'PASS'
    END AS FinancialConsistencyStatus

FROM dbo.OrderItems AS item

WHERE
       ABS(
           item.GrossSalesAmount
           - (item.Quantity * item.UnitListPrice)
       ) > 0.01

    OR ABS(
           item.NetSalesAmount
           - (
               item.GrossSalesAmount
               - item.DiscountAmount
           )
       ) > 0.01

    OR ABS(
           item.COGSAmount
           - (item.Quantity * item.UnitCost)
       ) > 0.01

    OR ABS(
           item.GrossProfitAmount
           - (
               item.NetSalesAmount
               - item.COGSAmount
           )
       ) > 0.01

ORDER BY item.OrderItemID;
GO


/*=============================================================================
END OF SCRIPT

12_profitability_analysis.sql Coverage
--------------------------------------
01. Company Profitability Summary
02. Return-Adjusted Company Profitability
03. Monthly Profitability Trend
04. Monthly Gross Profit Growth
05. Discount Band Profitability
06. Margin Band Analysis
07. Product Profitability Ranking
08. Product Return-Adjusted Profitability
09. High Revenue / High Return Risk
10. Category Profitability
11. Brand Profitability
12. Store Profitability
13. Channel Profitability
14. Emirate Profitability
15. Negative-Margin Transaction Lines
16. Negative-Margin Product Summary
17. Discount vs Margin Relationship
18. Product Gross-Profit Contribution
19. Campaign Profitability after Marketing Cost
20. Shipping Fee Context
21. Commercial Profitability Waterfall
22. Profit Leakage Summary
23. Order-Level Profitability
24. Gross-Profit Validation
25. OrderItem Financial Consistency

Important Interpretation
------------------------
- Gross profit is not accounting net profit.
- RevenueAfterReturns = recorded revenue less recorded refunds.
- GrossProfitAfterRefundsEstimate is intentionally labeled as an estimate.
- Returned inventory cost recovery cannot be calculated reliably from the
  current schema.
- Recorded ShippingFee is not assumed to be revenue or expense without an
  approved KPI definition.
- Attributed campaign performance is not causal incremental performance.

Next Script:
13_views.sql
=============================================================================*/