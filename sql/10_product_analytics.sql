/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 10_product_analytics.sql
Purpose      : Product, Brand, Category, Returns, Growth and Basket Analysis
Schema       : dbo

Business Rules
--------------
1. Commercial sales metrics use Completed orders only.
2. Revenue = OrderItems.NetSalesAmount before returns.
3. Gross Profit = OrderItems.GrossProfitAmount before returns.
4. Transaction-level UnitCost and selling values are used.
5. Returns are aggregated separately before joining to product sales.
6. Cancelled orders are excluded from product commercial KPIs.
7. Basket pairs use distinct products within completed orders.
8. Product ranking uses historical transaction performance.
9. Product master ListPrice and StandardUnitCost are descriptive current values.
10. Raw numeric metrics are retained for BI and analytical use.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. PRODUCT 360 PERFORMANCE

Business Question:
What is the complete historical commercial performance of every product?

Grain:
One row per product with completed sales.
=============================================================================*/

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
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    brand.BrandName,
    brand.BrandTier,

    subcategory.SubcategoryName,
    category.CategoryName,
    department.DepartmentName,

    product.LaunchDate,
    product.DiscontinuedDate,
    product.IsActive,

    product.StandardUnitCost,
    product.ListPrice,

    sales.TotalOrders,
    sales.TotalCustomers,
    sales.TotalUnitsSold,
    sales.TotalGrossSales,
    sales.TotalDiscountAmount,
    sales.TotalRevenue,
    sales.TotalCOGS,
    sales.TotalGrossProfit,

    CAST(
        sales.TotalRevenue
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(18,2)
    ) AS AverageSellingPrice,

    CAST(
        sales.TotalRevenue
        / NULLIF(sales.TotalOrders, 0)
        AS DECIMAL(18,2)
    ) AS RevenuePerOrder,

    CAST(
        100.0 * sales.TotalDiscountAmount
        / NULLIF(sales.TotalGrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 * sales.TotalDiscountAmount
            / NULLIF(sales.TotalGrossSales, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS EffectiveDiscountRateDisplay,

    CAST(
        100.0 * sales.TotalGrossProfit
        / NULLIF(sales.TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * sales.TotalGrossProfit
            / NULLIF(sales.TotalRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay,

    CASE
        WHEN ABS(sales.TotalRevenue) >= 1000000000
            THEN CONCAT(
                CAST(sales.TotalRevenue / 1000000000.0 AS DECIMAL(10,2)),
                'B'
            )

        WHEN ABS(sales.TotalRevenue) >= 1000000
            THEN CONCAT(
                CAST(sales.TotalRevenue / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )

        WHEN ABS(sales.TotalRevenue) >= 1000
            THEN CONCAT(
                CAST(sales.TotalRevenue / 1000.0 AS DECIMAL(10,2)),
                'K'
            )

        ELSE CAST(
            CAST(sales.TotalRevenue AS DECIMAL(18,2))
            AS VARCHAR(30)
        )
    END AS RevenueDisplay

FROM ProductSales AS sales

INNER JOIN dbo.Products AS product
    ON sales.ProductID = product.ProductID

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

INNER JOIN dbo.Subcategories AS subcategory
    ON product.SubcategoryID = subcategory.SubcategoryID

INNER JOIN dbo.Categories AS category
    ON subcategory.CategoryID = category.CategoryID

INNER JOIN dbo.Departments AS department
    ON category.DepartmentID = department.DepartmentID

ORDER BY sales.TotalRevenue DESC;
GO


/*=============================================================================
2. ALL PRODUCT COMMERCIAL COVERAGE

Business Question:
Which products have sold, and which products have no completed sales?

Grain:
One row per product.
=============================================================================*/

WITH ProductSales AS
(
    SELECT
        item.ProductID,
        COUNT(DISTINCT ord.OrderID) AS TotalOrders,
        SUM(item.Quantity) AS TotalUnitsSold,
        SUM(item.NetSalesAmount) AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,
    product.LaunchDate,
    product.IsActive,

    COALESCE(sales.TotalOrders, 0)
        AS TotalOrders,

    COALESCE(sales.TotalUnitsSold, 0)
        AS TotalUnitsSold,

    COALESCE(sales.TotalRevenue, 0)
        AS TotalRevenue,

    CASE
        WHEN sales.ProductID IS NULL
            THEN 'No Completed Sales'
        ELSE 'Has Completed Sales'
    END AS SalesStatus

FROM dbo.Products AS product

LEFT JOIN ProductSales AS sales
    ON product.ProductID = sales.ProductID

ORDER BY
    TotalRevenue DESC,
    product.ProductName;
GO


/*=============================================================================
3. PRODUCT RANKING

Business Question:
Which products rank highest by revenue, profit and units?
=============================================================================*/

WITH ProductPerformance AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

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
    TotalGrossProfit,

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
        ORDER BY TotalUnitsSold DESC
    ) AS UnitsSoldRank

FROM ProductPerformance

ORDER BY RevenueRank;
GO


/*=============================================================================
4. TOP 20 PRODUCTS BY REVENUE
=============================================================================*/

SELECT TOP (20)
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName,

    SUM(item.Quantity)
        AS TotalUnitsSold,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
5. TOP 20 PRODUCTS BY GROSS PROFIT
=============================================================================*/

SELECT TOP (20)
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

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

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Brands AS brand
    ON product.BrandID = brand.BrandID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName,
    brand.BrandName

ORDER BY TotalGrossProfit DESC;
GO


/*=============================================================================
6. PRODUCT REVENUE CONTRIBUTION

Business Question:
How much does each product contribute to total company revenue?
=============================================================================*/

WITH ProductRevenue AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        SUM(item.NetSalesAmount)
            AS TotalRevenue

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
    TotalRevenue,

    CAST(
        100.0 * TotalRevenue
        / NULLIF(SUM(TotalRevenue) OVER (), 0)
        AS DECIMAL(10,4)
    ) AS RevenueContributionPct,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueContributionDisplay

FROM ProductRevenue

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
7. PRODUCT REVENUE PARETO ANALYSIS
=============================================================================*/

WITH ProductRevenue AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        SUM(item.NetSalesAmount)
            AS TotalRevenue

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
ProductPareto AS
(
    SELECT
        ProductID,
        SKU,
        ProductName,
        TotalRevenue,

        ROW_NUMBER() OVER
        (
            ORDER BY
                TotalRevenue DESC,
                ProductID
        ) AS ProductRevenueRank,

        COUNT(*) OVER ()
            AS TotalProducts,

        SUM(TotalRevenue) OVER ()
            AS CompanyRevenue,

        SUM(TotalRevenue) OVER
        (
            ORDER BY
                TotalRevenue DESC,
                ProductID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeRevenue

    FROM ProductRevenue
)
SELECT
    ProductID,
    SKU,
    ProductName,
    ProductRevenueRank,
    TotalRevenue,

    CAST(
        100.0 * ProductRevenueRank
        / NULLIF(TotalProducts, 0)
        AS DECIMAL(10,2)
    ) AS CumulativeProductPct,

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

FROM ProductPareto

ORDER BY ProductRevenueRank;
GO


/*=============================================================================
8. PRODUCT PARETO 80% THRESHOLD

Business Question:
What percentage of products is required to generate at least 80% of revenue?
=============================================================================*/

WITH ProductRevenue AS
(
    SELECT
        item.ProductID,
        SUM(item.NetSalesAmount) AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
ParetoBase AS
(
    SELECT
        ProductID,
        TotalRevenue,

        ROW_NUMBER() OVER
        (
            ORDER BY
                TotalRevenue DESC,
                ProductID
        ) AS ProductRank,

        COUNT(*) OVER ()
            AS TotalProducts,

        SUM(TotalRevenue) OVER ()
            AS CompanyRevenue,

        SUM(TotalRevenue) OVER
        (
            ORDER BY
                TotalRevenue DESC,
                ProductID

            ROWS BETWEEN
                UNBOUNDED PRECEDING
                AND CURRENT ROW
        ) AS CumulativeRevenue

    FROM ProductRevenue
),
Threshold AS
(
    SELECT TOP (1)
        ProductRank,
        TotalProducts,
        CumulativeRevenue,
        CompanyRevenue

    FROM ParetoBase

    WHERE
        CumulativeRevenue >= CompanyRevenue * 0.80

    ORDER BY ProductRank
)
SELECT
    ProductRank
        AS ProductsRequiredFor80PctRevenue,

    TotalProducts,

    CAST(
        100.0 * ProductRank
        / NULLIF(TotalProducts, 0)
        AS DECIMAL(10,2)
    ) AS ProductPopulationRequiredPct,

    CONCAT(
        CAST(
            100.0 * ProductRank
            / NULLIF(TotalProducts, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ProductPopulationRequiredDisplay,

    CONCAT(
        CAST(
            100.0 * CumulativeRevenue
            / NULLIF(CompanyRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueCoveredDisplay

FROM Threshold;
GO


/*=============================================================================
9. DEPARTMENT / CATEGORY / SUBCATEGORY PERFORMANCE
=============================================================================*/

SELECT
    department.DepartmentName,
    category.CategoryName,
    subcategory.SubcategoryName,

    COUNT(DISTINCT product.ProductID)
        AS ProductsSold,

    COUNT(DISTINCT ord.OrderID)
        AS TotalOrders,

    COUNT(DISTINCT ord.CustomerID)
        AS TotalCustomers,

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
    ) AS GrossMarginPct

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
    category.CategoryName,
    subcategory.SubcategoryName

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
10. BRAND PERFORMANCE AND RANKING
=============================================================================*/

WITH BrandPerformance AS
(
    SELECT
        brand.BrandID,
        brand.BrandName,
        brand.BrandTier,

        COUNT(DISTINCT product.ProductID)
            AS ProductsSold,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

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
    ProductsSold,
    TotalUnitsSold,
    TotalRevenue,
    TotalGrossProfit,

    CAST(
        100.0 * TotalGrossProfit
        / NULLIF(TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CONCAT(
        CAST(
            100.0 * TotalRevenue
            / NULLIF(SUM(TotalRevenue) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueContributionDisplay,

    RANK() OVER
    (
        ORDER BY TotalRevenue DESC
    ) AS RevenueRank,

    RANK() OVER
    (
        ORDER BY TotalGrossProfit DESC
    ) AS GrossProfitRank

FROM BrandPerformance

ORDER BY RevenueRank;
GO


/*=============================================================================
11. MONTHLY PRODUCT PERFORMANCE

Grain:
One row per Product + Month.
=============================================================================*/

SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    cal.[Year] AS SalesYear,
    cal.MonthNumber AS SalesMonthNumber,
    cal.YearMonth AS SalesYearMonth,

    SUM(item.Quantity)
        AS TotalUnitsSold,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName,
    cal.[Year],
    cal.MonthNumber,
    cal.YearMonth

ORDER BY
    product.ProductID,
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
12. PRODUCT MONTH-OVER-MONTH GROWTH
=============================================================================*/

WITH MonthlyProductPerformance AS
(
    SELECT
        product.ProductID,
        product.SKU,
        product.ProductName,

        cal.[Year] AS SalesYear,
        cal.MonthNumber AS SalesMonthNumber,
        cal.YearMonth AS SalesYearMonth,

        SUM(item.NetSalesAmount)
            AS TotalRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        product.ProductID,
        product.SKU,
        product.ProductName,
        cal.[Year],
        cal.MonthNumber,
        cal.YearMonth
),
ProductGrowth AS
(
    SELECT
        ProductID,
        SKU,
        ProductName,
        SalesYear,
        SalesMonthNumber,
        SalesYearMonth,
        TotalRevenue,

        LAG(TotalRevenue) OVER
        (
            PARTITION BY ProductID
            ORDER BY
                SalesYear,
                SalesMonthNumber
        ) AS PreviousActiveMonthRevenue

    FROM MonthlyProductPerformance
)
SELECT
    ProductID,
    SKU,
    ProductName,
    SalesYearMonth,

    TotalRevenue,
    PreviousActiveMonthRevenue,

    CAST(
        100.0 * (
            TotalRevenue - PreviousActiveMonthRevenue
        )
        / NULLIF(PreviousActiveMonthRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueGrowthPct,

    CONCAT(
        CAST(
            100.0 * (
                TotalRevenue - PreviousActiveMonthRevenue
            )
            / NULLIF(PreviousActiveMonthRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueGrowthDisplay

FROM ProductGrowth

ORDER BY
    ProductID,
    SalesYear,
    SalesMonthNumber;
GO


/*=============================================================================
13. RECENT PRODUCT SALES TREND

Business Question:
Which products are growing or declining in recent periods?

Method:
Compare latest 90 days with preceding 90 days.

Analysis Date:
One day after latest completed order date.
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


WITH ProductPeriodPerformance AS
(
    SELECT
        item.ProductID,

        SUM(
            CASE
                WHEN ord.OrderDateTime >= DATEADD(DAY, -90, @AnalysisDate)
                 AND ord.OrderDateTime < @AnalysisDate
                    THEN item.NetSalesAmount
                ELSE 0
            END
        ) AS Latest90DayRevenue,

        SUM(
            CASE
                WHEN ord.OrderDateTime >= DATEADD(DAY, -180, @AnalysisDate)
                 AND ord.OrderDateTime < DATEADD(DAY, -90, @AnalysisDate)
                    THEN item.NetSalesAmount
                ELSE 0
            END
        ) AS Previous90DayRevenue,

        SUM(
            CASE
                WHEN ord.OrderDateTime >= DATEADD(DAY, -90, @AnalysisDate)
                 AND ord.OrderDateTime < @AnalysisDate
                    THEN item.Quantity
                ELSE 0
            END
        ) AS Latest90DayUnits

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.OrderDateTime >= DATEADD(DAY, -180, @AnalysisDate)
        AND ord.OrderDateTime < @AnalysisDate

    GROUP BY item.ProductID
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    performance.Previous90DayRevenue,
    performance.Latest90DayRevenue,
    performance.Latest90DayUnits,

    CAST(
        100.0 * (
            performance.Latest90DayRevenue
            - performance.Previous90DayRevenue
        )
        / NULLIF(performance.Previous90DayRevenue, 0)
        AS DECIMAL(10,2)
    ) AS RevenueGrowthPct,

    CASE
        WHEN performance.Previous90DayRevenue = 0
         AND performance.Latest90DayRevenue > 0
            THEN 'New / Emerging'

        WHEN performance.Latest90DayRevenue >
             performance.Previous90DayRevenue * 1.10
            THEN 'Growing'

        WHEN performance.Latest90DayRevenue <
             performance.Previous90DayRevenue * 0.90
            THEN 'Declining'

        ELSE 'Stable'
    END AS ProductTrendClassification

FROM ProductPeriodPerformance AS performance

INNER JOIN dbo.Products AS product
    ON performance.ProductID = product.ProductID

ORDER BY
    RevenueGrowthPct ASC,
    performance.Latest90DayRevenue DESC;
GO


/*=============================================================================
14. PRODUCT DISCOUNT ANALYSIS
=============================================================================*/

SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    SUM(item.GrossSalesAmount)
        AS TotalGrossSales,

    SUM(item.DiscountAmount)
        AS TotalDiscountAmount,

    SUM(item.NetSalesAmount)
        AS TotalRevenue,

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        100.0 * SUM(item.DiscountAmount)
        / NULLIF(SUM(item.GrossSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CAST(
        100.0 * SUM(item.GrossProfitAmount)
        / NULLIF(SUM(item.NetSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct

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

ORDER BY
    EffectiveDiscountRatePct DESC,
    TotalRevenue DESC;
GO


/*=============================================================================
15. PRODUCT RETURN PERFORMANCE

Business Question:
Which products experience the highest return rates?

Important:
Sales and Returns are aggregated independently before joining.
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

    sales.TotalUnitsSold,

    COALESCE(
        productReturns.TotalReturnedUnits,
        0
    ) AS TotalReturnedUnits,

    CAST(
        100.0 *
        COALESCE(productReturns.TotalReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    CONCAT(
        CAST(
            100.0 *
            COALESCE(productReturns.TotalReturnedUnits, 0)
            / NULLIF(sales.TotalUnitsSold, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS UnitReturnRateDisplay,

    sales.RevenueBeforeReturns,

    COALESCE(
        productReturns.TotalRefundAmount,
        0
    ) AS TotalRefundAmount,

    sales.RevenueBeforeReturns
        - COALESCE(productReturns.TotalRefundAmount, 0)
        AS RevenueAfterReturns,

    sales.GrossProfitBeforeReturns

FROM ProductSales AS sales

INNER JOIN dbo.Products AS product
    ON sales.ProductID = product.ProductID

LEFT JOIN ProductReturns AS productReturns
    ON sales.ProductID = productReturns.ProductID

ORDER BY
    UnitReturnRatePct DESC,
    TotalRefundAmount DESC;
GO


/*=============================================================================
16. RETURN RATE BY CATEGORY
=============================================================================*/

WITH CategorySales AS
(
    SELECT
        category.CategoryID,
        category.CategoryName,

        SUM(item.Quantity)
            AS TotalUnitsSold,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        category.CategoryID,
        category.CategoryName
),
CategoryReturns AS
(
    SELECT
        category.CategoryID,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedUnits,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY category.CategoryID
)
SELECT
    sales.CategoryID,
    sales.CategoryName,

    sales.TotalUnitsSold,

    COALESCE(
        categoryReturns.TotalReturnedUnits,
        0
    ) AS TotalReturnedUnits,

    CAST(
        100.0 *
        COALESCE(categoryReturns.TotalReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    sales.RevenueBeforeReturns,

    COALESCE(
        categoryReturns.TotalRefundAmount,
        0
    ) AS TotalRefundAmount

FROM CategorySales AS sales

LEFT JOIN CategoryReturns AS categoryReturns
    ON sales.CategoryID = categoryReturns.CategoryID

ORDER BY UnitReturnRatePct DESC;
GO


/*=============================================================================
17. RETURN RATE BY BRAND
=============================================================================*/

WITH BrandSales AS
(
    SELECT
        brand.BrandID,
        brand.BrandName,

        SUM(item.Quantity) AS TotalUnitsSold,
        SUM(item.NetSalesAmount) AS RevenueBeforeReturns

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
        brand.BrandName
),
BrandReturns AS
(
    SELECT
        brand.BrandID,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedUnits,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    INNER JOIN dbo.OrderItems AS item
        ON ret.OrderItemID = item.OrderItemID

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Brands AS brand
        ON product.BrandID = brand.BrandID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY brand.BrandID
)
SELECT
    sales.BrandID,
    sales.BrandName,
    sales.TotalUnitsSold,

    COALESCE(
        brandReturns.TotalReturnedUnits,
        0
    ) AS TotalReturnedUnits,

    CAST(
        100.0 *
        COALESCE(brandReturns.TotalReturnedUnits, 0)
        / NULLIF(sales.TotalUnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    sales.RevenueBeforeReturns,

    COALESCE(
        brandReturns.TotalRefundAmount,
        0
    ) AS TotalRefundAmount

FROM BrandSales AS sales

LEFT JOIN BrandReturns AS brandReturns
    ON sales.BrandID = brandReturns.BrandID

ORDER BY UnitReturnRatePct DESC;
GO


/*=============================================================================
18. HIGH REVENUE / LOW MARGIN PRODUCTS

Business Question:
Which important revenue products have below-average gross margin?

Method:
- Revenue >= overall product average revenue
- Margin < company overall gross margin
=============================================================================*/

WITH ProductPerformance AS
(
    SELECT
        item.ProductID,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
Benchmark AS
(
    SELECT
        AVG(TotalRevenue)
            AS AverageProductRevenue,

        100.0 * SUM(TotalGrossProfit)
        / NULLIF(SUM(TotalRevenue), 0)
            AS CompanyGrossMarginPct

    FROM ProductPerformance
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    performance.TotalRevenue,
    performance.TotalGrossProfit,

    CAST(
        100.0 * performance.TotalGrossProfit
        / NULLIF(performance.TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        benchmark.AverageProductRevenue
        AS DECIMAL(18,2)
    ) AS AverageProductRevenue,

    CAST(
        benchmark.CompanyGrossMarginPct
        AS DECIMAL(10,2)
    ) AS CompanyGrossMarginPct

FROM ProductPerformance AS performance

CROSS JOIN Benchmark AS benchmark

INNER JOIN dbo.Products AS product
    ON performance.ProductID = product.ProductID

WHERE
    performance.TotalRevenue
        >= benchmark.AverageProductRevenue

    AND

    100.0 * performance.TotalGrossProfit
        / NULLIF(performance.TotalRevenue, 0)
        < benchmark.CompanyGrossMarginPct

ORDER BY
    performance.TotalRevenue DESC;
GO


/*=============================================================================
19. PRODUCT PERFORMANCE MATRIX

Business Question:
How can products be classified by relative revenue and margin?

Classification:
- Star Product
- Volume Driver / Margin Opportunity
- Niche High Margin
- Low Performer
=============================================================================*/

WITH ProductPerformance AS
(
    SELECT
        item.ProductID,

        SUM(item.NetSalesAmount)
            AS TotalRevenue,

        SUM(item.GrossProfitAmount)
            AS TotalGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
Benchmarks AS
(
    SELECT
        AVG(TotalRevenue)
            AS AverageProductRevenue,

        100.0 * SUM(TotalGrossProfit)
        / NULLIF(SUM(TotalRevenue), 0)
            AS CompanyGrossMarginPct

    FROM ProductPerformance
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    performance.TotalRevenue,
    performance.TotalGrossProfit,

    CAST(
        100.0 * performance.TotalGrossProfit
        / NULLIF(performance.TotalRevenue, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CASE
        WHEN
            performance.TotalRevenue >= benchmark.AverageProductRevenue

            AND

            100.0 * performance.TotalGrossProfit
            / NULLIF(performance.TotalRevenue, 0)
            >= benchmark.CompanyGrossMarginPct

            THEN 'Star Product'


        WHEN
            performance.TotalRevenue >= benchmark.AverageProductRevenue

            AND

            100.0 * performance.TotalGrossProfit
            / NULLIF(performance.TotalRevenue, 0)
            < benchmark.CompanyGrossMarginPct

            THEN 'Volume Driver / Margin Opportunity'


        WHEN
            performance.TotalRevenue < benchmark.AverageProductRevenue

            AND

            100.0 * performance.TotalGrossProfit
            / NULLIF(performance.TotalRevenue, 0)
            >= benchmark.CompanyGrossMarginPct

            THEN 'Niche High Margin'


        ELSE 'Low Performer'

    END AS ProductPerformanceClassification

FROM ProductPerformance AS performance

CROSS JOIN Benchmarks AS benchmark

INNER JOIN dbo.Products AS product
    ON performance.ProductID = product.ProductID

ORDER BY
    performance.TotalRevenue DESC;
GO


/*=============================================================================
20. PRODUCT LIFECYCLE / SALES RECENCY

Business Question:
Which active products have not sold recently?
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


WITH ProductActivity AS
(
    SELECT
        item.ProductID,

        MIN(CAST(ord.OrderDateTime AS DATE))
            AS FirstSaleDate,

        MAX(CAST(ord.OrderDateTime AS DATE))
            AS LastSaleDate,

        SUM(item.NetSalesAmount)
            AS LifetimeRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
)
SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    product.LaunchDate,
    product.DiscontinuedDate,
    product.IsActive,

    activity.FirstSaleDate,
    activity.LastSaleDate,

    DATEDIFF(
        DAY,
        activity.LastSaleDate,
        @AnalysisDate
    ) AS DaysSinceLastSale,

    activity.LifetimeRevenue,

    CASE
        WHEN product.DiscontinuedDate IS NOT NULL
             OR product.IsActive = 0
            THEN 'Discontinued / Inactive'

        WHEN DATEDIFF(
            DAY,
            activity.LastSaleDate,
            @AnalysisDate
        ) <= 30
            THEN 'Recently Selling'

        WHEN DATEDIFF(
            DAY,
            activity.LastSaleDate,
            @AnalysisDate
        ) <= 90
            THEN 'Slowing'

        WHEN DATEDIFF(
            DAY,
            activity.LastSaleDate,
            @AnalysisDate
        ) <= 180
            THEN 'Slow Moving'

        ELSE 'Dormant'

    END AS ProductActivityStatus

FROM ProductActivity AS activity

INNER JOIN dbo.Products AS product
    ON activity.ProductID = product.ProductID

ORDER BY
    DaysSinceLastSale DESC;
GO


/*=============================================================================
21. PRODUCTS WITH NO COMPLETED SALES
=============================================================================*/

SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,
    product.LaunchDate,
    product.IsActive,

    DATEDIFF(
        DAY,
        product.LaunchDate,
        CAST(GETDATE() AS DATE)
    ) AS DaysSinceLaunch

FROM dbo.Products AS product

WHERE NOT EXISTS
(
    SELECT 1

    FROM dbo.OrderItems AS item

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE
        item.ProductID = product.ProductID
        AND ord.OrderStatus = 'Completed'
)

ORDER BY
    product.LaunchDate;
GO


/*=============================================================================
22. PRODUCT BASKET PAIRS

Business Question:
Which products are most frequently purchased together?

Method:
Self-join distinct OrderID / ProductID combinations.

Important:
ProductAID < ProductBID prevents:
- Self-pairs
- Reversed duplicate pairs

Grain:
One row per Product Pair.
=============================================================================*/

WITH OrderProducts AS
(
    SELECT DISTINCT
        ord.OrderID,
        item.ProductID

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ProductPairs AS
(
    SELECT
        productA.ProductID AS ProductAID,
        productB.ProductID AS ProductBID,

        COUNT(*) AS OrdersTogether

    FROM OrderProducts AS productA

    INNER JOIN OrderProducts AS productB
        ON productA.OrderID = productB.OrderID
       AND productA.ProductID < productB.ProductID

    GROUP BY
        productA.ProductID,
        productB.ProductID
)
SELECT TOP (100)
    pair.ProductAID,
    productA.SKU AS ProductASKU,
    productA.ProductName AS ProductAName,

    pair.ProductBID,
    productB.SKU AS ProductBSKU,
    productB.ProductName AS ProductBName,

    pair.OrdersTogether

FROM ProductPairs AS pair

INNER JOIN dbo.Products AS productA
    ON pair.ProductAID = productA.ProductID

INNER JOIN dbo.Products AS productB
    ON pair.ProductBID = productB.ProductID

ORDER BY
    pair.OrdersTogether DESC,
    pair.ProductAID,
    pair.ProductBID;
GO


/*=============================================================================
23. PRODUCT AFFINITY PREPARATION

Business Question:
What is the support level of each product pair?

Support:
Orders containing both products / total completed orders.

Advanced:
Confidence and Lift can later be calculated in Python, but are also possible
from this prepared SQL result.
=============================================================================*/

WITH OrderProducts AS
(
    SELECT DISTINCT
        ord.OrderID,
        item.ProductID

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
CompletedOrderCount AS
(
    SELECT
        COUNT(*) AS TotalCompletedOrders

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
PairFrequency AS
(
    SELECT
        productA.ProductID AS ProductAID,
        productB.ProductID AS ProductBID,

        COUNT(*) AS OrdersTogether

    FROM OrderProducts AS productA

    INNER JOIN OrderProducts AS productB
        ON productA.OrderID = productB.OrderID
       AND productA.ProductID < productB.ProductID

    GROUP BY
        productA.ProductID,
        productB.ProductID
)
SELECT
    pair.ProductAID,
    productA.ProductName AS ProductAName,

    pair.ProductBID,
    productB.ProductName AS ProductBName,

    pair.OrdersTogether,

    orderCount.TotalCompletedOrders,

    CAST(
        100.0 * pair.OrdersTogether
        / NULLIF(orderCount.TotalCompletedOrders, 0)
        AS DECIMAL(10,4)
    ) AS PairSupportPct,

    CONCAT(
        CAST(
            100.0 * pair.OrdersTogether
            / NULLIF(orderCount.TotalCompletedOrders, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS PairSupportDisplay

FROM PairFrequency AS pair

CROSS JOIN CompletedOrderCount AS orderCount

INNER JOIN dbo.Products AS productA
    ON pair.ProductAID = productA.ProductID

INNER JOIN dbo.Products AS productB
    ON pair.ProductBID = productB.ProductID

ORDER BY
    pair.OrdersTogether DESC;
GO


/*=============================================================================
24. CATEGORY BASKET PAIRS

Business Question:
Which categories frequently appear in the same completed order?
=============================================================================*/

WITH OrderCategories AS
(
    SELECT DISTINCT
        ord.OrderID,
        category.CategoryID

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Products AS product
        ON item.ProductID = product.ProductID

    INNER JOIN dbo.Subcategories AS subcategory
        ON product.SubcategoryID = subcategory.SubcategoryID

    INNER JOIN dbo.Categories AS category
        ON subcategory.CategoryID = category.CategoryID

    WHERE ord.OrderStatus = 'Completed'
),
CategoryPairs AS
(
    SELECT
        categoryA.CategoryID AS CategoryAID,
        categoryB.CategoryID AS CategoryBID,

        COUNT(*) AS OrdersTogether

    FROM OrderCategories AS categoryA

    INNER JOIN OrderCategories AS categoryB
        ON categoryA.OrderID = categoryB.OrderID
       AND categoryA.CategoryID < categoryB.CategoryID

    GROUP BY
        categoryA.CategoryID,
        categoryB.CategoryID
)
SELECT
    categoryA.CategoryName AS CategoryAName,
    categoryB.CategoryName AS CategoryBName,

    pair.OrdersTogether

FROM CategoryPairs AS pair

INNER JOIN dbo.Categories AS categoryA
    ON pair.CategoryAID = categoryA.CategoryID

INNER JOIN dbo.Categories AS categoryB
    ON pair.CategoryBID = categoryB.CategoryID

ORDER BY
    pair.OrdersTogether DESC;
GO


/*=============================================================================
25. PRODUCT ANALYTICS VALIDATION

Expected:
Product-level revenue = completed-order sales revenue.
=============================================================================*/

WITH ProductSummary AS
(
    SELECT
        item.ProductID,
        SUM(item.NetSalesAmount) AS ProductRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
ValidationMetrics AS
(
    SELECT
        (
            SELECT SUM(ProductRevenue)
            FROM ProductSummary
        ) AS ProductSummaryRevenue,

        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS CompletedOrderRevenue
)
SELECT
    ProductSummaryRevenue,
    CompletedOrderRevenue,

    ProductSummaryRevenue
        - CompletedOrderRevenue
        AS RevenueDifference,

    CASE
        WHEN ABS(
            ProductSummaryRevenue
            - CompletedOrderRevenue
        ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProductAnalyticsValidationStatus

FROM ValidationMetrics;
GO


/*=============================================================================
END OF SCRIPT

10_product_analytics.sql Coverage
---------------------------------
01. Product 360 Performance
02. Product Commercial Coverage
03. Product Ranking
04. Top Products by Revenue
05. Top Products by Gross Profit
06. Revenue Contribution
07. Product Revenue Pareto
08. Product Pareto 80% Threshold
09. Product Hierarchy Performance
10. Brand Performance / Ranking
11. Monthly Product Performance
12. Product Month-over-Month Growth
13. Recent 90-Day Product Trend
14. Product Discount Analysis
15. Product Return Performance
16. Category Return Rate
17. Brand Return Rate
18. High-Revenue / Low-Margin Products
19. Product Performance Matrix
20. Product Lifecycle / Sales Recency
21. Products with No Completed Sales
22. Product Basket Pairs
23. Product Affinity Preparation
24. Category Basket Pairs
25. Product Analytics Validation

SQL Techniques Demonstrated
----------------------------
- Multi-stage CTEs
- INNER / LEFT / CROSS JOIN
- NOT EXISTS
- Self Join
- Conditional Aggregation
- ROW_NUMBER / RANK
- LAG
- Running SUM OVER
- Pareto Analysis
- CASE Classification
- DATEADD / DATEDIFF
- Separate Sales / Return Aggregation
- Reconciliation Checks

Important Interpretation
------------------------
- Revenue is before returns unless explicitly labeled RevenueAfterReturns.
- Product return rate uses returned units / completed sold units.
- Product trend compares latest 90 days with the preceding 90 days.
- Monthly product LAG compares active sales months; a no-sale missing month is
  not automatically represented as zero in Section 12.
- Basket associations describe co-occurrence, not causation.

Next Script:
11_marketing_analytics.sql
=============================================================================*/