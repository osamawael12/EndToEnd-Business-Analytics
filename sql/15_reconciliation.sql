/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 15_reconciliation.sql
Purpose      : Final SQL Control Totals and Cross-Tool Reconciliation
Schema       : dbo

Purpose
-------
This script establishes trusted SQL control totals for validation against:
- Python
- Power BI
- Excel
- Streamlit
- Analytical Views

Core Business Rules
-------------------
1. Commercial KPIs use Completed orders only unless explicitly stated.
2. RevenueBeforeReturns = OrderItems.NetSalesAmount.
3. COGS = OrderItems.COGSAmount.
4. GrossProfitBeforeReturns = OrderItems.GrossProfitAmount.
5. Returned value = Returns.RefundAmount.
6. RevenueAfterReturns =
      RevenueBeforeReturns - RefundAmount.
7. Returns are aggregated independently from sales to avoid row multiplication.
8. GrossProfitAfterRefunds is an analytical estimate, not accounting net profit.
9. Monetary comparisons use a 0.01 tolerance where appropriate.
10. Reconciliation results use PASS / CHECK.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. MASTER COMMERCIAL CONTROL TOTALS

This is the primary cross-tool reconciliation result.

Grain:
One row.
=============================================================================*/

WITH SalesControl AS
(
    SELECT
        COUNT(DISTINCT ord.CustomerID)
            AS PurchasingCustomers,

        COUNT(DISTINCT ord.OrderID)
            AS CompletedOrders,

        COUNT(item.OrderItemID)
            AS CompletedOrderItemRows,

        SUM(item.Quantity)
            AS UnitsSold,

        SUM(item.GrossSalesAmount)
            AS GrossSales,

        SUM(item.DiscountAmount)
            AS DiscountAmount,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.COGSAmount)
            AS COGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ReturnControl AS
(
    SELECT
        COUNT(ret.ReturnID)
            AS ReturnRows,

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
)
SELECT
    sales.PurchasingCustomers,
    sales.CompletedOrders,
    sales.CompletedOrderItemRows,
    sales.UnitsSold,

    sales.GrossSales,
    sales.DiscountAmount,
    sales.RevenueBeforeReturns,
    sales.COGS,
    sales.GrossProfitBeforeReturns,

    COALESCE(returns.ReturnRows, 0)
        AS ReturnRows,

    COALESCE(returns.ReturnedUnits, 0)
        AS ReturnedUnits,

    COALESCE(returns.RefundAmount, 0)
        AS RefundAmount,

    sales.RevenueBeforeReturns
        - COALESCE(returns.RefundAmount, 0)
        AS RevenueAfterReturns,

    sales.GrossProfitBeforeReturns
        - COALESCE(returns.RefundAmount, 0)
        AS GrossProfitAfterRefundsEstimate,

    CAST(
        sales.RevenueBeforeReturns
        / NULLIF(sales.CompletedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AverageOrderValue,

    CAST(
        sales.RevenueBeforeReturns
        / NULLIF(sales.UnitsSold, 0)
        AS DECIMAL(18,2)
    ) AS AverageSellingPrice,

    CAST(
        100.0 * sales.GrossProfitBeforeReturns
        / NULLIF(sales.RevenueBeforeReturns, 0)
        AS DECIMAL(10,2)
    ) AS GrossMarginPct,

    CAST(
        100.0 * sales.DiscountAmount
        / NULLIF(sales.GrossSales, 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CAST(
        100.0 * COALESCE(returns.ReturnedUnits, 0)
        / NULLIF(sales.UnitsSold, 0)
        AS DECIMAL(10,2)
    ) AS UnitReturnRatePct,

    CAST(
        100.0 * COALESCE(returns.RefundAmount, 0)
        / NULLIF(sales.RevenueBeforeReturns, 0)
        AS DECIMAL(10,2)
    ) AS RefundToRevenuePct

FROM SalesControl AS sales

CROSS JOIN ReturnControl AS returns;
GO


/*=============================================================================
2. MASTER CONTROL TOTALS - DISPLAY FORMAT

Purpose:
Human-readable reference totals.

K = Thousand
M = Million
B = Billion

Important:
Section 1 remains the authoritative numeric result.
=============================================================================*/

WITH SalesControl AS
(
    SELECT
        COUNT(DISTINCT ord.CustomerID)
            AS PurchasingCustomers,

        COUNT(DISTINCT ord.OrderID)
            AS CompletedOrders,

        SUM(item.Quantity)
            AS UnitsSold,

        SUM(item.NetSalesAmount)
            AS RevenueBeforeReturns,

        SUM(item.GrossProfitAmount)
            AS GrossProfitBeforeReturns

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    PurchasingCustomers,

    CASE
        WHEN PurchasingCustomers >= 1000000
            THEN CONCAT(
                CAST(PurchasingCustomers / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )

        WHEN PurchasingCustomers >= 1000
            THEN CONCAT(
                CAST(PurchasingCustomers / 1000.0 AS DECIMAL(10,2)),
                'K'
            )

        ELSE CAST(PurchasingCustomers AS VARCHAR(30))
    END AS PurchasingCustomersDisplay,

    CompletedOrders,

    CASE
        WHEN CompletedOrders >= 1000000
            THEN CONCAT(
                CAST(CompletedOrders / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )

        WHEN CompletedOrders >= 1000
            THEN CONCAT(
                CAST(CompletedOrders / 1000.0 AS DECIMAL(10,2)),
                'K'
            )

        ELSE CAST(CompletedOrders AS VARCHAR(30))
    END AS CompletedOrdersDisplay,

    UnitsSold,

    CASE
        WHEN UnitsSold >= 1000000
            THEN CONCAT(
                CAST(UnitsSold / 1000000.0 AS DECIMAL(10,2)),
                'M'
            )

        WHEN UnitsSold >= 1000
            THEN CONCAT(
                CAST(UnitsSold / 1000.0 AS DECIMAL(10,2)),
                'K'
            )

        ELSE CAST(UnitsSold AS VARCHAR(30))
    END AS UnitsSoldDisplay,

    RevenueBeforeReturns,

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

    GrossProfitBeforeReturns,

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
    END AS GrossProfitDisplay,

    CONCAT(
        CAST(
            100.0 * GrossProfitBeforeReturns
            / NULLIF(RevenueBeforeReturns, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay

FROM SalesControl;
GO


/*=============================================================================
3. ORDER STATUS CONTROL

Purpose:
Reconcile total Orders to status distribution.
=============================================================================*/

SELECT
    ord.OrderStatus,
    COUNT(*) AS TotalOrders,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS OrderShareDisplay

FROM dbo.Orders AS ord

GROUP BY ord.OrderStatus

ORDER BY TotalOrders DESC;
GO


/*=============================================================================
4. CORE FINANCIAL EQUATION RECONCILIATION

Expected:
Gross Sales - Discount = Net Sales
Net Sales - COGS = Gross Profit
=============================================================================*/

WITH FinancialControl AS
(
    SELECT
        SUM(item.GrossSalesAmount)
            AS StoredGrossSales,

        SUM(item.DiscountAmount)
            AS StoredDiscountAmount,

        SUM(item.NetSalesAmount)
            AS StoredNetSales,

        SUM(item.COGSAmount)
            AS StoredCOGS,

        SUM(item.GrossProfitAmount)
            AS StoredGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    StoredGrossSales,
    StoredDiscountAmount,

    StoredGrossSales - StoredDiscountAmount
        AS CalculatedNetSales,

    StoredNetSales,

    StoredNetSales
        - (StoredGrossSales - StoredDiscountAmount)
        AS NetSalesDifference,

    StoredCOGS,

    StoredNetSales - StoredCOGS
        AS CalculatedGrossProfit,

    StoredGrossProfit,

    StoredGrossProfit
        - (StoredNetSales - StoredCOGS)
        AS GrossProfitDifference,

    CASE
        WHEN
            ABS(
                StoredNetSales
                - (StoredGrossSales - StoredDiscountAmount)
            ) < 0.01

            AND

            ABS(
                StoredGrossProfit
                - (StoredNetSales - StoredCOGS)
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS FinancialEquationStatus

FROM FinancialControl;
GO


/*=============================================================================
5. ORDER ITEM FINANCIAL RECONCILIATION

Expected per row:
GrossSalesAmount ≈ Quantity * UnitListPrice
NetSalesAmount ≈ GrossSalesAmount - DiscountAmount
COGSAmount ≈ Quantity * UnitCost
GrossProfitAmount ≈ NetSalesAmount - COGSAmount

Purpose:
Return summary count rather than individual exceptions.
=============================================================================*/

WITH ItemValidation AS
(
    SELECT
        item.OrderItemID,

        CASE
            WHEN
                ABS(
                    item.GrossSalesAmount
                    - (item.Quantity * item.UnitListPrice)
                ) > 0.01
                THEN 1
            ELSE 0
        END AS GrossSalesMismatch,

        CASE
            WHEN
                ABS(
                    item.NetSalesAmount
                    - (
                        item.GrossSalesAmount
                        - item.DiscountAmount
                    )
                ) > 0.01
                THEN 1
            ELSE 0
        END AS NetSalesMismatch,

        CASE
            WHEN
                ABS(
                    item.COGSAmount
                    - (item.Quantity * item.UnitCost)
                ) > 0.01
                THEN 1
            ELSE 0
        END AS COGSMismatch,

        CASE
            WHEN
                ABS(
                    item.GrossProfitAmount
                    - (
                        item.NetSalesAmount
                        - item.COGSAmount
                    )
                ) > 0.01
                THEN 1
            ELSE 0
        END AS GrossProfitMismatch

    FROM dbo.OrderItems AS item

    INNER JOIN dbo.Orders AS ord
        ON item.OrderID = ord.OrderID

    WHERE ord.OrderStatus = 'Completed'
)
SELECT
    COUNT(*) AS TestedOrderItems,

    SUM(GrossSalesMismatch)
        AS GrossSalesMismatchRows,

    SUM(NetSalesMismatch)
        AS NetSalesMismatchRows,

    SUM(COGSMismatch)
        AS COGSMismatchRows,

    SUM(GrossProfitMismatch)
        AS GrossProfitMismatchRows,

    CASE
        WHEN
            SUM(GrossSalesMismatch) = 0
            AND SUM(NetSalesMismatch) = 0
            AND SUM(COGSMismatch) = 0
            AND SUM(GrossProfitMismatch) = 0

            THEN 'PASS'

        ELSE 'CHECK'
    END AS OrderItemFinancialStatus

FROM ItemValidation;
GO


/*=============================================================================
6. RETURNS CONTROL TOTALS
=============================================================================*/

SELECT
    COUNT(ret.ReturnID)
        AS ReturnRows,

    COUNT(DISTINCT ret.OrderItemID)
        AS ReturnedOrderItems,

    SUM(ret.ReturnQuantity)
        AS ReturnedUnits,

    SUM(ret.RefundAmount)
        AS RefundAmount

FROM dbo.Returns AS ret

INNER JOIN dbo.OrderItems AS item
    ON ret.OrderItemID = item.OrderItemID

INNER JOIN dbo.Orders AS ord
    ON item.OrderID = ord.OrderID

WHERE ord.OrderStatus = 'Completed';
GO


/*=============================================================================
7. RETURN QUANTITY RECONCILIATION

Purpose:
Identify whether cumulative returned quantity exceeds original sold quantity.

Because multiple Returns may exist for one OrderItem, returns are aggregated first.
=============================================================================*/

WITH ReturnByOrderItem AS
(
    SELECT
        ret.OrderItemID,

        SUM(ret.ReturnQuantity)
            AS TotalReturnedQuantity,

        SUM(ret.RefundAmount)
            AS TotalRefundAmount

    FROM dbo.Returns AS ret

    GROUP BY ret.OrderItemID
)
SELECT
    COUNT(*) AS ReturnedOrderItemsTested,

    SUM(
        CASE
            WHEN returnSummary.TotalReturnedQuantity > item.Quantity
                THEN 1
            ELSE 0
        END
    ) AS ReturnQuantityExceedsSoldRows,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN returnSummary.TotalReturnedQuantity > item.Quantity
                        THEN 1
                    ELSE 0
                END
            ) = 0

            THEN 'PASS'

        ELSE 'CHECK'
    END AS ReturnQuantityValidationStatus

FROM ReturnByOrderItem AS returnSummary

INNER JOIN dbo.OrderItems AS item
    ON returnSummary.OrderItemID = item.OrderItemID;
GO


/*=============================================================================
8. CUSTOMER REVENUE RECONCILIATION

Expected:
Sum of customer revenue = completed-order revenue.
=============================================================================*/

WITH CustomerRevenue AS
(
    SELECT
        ord.CustomerID,

        SUM(item.NetSalesAmount)
            AS CustomerRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
Control AS
(
    SELECT
        (
            SELECT SUM(CustomerRevenue)
            FROM CustomerRevenue
        ) AS CustomerSummaryRevenue,

        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS SalesRevenue
)
SELECT
    CustomerSummaryRevenue,
    SalesRevenue,

    CustomerSummaryRevenue - SalesRevenue
        AS RevenueDifference,

    CASE
        WHEN
            ABS(
                CustomerSummaryRevenue
                - SalesRevenue
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS CustomerRevenueStatus

FROM Control;
GO


/*=============================================================================
9. PRODUCT REVENUE RECONCILIATION
=============================================================================*/

WITH ProductRevenue AS
(
    SELECT
        item.ProductID,

        SUM(item.NetSalesAmount)
            AS ProductRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY item.ProductID
),
Control AS
(
    SELECT
        (
            SELECT SUM(ProductRevenue)
            FROM ProductRevenue
        ) AS ProductSummaryRevenue,

        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS SalesRevenue
)
SELECT
    ProductSummaryRevenue,
    SalesRevenue,

    ProductSummaryRevenue - SalesRevenue
        AS RevenueDifference,

    CASE
        WHEN ABS(
            ProductSummaryRevenue - SalesRevenue
        ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProductRevenueStatus

FROM Control;
GO


/*=============================================================================
10. CHANNEL REVENUE RECONCILIATION
=============================================================================*/

WITH ChannelRevenue AS
(
    SELECT
        ord.ChannelID,

        SUM(item.NetSalesAmount)
            AS ChannelRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.ChannelID
)
SELECT
    SUM(ChannelRevenue)
        AS ChannelSummaryRevenue,

    (
        SELECT SUM(item.NetSalesAmount)

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE ord.OrderStatus = 'Completed'
    ) AS SalesRevenue,

    CASE
        WHEN
            ABS(
                SUM(ChannelRevenue)
                -
                (
                    SELECT SUM(item.NetSalesAmount)
                    FROM dbo.Orders AS ord
                    INNER JOIN dbo.OrderItems AS item
                        ON ord.OrderID = item.OrderID
                    WHERE ord.OrderStatus = 'Completed'
                )
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS ChannelRevenueStatus

FROM ChannelRevenue;
GO


/*=============================================================================
11. BILLING EMIRATE RECONCILIATION
=============================================================================*/

WITH EmirateRevenue AS
(
    SELECT
        ord.BillingEmirateID,

        SUM(item.NetSalesAmount)
            AS EmirateRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.BillingEmirateID
)
SELECT
    SUM(EmirateRevenue)
        AS EmirateSummaryRevenue,

    (
        SELECT SUM(item.NetSalesAmount)

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE ord.OrderStatus = 'Completed'
    ) AS SalesRevenue,

    CASE
        WHEN
            ABS(
                SUM(EmirateRevenue)
                -
                (
                    SELECT SUM(item.NetSalesAmount)
                    FROM dbo.Orders AS ord
                    INNER JOIN dbo.OrderItems AS item
                        ON ord.OrderID = item.OrderID
                    WHERE ord.OrderStatus = 'Completed'
                )
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS EmirateRevenueStatus

FROM EmirateRevenue;
GO


/*=============================================================================
12. STORE-ATTRIBUTED REVENUE CONTROL

Important:
Not all Orders necessarily have StoreID.

Therefore:
Store revenue should reconcile to completed revenue where StoreID IS NOT NULL,
not necessarily total company revenue.
=============================================================================*/

WITH StoreRevenue AS
(
    SELECT
        ord.StoreID,

        SUM(item.NetSalesAmount)
            AS StoreRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.StoreID IS NOT NULL

    GROUP BY ord.StoreID
)
SELECT
    SUM(StoreRevenue)
        AS StoreSummaryRevenue,

    (
        SELECT SUM(item.NetSalesAmount)

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE
            ord.OrderStatus = 'Completed'
            AND ord.StoreID IS NOT NULL
    ) AS StoreAttributedSalesRevenue,

    CASE
        WHEN
            ABS(
                SUM(StoreRevenue)
                -
                (
                    SELECT SUM(item.NetSalesAmount)

                    FROM dbo.Orders AS ord

                    INNER JOIN dbo.OrderItems AS item
                        ON ord.OrderID = item.OrderID

                    WHERE
                        ord.OrderStatus = 'Completed'
                        AND ord.StoreID IS NOT NULL
                )
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS StoreRevenueStatus

FROM StoreRevenue;
GO


/*=============================================================================
13. TIME RECONCILIATION

Expected:
Monthly revenue = completed-order revenue.
=============================================================================*/

WITH MonthlyRevenue AS
(
    SELECT
        cal.[Year],
        cal.MonthNumber,

        SUM(item.NetSalesAmount)
            AS Revenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    INNER JOIN dbo.Calendar AS cal
        ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        cal.[Year],
        cal.MonthNumber
)
SELECT
    SUM(Revenue)
        AS MonthlySummaryRevenue,

    (
        SELECT SUM(item.NetSalesAmount)

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE ord.OrderStatus = 'Completed'
    ) AS SalesRevenue,

    CASE
        WHEN
            ABS(
                SUM(Revenue)
                -
                (
                    SELECT SUM(item.NetSalesAmount)

                    FROM dbo.Orders AS ord

                    INNER JOIN dbo.OrderItems AS item
                        ON ord.OrderID = item.OrderID

                    WHERE ord.OrderStatus = 'Completed'
                )
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS TimeRevenueStatus

FROM MonthlyRevenue;
GO


/*=============================================================================
14. vw_SalesDetail RECONCILIATION
=============================================================================*/

WITH SourceMetrics AS
(
    SELECT
        COUNT(*) AS SourceRows,
        SUM(item.Quantity) AS SourceUnits,
        SUM(item.NetSalesAmount) AS SourceRevenue,
        SUM(item.COGSAmount) AS SourceCOGS,
        SUM(item.GrossProfitAmount) AS SourceGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ViewMetrics AS
(
    SELECT
        COUNT(*) AS ViewRows,
        SUM(sales.Quantity) AS ViewUnits,
        SUM(sales.NetSalesAmount) AS ViewRevenue,
        SUM(sales.COGSAmount) AS ViewCOGS,
        SUM(sales.GrossProfitAmount) AS ViewGrossProfit

    FROM dbo.vw_SalesDetail AS sales
)
SELECT
    sourceMetrics.SourceRows,
    viewMetrics.ViewRows,

    sourceMetrics.SourceUnits,
    viewMetrics.ViewUnits,

    sourceMetrics.SourceRevenue,
    viewMetrics.ViewRevenue,

    sourceMetrics.SourceCOGS,
    viewMetrics.ViewCOGS,

    sourceMetrics.SourceGrossProfit,
    viewMetrics.ViewGrossProfit,

    CASE
        WHEN
            sourceMetrics.SourceRows = viewMetrics.ViewRows

            AND sourceMetrics.SourceUnits = viewMetrics.ViewUnits

            AND ABS(
                sourceMetrics.SourceRevenue
                - viewMetrics.ViewRevenue
            ) < 0.01

            AND ABS(
                sourceMetrics.SourceCOGS
                - viewMetrics.ViewCOGS
            ) < 0.01

            AND ABS(
                sourceMetrics.SourceGrossProfit
                - viewMetrics.ViewGrossProfit
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS SalesDetailViewStatus

FROM SourceMetrics AS sourceMetrics

CROSS JOIN ViewMetrics AS viewMetrics;
GO


/*=============================================================================
15. vw_OrderSummary RECONCILIATION
=============================================================================*/

WITH SourceMetrics AS
(
    SELECT
        COUNT(DISTINCT ord.OrderID)
            AS CompletedOrders,

        SUM(item.NetSalesAmount)
            AS SalesRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ViewMetrics AS
(
    SELECT
        COUNT(*) AS ViewOrders,
        SUM(orderSummary.TotalRevenue)
            AS ViewRevenue

    FROM dbo.vw_OrderSummary AS orderSummary
)
SELECT
    sourceMetrics.CompletedOrders,
    viewMetrics.ViewOrders,

    sourceMetrics.SalesRevenue,
    viewMetrics.ViewRevenue,

    CASE
        WHEN
            sourceMetrics.CompletedOrders
                = viewMetrics.ViewOrders

            AND ABS(
                sourceMetrics.SalesRevenue
                - viewMetrics.ViewRevenue
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS OrderSummaryViewStatus

FROM SourceMetrics AS sourceMetrics

CROSS JOIN ViewMetrics AS viewMetrics;
GO


/*=============================================================================
16. vw_CustomerSummary RECONCILIATION
=============================================================================*/

WITH SourceMetrics AS
(
    SELECT
        COUNT(DISTINCT ord.CustomerID)
            AS PurchasingCustomers,

        SUM(item.NetSalesAmount)
            AS SalesRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ViewMetrics AS
(
    SELECT
        COUNT(*) AS ViewCustomers,

        SUM(customerSummary.LifetimeRevenue)
            AS ViewRevenue

    FROM dbo.vw_CustomerSummary AS customerSummary
)
SELECT
    sourceMetrics.PurchasingCustomers,
    viewMetrics.ViewCustomers,

    sourceMetrics.SalesRevenue,
    viewMetrics.ViewRevenue,

    CASE
        WHEN
            sourceMetrics.PurchasingCustomers
                = viewMetrics.ViewCustomers

            AND ABS(
                sourceMetrics.SalesRevenue
                - viewMetrics.ViewRevenue
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS CustomerSummaryViewStatus

FROM SourceMetrics AS sourceMetrics

CROSS JOIN ViewMetrics AS viewMetrics;
GO


/*=============================================================================
17. vw_ProductPerformance RECONCILIATION
=============================================================================*/

WITH SourceMetrics AS
(
    SELECT
        SUM(item.NetSalesAmount)
            AS SalesRevenue,

        SUM(item.GrossProfitAmount)
            AS SalesGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
ViewMetrics AS
(
    SELECT
        SUM(productPerformance.TotalRevenue)
            AS ViewRevenue,

        SUM(productPerformance.TotalGrossProfit)
            AS ViewGrossProfit

    FROM dbo.vw_ProductPerformance AS productPerformance
)
SELECT
    sourceMetrics.SalesRevenue,
    viewMetrics.ViewRevenue,

    sourceMetrics.SalesGrossProfit,
    viewMetrics.ViewGrossProfit,

    CASE
        WHEN
            ABS(
                sourceMetrics.SalesRevenue
                - viewMetrics.ViewRevenue
            ) < 0.01

            AND

            ABS(
                sourceMetrics.SalesGrossProfit
                - viewMetrics.ViewGrossProfit
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProductPerformanceViewStatus

FROM SourceMetrics AS sourceMetrics

CROSS JOIN ViewMetrics AS viewMetrics;
GO


/*=============================================================================
18. CAMPAIGN ATTRIBUTION RECONCILIATION
=============================================================================*/

WITH SourceCampaignMetrics AS
(
    SELECT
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
),
ViewCampaignMetrics AS
(
    SELECT
        SUM(campaign.AttributedRevenue)
            AS ViewAttributedRevenue,

        SUM(campaign.AttributedGrossProfit)
            AS ViewAttributedGrossProfit

    FROM dbo.vw_CampaignPerformance AS campaign
)
SELECT
    sourceMetrics.AttributedRevenue,
    viewMetrics.ViewAttributedRevenue,

    sourceMetrics.AttributedGrossProfit,
    viewMetrics.ViewAttributedGrossProfit,

    CASE
        WHEN
            ABS(
                COALESCE(sourceMetrics.AttributedRevenue, 0)
                - COALESCE(viewMetrics.ViewAttributedRevenue, 0)
            ) < 0.01

            AND

            ABS(
                COALESCE(sourceMetrics.AttributedGrossProfit, 0)
                - COALESCE(viewMetrics.ViewAttributedGrossProfit, 0)
            ) < 0.01

            THEN 'PASS'

        ELSE 'CHECK'
    END AS CampaignAttributionStatus

FROM SourceCampaignMetrics AS sourceMetrics

CROSS JOIN ViewCampaignMetrics AS viewMetrics;
GO


/*=============================================================================
19. PROCUREMENT ORDERED-AMOUNT RECONCILIATION

Expected:
OrderedAmount ≈ OrderedQuantity * UnitPurchaseCost.
=============================================================================*/

SELECT
    COUNT(*) AS PurchaseOrderItemRows,

    SUM(
        CASE
            WHEN
                ABS(
                    purchaseItem.OrderedAmount
                    -
                    (
                        purchaseItem.OrderedQuantity
                        * purchaseItem.UnitPurchaseCost
                    )
                ) > 0.01
                THEN 1
            ELSE 0
        END
    ) AS OrderedAmountMismatchRows,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN
                        ABS(
                            purchaseItem.OrderedAmount
                            -
                            (
                                purchaseItem.OrderedQuantity
                                * purchaseItem.UnitPurchaseCost
                            )
                        ) > 0.01
                        THEN 1
                    ELSE 0
                END
            ) = 0

            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProcurementAmountStatus

FROM dbo.PurchaseOrderItems AS purchaseItem;
GO


/*=============================================================================
20. PROCUREMENT RECEIPT QUANTITY CONTROL

Purpose:
Identify PO Items where cumulative received quantity exceeds ordered quantity.

Important:
PurchaseOrderStatus = Cancelled is not used to hide data inconsistency.
=============================================================================*/

WITH ReceiptSummary AS
(
    SELECT
        receipt.PurchaseOrderItemID,

        SUM(receipt.ReceivedQuantity)
            AS TotalReceivedQuantity,

        SUM(receipt.RejectedQuantity)
            AS TotalRejectedQuantity

    FROM dbo.GoodsReceipts AS receipt

    GROUP BY receipt.PurchaseOrderItemID
)
SELECT
    COUNT(*) AS PurchaseOrderItemsWithReceipts,

    SUM(
        CASE
            WHEN receipt.TotalReceivedQuantity
                > purchaseItem.OrderedQuantity
                THEN 1
            ELSE 0
        END
    ) AS OverReceivedItems,

    SUM(
        CASE
            WHEN receipt.TotalRejectedQuantity
                > receipt.TotalReceivedQuantity
                THEN 1
            ELSE 0
        END
    ) AS InvalidRejectedQuantityItems,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN receipt.TotalReceivedQuantity
                        > purchaseItem.OrderedQuantity
                        THEN 1
                    ELSE 0
                END
            ) = 0

            AND

            SUM(
                CASE
                    WHEN receipt.TotalRejectedQuantity
                        > receipt.TotalReceivedQuantity
                        THEN 1
                    ELSE 0
                END
            ) = 0

            THEN 'PASS'

        ELSE 'CHECK'
    END AS ProcurementReceiptStatus

FROM ReceiptSummary AS receipt

INNER JOIN dbo.PurchaseOrderItems AS purchaseItem
    ON receipt.PurchaseOrderItemID
     = purchaseItem.PurchaseOrderItemID;
GO


/*=============================================================================
21. INVENTORY FORMULA RECONCILIATION

Expected:
AvailableQuantity = OnHandQuantity - ReservedQuantity.
=============================================================================*/

SELECT
    COUNT(*) AS InventorySnapshotRows,

    SUM(
        CASE
            WHEN
                snapshot.AvailableQuantity
                <>
                (
                    snapshot.OnHandQuantity
                    - snapshot.ReservedQuantity
                )
                THEN 1
            ELSE 0
        END
    ) AS AvailableQuantityMismatchRows,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN
                        snapshot.AvailableQuantity
                        <>
                        (
                            snapshot.OnHandQuantity
                            - snapshot.ReservedQuantity
                        )
                        THEN 1
                    ELSE 0
                END
            ) = 0
            THEN 'PASS'

        ELSE 'CHECK'
    END AS InventoryQuantityStatus

FROM dbo.InventorySnapshots AS snapshot;
GO


/*=============================================================================
22. INVENTORY LOCATION RECONCILIATION

Expected:
Exactly one location type populated:
- StoreID
OR
- WarehouseID
=============================================================================*/

SELECT
    COUNT(*) AS InventorySnapshotRows,

    SUM(
        CASE
            WHEN
                   (
                       snapshot.StoreID IS NOT NULL
                       AND snapshot.WarehouseID IS NULL
                   )
                OR (
                       snapshot.StoreID IS NULL
                       AND snapshot.WarehouseID IS NOT NULL
                   )
                THEN 0
            ELSE 1
        END
    ) AS InvalidLocationRows,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN
                           (
                               snapshot.StoreID IS NOT NULL
                               AND snapshot.WarehouseID IS NULL
                           )
                        OR (
                               snapshot.StoreID IS NULL
                               AND snapshot.WarehouseID IS NOT NULL
                           )
                        THEN 0
                    ELSE 1
                END
            ) = 0

            THEN 'PASS'

        ELSE 'CHECK'
    END AS InventoryLocationStatus

FROM dbo.InventorySnapshots AS snapshot;
GO


/*=============================================================================
23. PAYMENT CONTROL TOTALS

Important:
Payments are event-grain.
Amounts are displayed separately by payment status.
=============================================================================*/

SELECT
    payment.PaymentStatus,
    payment.PaymentMethod,

    COUNT(*) AS PaymentEvents,

    COUNT(DISTINCT payment.OrderID)
        AS DistinctOrders,

    SUM(payment.Amount)
        AS PaymentAmount

FROM dbo.Payments AS payment

GROUP BY
    payment.PaymentStatus,
    payment.PaymentMethod

ORDER BY
    payment.PaymentStatus,
    PaymentAmount DESC;
GO


/*=============================================================================
24. SHIPMENT CONTROL TOTALS
=============================================================================*/

SELECT
    shipment.ShipmentStatus,

    COUNT(*) AS ShipmentRows,

    COUNT(DISTINCT shipment.OrderID)
        AS OrdersWithShipments,

    SUM(shipment.ShippingFee)
        AS RecordedShippingFees,

    CAST(
        AVG(shipment.DeliveryAttemptCount * 1.0)
        AS DECIMAL(18,2)
    ) AS AverageDeliveryAttempts

FROM dbo.Shipments AS shipment

GROUP BY shipment.ShipmentStatus

ORDER BY ShipmentRows DESC;
GO


/*=============================================================================
25. COHORT MONTH-ZERO RECONCILIATION

Expected:
Month 0 active customers = Cohort Size.
=============================================================================*/

WITH CustomerCohorts AS
(
    SELECT
        ord.CustomerID,

        DATEFROMPARTS(
            YEAR(MIN(ord.OrderDateTime)),
            MONTH(MIN(ord.OrderDateTime)),
            1
        ) AS CohortMonth

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
),
CohortSize AS
(
    SELECT
        CohortMonth,
        COUNT(*) AS CohortCustomers

    FROM CustomerCohorts

    GROUP BY CohortMonth
),
MonthZero AS
(
    SELECT
        cohort.CohortMonth,

        COUNT(DISTINCT cohort.CustomerID)
            AS MonthZeroCustomers

    FROM CustomerCohorts AS cohort

    INNER JOIN dbo.Orders AS ord
        ON cohort.CustomerID = ord.CustomerID
       AND ord.OrderStatus = 'Completed'

       AND DATEFROMPARTS(
           YEAR(ord.OrderDateTime),
           MONTH(ord.OrderDateTime),
           1
       ) = cohort.CohortMonth

    GROUP BY cohort.CohortMonth
)
SELECT
    cohort.CohortMonth,
    cohort.CohortCustomers,
    monthZero.MonthZeroCustomers,

    CASE
        WHEN
            cohort.CohortCustomers
                = monthZero.MonthZeroCustomers
            THEN 'PASS'

        ELSE 'CHECK'
    END AS MonthZeroStatus

FROM CohortSize AS cohort

INNER JOIN MonthZero AS monthZero
    ON cohort.CohortMonth = monthZero.CohortMonth

ORDER BY cohort.CohortMonth;
GO


/*=============================================================================
26. RFM ELIGIBLE CUSTOMER CONTROL

Expected:
Every purchasing customer is eligible for RFM.
=============================================================================*/

WITH PurchasingCustomers AS
(
    SELECT DISTINCT
        ord.CustomerID

    FROM dbo.Orders AS ord

    WHERE ord.OrderStatus = 'Completed'
),
RFMMetrics AS
(
    SELECT
        ord.CustomerID,

        MAX(ord.OrderDateTime)
            AS LastPurchaseDate,

        COUNT(DISTINCT ord.OrderID)
            AS FrequencyOrders,

        SUM(item.NetSalesAmount)
            AS MonetaryValue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    (
        SELECT COUNT(*)
        FROM PurchasingCustomers
    ) AS PurchasingCustomers,

    (
        SELECT COUNT(*)
        FROM RFMMetrics
    ) AS RFMCustomers,

    CASE
        WHEN
            (
                SELECT COUNT(*)
                FROM PurchasingCustomers
            )
            =
            (
                SELECT COUNT(*)
                FROM RFMMetrics
            )

            THEN 'PASS'

        ELSE 'CHECK'
    END AS RFMCustomerStatus;
GO


/*=============================================================================
27. FOREIGN KEY TRUST STATUS

Purpose:
Ensure analytical joins rely on enabled and trusted Foreign Keys.

Expected:
UntrustedOrDisabledForeignKeys = 0.
=============================================================================*/

SELECT
    COUNT(*) AS TotalForeignKeys,

    SUM(
        CASE
            WHEN
                fk.is_disabled = 1
                OR fk.is_not_trusted = 1
                THEN 1
            ELSE 0
        END
    ) AS UntrustedOrDisabledForeignKeys,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN
                        fk.is_disabled = 1
                        OR fk.is_not_trusted = 1
                        THEN 1
                    ELSE 0
                END
            ) = 0
            THEN 'PASS'

        ELSE 'CHECK'
    END AS ForeignKeyTrustStatus

FROM sys.foreign_keys AS fk

WHERE OBJECT_SCHEMA_NAME(fk.parent_object_id) = 'dbo';
GO


/*=============================================================================
28. CHECK CONSTRAINT TRUST STATUS
=============================================================================*/

SELECT
    COUNT(*) AS TotalCheckConstraints,

    SUM(
        CASE
            WHEN
                checkConstraint.is_disabled = 1
                OR checkConstraint.is_not_trusted = 1
                THEN 1
            ELSE 0
        END
    ) AS UntrustedOrDisabledCheckConstraints,

    CASE
        WHEN
            SUM(
                CASE
                    WHEN
                        checkConstraint.is_disabled = 1
                        OR checkConstraint.is_not_trusted = 1
                        THEN 1
                    ELSE 0
                END
            ) = 0
            THEN 'PASS'

        ELSE 'CHECK'
    END AS CheckConstraintTrustStatus

FROM sys.check_constraints AS checkConstraint

WHERE
    OBJECT_SCHEMA_NAME(
        checkConstraint.parent_object_id
    ) = 'dbo';
GO


/*=============================================================================
29. PROJECT OBJECT COUNTS

Purpose:
Confirm expected project objects exist.
=============================================================================*/

SELECT
    (
        SELECT COUNT(*)

        FROM sys.tables AS tableInfo

        INNER JOIN sys.schemas AS schemaInfo
            ON tableInfo.schema_id = schemaInfo.schema_id

        WHERE schemaInfo.name = 'dbo'
    ) AS DboTableCount,

    (
        SELECT COUNT(*)

        FROM sys.views AS viewInfo

        INNER JOIN sys.schemas AS schemaInfo
            ON viewInfo.schema_id = schemaInfo.schema_id

        WHERE schemaInfo.name = 'dbo'
    ) AS DboViewCount,

    (
        SELECT COUNT(*)

        FROM sys.procedures AS procedureInfo

        INNER JOIN sys.schemas AS schemaInfo
            ON procedureInfo.schema_id = schemaInfo.schema_id

        WHERE schemaInfo.name = 'dbo'
    ) AS DboStoredProcedureCount;
GO


/*=============================================================================
30. FINAL RECONCILIATION DASHBOARD

Purpose:
Provide a compact list of critical PASS / CHECK controls.

Grain:
One row per reconciliation test.
=============================================================================*/

WITH FinancialControl AS
(
    SELECT
        SUM(item.GrossSalesAmount)
            AS GrossSales,

        SUM(item.DiscountAmount)
            AS DiscountAmount,

        SUM(item.NetSalesAmount)
            AS NetSales,

        SUM(item.COGSAmount)
            AS COGS,

        SUM(item.GrossProfitAmount)
            AS GrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
SalesViewControl AS
(
    SELECT
        (
            SELECT COUNT(*)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS SourceRows,

        (
            SELECT COUNT(*)
            FROM dbo.vw_SalesDetail
        ) AS ViewRows,

        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS SourceRevenue,

        (
            SELECT SUM(NetSalesAmount)
            FROM dbo.vw_SalesDetail
        ) AS ViewRevenue
),
CustomerControl AS
(
    SELECT
        (
            SELECT COUNT(DISTINCT ord.CustomerID)
            FROM dbo.Orders AS ord
            WHERE ord.OrderStatus = 'Completed'
        ) AS SourceCustomers,

        (
            SELECT COUNT(*)
            FROM dbo.vw_CustomerSummary
        ) AS ViewCustomers
),
ProductControl AS
(
    SELECT
        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE ord.OrderStatus = 'Completed'
        ) AS SourceRevenue,

        (
            SELECT SUM(TotalRevenue)
            FROM dbo.vw_ProductPerformance
        ) AS ProductViewRevenue
),
ReturnControl AS
(
    SELECT
        COUNT(*) AS InvalidReturnItems

    FROM
    (
        SELECT
            ret.OrderItemID

        FROM dbo.Returns AS ret

        INNER JOIN dbo.OrderItems AS item
            ON ret.OrderItemID = item.OrderItemID

        GROUP BY
            ret.OrderItemID,
            item.Quantity

        HAVING
            SUM(ret.ReturnQuantity) > item.Quantity
    ) AS invalidReturns
),
InventoryControl AS
(
    SELECT
        COUNT(*) AS InvalidInventoryRows

    FROM dbo.InventorySnapshots AS snapshot

    WHERE
           snapshot.AvailableQuantity
           <> snapshot.OnHandQuantity - snapshot.ReservedQuantity

        OR NOT
        (
               (
                   snapshot.StoreID IS NOT NULL
                   AND snapshot.WarehouseID IS NULL
               )

            OR (
                   snapshot.StoreID IS NULL
                   AND snapshot.WarehouseID IS NOT NULL
               )
        )
),
ProcurementControl AS
(
    SELECT
        COUNT(*) AS InvalidPurchaseAmounts

    FROM dbo.PurchaseOrderItems AS purchaseItem

    WHERE
        ABS(
            purchaseItem.OrderedAmount
            -
            (
                purchaseItem.OrderedQuantity
                * purchaseItem.UnitPurchaseCost
            )
        ) > 0.01
),
FinalChecks AS
(
    SELECT
        1 AS CheckOrder,
        'Financial: Gross Sales - Discount = Net Sales'
            AS ReconciliationTest,

        CASE
            WHEN ABS(
                NetSales - (GrossSales - DiscountAmount)
            ) < 0.01
                THEN 'PASS'
            ELSE 'CHECK'
        END AS ReconciliationStatus

    FROM FinancialControl


    UNION ALL


    SELECT
        2,
        'Financial: Net Sales - COGS = Gross Profit',

        CASE
            WHEN ABS(
                GrossProfit - (NetSales - COGS)
            ) < 0.01
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM FinancialControl


    UNION ALL


    SELECT
        3,
        'View: SalesDetail row count',

        CASE
            WHEN SourceRows = ViewRows
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM SalesViewControl


    UNION ALL


    SELECT
        4,
        'View: SalesDetail revenue',

        CASE
            WHEN ABS(
                SourceRevenue - ViewRevenue
            ) < 0.01
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM SalesViewControl


    UNION ALL


    SELECT
        5,
        'View: CustomerSummary customer count',

        CASE
            WHEN SourceCustomers = ViewCustomers
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM CustomerControl


    UNION ALL


    SELECT
        6,
        'View: ProductPerformance revenue',

        CASE
            WHEN ABS(
                SourceRevenue - ProductViewRevenue
            ) < 0.01
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM ProductControl


    UNION ALL


    SELECT
        7,
        'Returns: Returned quantity <= sold quantity',

        CASE
            WHEN InvalidReturnItems = 0
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM ReturnControl


    UNION ALL


    SELECT
        8,
        'Inventory: Quantity and location rules',

        CASE
            WHEN InvalidInventoryRows = 0
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM InventoryControl


    UNION ALL


    SELECT
        9,
        'Procurement: Ordered amount reconciliation',

        CASE
            WHEN InvalidPurchaseAmounts = 0
                THEN 'PASS'
            ELSE 'CHECK'
        END

    FROM ProcurementControl
)
SELECT
    CheckOrder,
    ReconciliationTest,
    ReconciliationStatus

FROM FinalChecks

ORDER BY CheckOrder;
GO


/*=============================================================================
31. FINAL PASS / CHECK SUMMARY

Purpose:
Single overall project SQL reconciliation status.
=============================================================================*/

WITH FinancialControl AS
(
    SELECT
        SUM(item.GrossSalesAmount) AS GrossSales,
        SUM(item.DiscountAmount) AS DiscountAmount,
        SUM(item.NetSalesAmount) AS NetSales,
        SUM(item.COGSAmount) AS COGS,
        SUM(item.GrossProfitAmount) AS GrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'
),
Validation AS
(
    SELECT
        CASE
            WHEN
                ABS(
                    NetSales
                    - (GrossSales - DiscountAmount)
                ) < 0.01

                AND

                ABS(
                    GrossProfit
                    - (NetSales - COGS)
                ) < 0.01

                THEN 1
            ELSE 0
        END AS FinancialPass

    FROM FinancialControl
),
SalesViewValidation AS
(
    SELECT
        CASE
            WHEN
                (
                    SELECT COUNT(*)
                    FROM dbo.vw_SalesDetail
                )
                =
                (
                    SELECT COUNT(*)

                    FROM dbo.Orders AS ord

                    INNER JOIN dbo.OrderItems AS item
                        ON ord.OrderID = item.OrderID

                    WHERE ord.OrderStatus = 'Completed'
                )

                AND

                ABS(
                    (
                        SELECT SUM(NetSalesAmount)
                        FROM dbo.vw_SalesDetail
                    )
                    -
                    (
                        SELECT SUM(item.NetSalesAmount)

                        FROM dbo.Orders AS ord

                        INNER JOIN dbo.OrderItems AS item
                            ON ord.OrderID = item.OrderID

                        WHERE ord.OrderStatus = 'Completed'
                    )
                ) < 0.01

                THEN 1
            ELSE 0
        END AS SalesViewPass
),
ReturnValidation AS
(
    SELECT
        CASE
            WHEN NOT EXISTS
            (
                SELECT 1

                FROM dbo.Returns AS ret

                INNER JOIN dbo.OrderItems AS item
                    ON ret.OrderItemID = item.OrderItemID

                GROUP BY
                    ret.OrderItemID,
                    item.Quantity

                HAVING
                    SUM(ret.ReturnQuantity) > item.Quantity
            )
                THEN 1
            ELSE 0
        END AS ReturnPass
),
InventoryValidation AS
(
    SELECT
        CASE
            WHEN NOT EXISTS
            (
                SELECT 1

                FROM dbo.InventorySnapshots AS snapshot

                WHERE
                       snapshot.AvailableQuantity
                       <>
                       snapshot.OnHandQuantity
                       - snapshot.ReservedQuantity

                    OR NOT
                    (
                           (
                               snapshot.StoreID IS NOT NULL
                               AND snapshot.WarehouseID IS NULL
                           )

                        OR (
                               snapshot.StoreID IS NULL
                               AND snapshot.WarehouseID IS NOT NULL
                           )
                    )
            )
                THEN 1
            ELSE 0
        END AS InventoryPass
)
SELECT
    validation.FinancialPass,
    salesViewValidation.SalesViewPass,
    returnValidation.ReturnPass,
    inventoryValidation.InventoryPass,

    CASE
        WHEN
            validation.FinancialPass = 1
            AND salesViewValidation.SalesViewPass = 1
            AND returnValidation.ReturnPass = 1
            AND inventoryValidation.InventoryPass = 1

            THEN 'PASS'

        ELSE 'CHECK'

    END AS OverallSQLReconciliationStatus

FROM Validation AS validation

CROSS JOIN SalesViewValidation AS salesViewValidation
CROSS JOIN ReturnValidation AS returnValidation
CROSS JOIN InventoryValidation AS inventoryValidation;
GO


/*=============================================================================
END OF SCRIPT

15_reconciliation.sql Coverage
------------------------------
01. Master Commercial Control Totals
02. Human-Readable Control Totals
03. Order Status Controls
04. Financial Equation Reconciliation
05. OrderItem Financial Reconciliation
06. Return Control Totals
07. Return Quantity Reconciliation
08. Customer Revenue Reconciliation
09. Product Revenue Reconciliation
10. Channel Revenue Reconciliation
11. Billing Emirate Reconciliation
12. Store-Attributed Revenue Reconciliation
13. Time Reconciliation
14. vw_SalesDetail Reconciliation
15. vw_OrderSummary Reconciliation
16. vw_CustomerSummary Reconciliation
17. vw_ProductPerformance Reconciliation
18. Campaign Attribution Reconciliation
19. Procurement Amount Reconciliation
20. Procurement Receipt Control
21. Inventory Quantity Reconciliation
22. Inventory Location Reconciliation
23. Payment Control Totals
24. Shipment Control Totals
25. Cohort Month-Zero Reconciliation
26. RFM Customer Reconciliation
27. Foreign Key Trust Status
28. Check Constraint Trust Status
29. Project Object Counts
30. Final Reconciliation Dashboard
31. Overall SQL Reconciliation Status

Cross-Tool Control Metrics
--------------------------
The following should be treated as key validation targets in:
- Python
- Excel
- Power BI
- Streamlit

Metrics:
- PurchasingCustomers
- CompletedOrders
- CompletedOrderItemRows
- UnitsSold
- GrossSales
- DiscountAmount
- RevenueBeforeReturns
- COGS
- GrossProfitBeforeReturns
- ReturnedUnits
- RefundAmount
- RevenueAfterReturns
- AverageOrderValue
- GrossMarginPct
- UnitReturnRatePct

Final Expected Result
---------------------
OverallSQLReconciliationStatus = PASS

===============================================================================
SQL ANALYTICAL WORKSTREAM COMPLETE
=============================================================================*/




USE BusinessAnalyticsDB;
GO

WITH RequiredViews AS
(
    SELECT 'vw_SalesDetail' AS ViewName
    UNION ALL SELECT 'vw_OrderSummary'
    UNION ALL SELECT 'vw_CustomerSummary'
    UNION ALL SELECT 'vw_ProductPerformance'
    UNION ALL SELECT 'vw_CampaignPerformance'
)
SELECT
    requiredView.ViewName,

    CASE
        WHEN actualView.object_id IS NOT NULL
            THEN 'READY'
        ELSE 'MISSING'
    END AS ViewStatus

FROM RequiredViews AS requiredView

LEFT JOIN sys.views AS actualView
    ON actualView.name = requiredView.ViewName
   AND SCHEMA_NAME(actualView.schema_id) = 'dbo'

ORDER BY requiredView.ViewName;
GO