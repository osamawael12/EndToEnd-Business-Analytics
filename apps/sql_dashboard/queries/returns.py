"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/returns.py
Purpose     : Returns, refunds and return-rate analytics
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Shared Sales Filters
# =============================================================================

FILTER_SQL = """
    sales.OrderDate >= :start_date
    AND sales.OrderDate <= :end_date

    AND (
        :emirate_id IS NULL
        OR sales.BillingEmirateID = :emirate_id
    )

    AND (
        :store_id IS NULL
        OR sales.StoreID = :store_id
    )

    AND (
        :channel_id IS NULL
        OR sales.ChannelID = :channel_id
    )

    AND (
        :department_id IS NULL
        OR sales.DepartmentID = :department_id
    )

    AND (
        :category_id IS NULL
        OR sales.CategoryID = :category_id
    )

    AND (
        :brand_id IS NULL
        OR sales.BrandID = :brand_id
    )
"""


def _params(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):
    return {
        "start_date": start_date,
        "end_date": end_date,
        "emirate_id": emirate_id,
        "store_id": store_id,
        "channel_id": channel_id,
        "department_id": department_id,
        "category_id": category_id,
        "brand_id": brand_id,
    }


# =============================================================================
# 1. Return KPI Summary
# Returns attributed to the original sale period selected by Global Filters.
# =============================================================================

def get_return_kpis(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.Quantity,
                sales.NetSalesAmount,
                sales.GrossProfitAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        SalesSummary AS
        (
            SELECT
                COUNT(*) AS SoldOrderItemRows,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns,

                SUM(GrossProfitAmount)
                    AS GrossProfitBeforeReturns

            FROM FilteredSales
        ),

        ReturnSummary AS
        (
            SELECT
                COUNT(DISTINCT returns.OrderItemID)
                    AS ReturnedOrderItemRows,

                COALESCE(
                    SUM(returns.TotalReturnedQuantity),
                    0
                ) AS TotalReturnedUnits,

                COALESCE(
                    SUM(returns.TotalRefundAmount),
                    0
                ) AS TotalRefundAmount

            FROM dbo.vw_ReturnAnalysis AS returns

            INNER JOIN FilteredSales AS sales
                ON returns.OrderItemID
                 = sales.OrderItemID
        )

        SELECT
            sales.SoldOrderItemRows,
            returns.ReturnedOrderItemRows,

            COALESCE(
                sales.TotalUnitsSold,
                0
            ) AS TotalUnitsSold,

            returns.TotalReturnedUnits,

            COALESCE(
                sales.RevenueBeforeReturns,
                0
            ) AS RevenueBeforeReturns,

            returns.TotalRefundAmount,

            COALESCE(
                sales.RevenueBeforeReturns,
                0
            )
            - returns.TotalRefundAmount
                AS RevenueAfterReturns,

            COALESCE(
                sales.GrossProfitBeforeReturns,
                0
            ) AS GrossProfitBeforeReturns,

            COALESCE(
                sales.GrossProfitBeforeReturns,
                0
            )
            - returns.TotalRefundAmount
                AS GrossProfitAfterRefundsEstimate,

            CAST(
                100.0
                * returns.TotalReturnedUnits
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct,

            CAST(
                100.0
                * returns.TotalRefundAmount
                /
                NULLIF(
                    sales.RevenueBeforeReturns,
                    0
                )
                AS DECIMAL(10,2)
            ) AS RefundToRevenuePct

        FROM SalesSummary AS sales

        CROSS JOIN ReturnSummary AS returns;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 2. Monthly Return Trend
# Month represents original sale month.
# =============================================================================

def get_monthly_returns(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.SalesYear,
                sales.SalesMonthNumber,
                sales.SalesYearMonth,
                sales.Quantity,
                sales.NetSalesAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        MonthlySales AS
        (
            SELECT
                SalesYear,
                SalesMonthNumber,
                SalesYearMonth,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns

            FROM FilteredSales

            GROUP BY
                SalesYear,
                SalesMonthNumber,
                SalesYearMonth
        ),

        MonthlyReturns AS
        (
            SELECT
                sales.SalesYear,
                sales.SalesMonthNumber,
                sales.SalesYearMonth,

                SUM(returns.TotalReturnedQuantity)
                    AS TotalReturnedUnits,

                SUM(returns.TotalRefundAmount)
                    AS TotalRefundAmount

            FROM FilteredSales AS sales

            INNER JOIN dbo.vw_ReturnAnalysis AS returns
                ON sales.OrderItemID
                 = returns.OrderItemID

            GROUP BY
                sales.SalesYear,
                sales.SalesMonthNumber,
                sales.SalesYearMonth
        )

        SELECT
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth,
            sales.TotalUnitsSold,

            COALESCE(
                returns.TotalReturnedUnits,
                0
            ) AS TotalReturnedUnits,

            sales.RevenueBeforeReturns,

            COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS TotalRefundAmount,

            CAST(
                100.0
                * COALESCE(
                    returns.TotalReturnedUnits,
                    0
                )
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct

        FROM MonthlySales AS sales

        LEFT JOIN MonthlyReturns AS returns
            ON sales.SalesYear
             = returns.SalesYear

           AND sales.SalesMonthNumber
             = returns.SalesMonthNumber

        ORDER BY
            sales.SalesYear,
            sales.SalesMonthNumber;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 3. Product Return Performance
# =============================================================================

def get_product_returns(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.ProductID,
                sales.SKU,
                sales.ProductName,
                sales.BrandName,
                sales.CategoryName,
                sales.Quantity,
                sales.NetSalesAmount,
                sales.GrossProfitAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        ProductSales AS
        (
            SELECT
                ProductID,

                MAX(SKU)
                    AS SKU,

                MAX(ProductName)
                    AS ProductName,

                MAX(BrandName)
                    AS BrandName,

                MAX(CategoryName)
                    AS CategoryName,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns,

                SUM(GrossProfitAmount)
                    AS GrossProfitBeforeReturns

            FROM FilteredSales

            GROUP BY ProductID
        ),

        ProductReturns AS
        (
            SELECT
                sales.ProductID,

                SUM(returns.TotalReturnedQuantity)
                    AS TotalReturnedUnits,

                SUM(returns.TotalRefundAmount)
                    AS TotalRefundAmount

            FROM FilteredSales AS sales

            INNER JOIN dbo.vw_ReturnAnalysis AS returns
                ON sales.OrderItemID
                 = returns.OrderItemID

            GROUP BY sales.ProductID
        )

        SELECT
            sales.ProductID,
            sales.SKU,
            sales.ProductName,
            sales.BrandName,
            sales.CategoryName,

            sales.TotalUnitsSold,

            COALESCE(
                returns.TotalReturnedUnits,
                0
            ) AS TotalReturnedUnits,

            CAST(
                100.0
                * COALESCE(
                    returns.TotalReturnedUnits,
                    0
                )
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct,

            sales.RevenueBeforeReturns,

            COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS TotalRefundAmount,

            sales.RevenueBeforeReturns
            - COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS RevenueAfterReturns,

            sales.GrossProfitBeforeReturns,

            sales.GrossProfitBeforeReturns
            - COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS GrossProfitAfterRefundsEstimate

        FROM ProductSales AS sales

        LEFT JOIN ProductReturns AS returns
            ON sales.ProductID
             = returns.ProductID

        ORDER BY
            TotalRefundAmount DESC,
            UnitReturnRatePct DESC;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 4. Category Return Performance
# =============================================================================

def get_category_returns(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.CategoryID,
                sales.CategoryName,
                sales.DepartmentName,
                sales.Quantity,
                sales.NetSalesAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        CategorySales AS
        (
            SELECT
                CategoryID,

                MAX(CategoryName)
                    AS CategoryName,

                MAX(DepartmentName)
                    AS DepartmentName,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns

            FROM FilteredSales

            GROUP BY CategoryID
        ),

        CategoryReturns AS
        (
            SELECT
                sales.CategoryID,

                SUM(returns.TotalReturnedQuantity)
                    AS TotalReturnedUnits,

                SUM(returns.TotalRefundAmount)
                    AS TotalRefundAmount

            FROM FilteredSales AS sales

            INNER JOIN dbo.vw_ReturnAnalysis AS returns
                ON sales.OrderItemID
                 = returns.OrderItemID

            GROUP BY sales.CategoryID
        )

        SELECT
            sales.CategoryID,
            sales.DepartmentName,
            sales.CategoryName,
            sales.TotalUnitsSold,

            COALESCE(
                returns.TotalReturnedUnits,
                0
            ) AS TotalReturnedUnits,

            CAST(
                100.0
                * COALESCE(
                    returns.TotalReturnedUnits,
                    0
                )
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct,

            sales.RevenueBeforeReturns,

            COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS TotalRefundAmount

        FROM CategorySales AS sales

        LEFT JOIN CategoryReturns AS returns
            ON sales.CategoryID
             = returns.CategoryID

        ORDER BY
            UnitReturnRatePct DESC;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 5. Brand Return Performance
# =============================================================================

def get_brand_returns(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.BrandID,
                sales.BrandName,
                sales.Quantity,
                sales.NetSalesAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        BrandSales AS
        (
            SELECT
                BrandID,

                MAX(BrandName)
                    AS BrandName,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns

            FROM FilteredSales

            GROUP BY BrandID
        ),

        BrandReturns AS
        (
            SELECT
                sales.BrandID,

                SUM(returns.TotalReturnedQuantity)
                    AS TotalReturnedUnits,

                SUM(returns.TotalRefundAmount)
                    AS TotalRefundAmount

            FROM FilteredSales AS sales

            INNER JOIN dbo.vw_ReturnAnalysis AS returns
                ON sales.OrderItemID
                 = returns.OrderItemID

            GROUP BY sales.BrandID
        )

        SELECT
            sales.BrandID,
            sales.BrandName,
            sales.TotalUnitsSold,

            COALESCE(
                returns.TotalReturnedUnits,
                0
            ) AS TotalReturnedUnits,

            CAST(
                100.0
                * COALESCE(
                    returns.TotalReturnedUnits,
                    0
                )
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct,

            sales.RevenueBeforeReturns,

            COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS TotalRefundAmount

        FROM BrandSales AS sales

        LEFT JOIN BrandReturns AS returns
            ON sales.BrandID
             = returns.BrandID

        ORDER BY
            UnitReturnRatePct DESC;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )


# =============================================================================
# 6. Channel Return Performance
# =============================================================================

def get_channel_returns(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
):

    return run_query(
        f"""
        WITH FilteredSales AS
        (
            SELECT
                sales.OrderItemID,
                sales.ChannelID,
                sales.ChannelName,
                sales.Quantity,
                sales.NetSalesAmount

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        ),

        ChannelSales AS
        (
            SELECT
                ChannelID,

                MAX(ChannelName)
                    AS ChannelName,

                SUM(Quantity)
                    AS TotalUnitsSold,

                SUM(NetSalesAmount)
                    AS RevenueBeforeReturns

            FROM FilteredSales

            GROUP BY ChannelID
        ),

        ChannelReturns AS
        (
            SELECT
                sales.ChannelID,

                SUM(returns.TotalReturnedQuantity)
                    AS TotalReturnedUnits,

                SUM(returns.TotalRefundAmount)
                    AS TotalRefundAmount

            FROM FilteredSales AS sales

            INNER JOIN dbo.vw_ReturnAnalysis AS returns
                ON sales.OrderItemID
                 = returns.OrderItemID

            GROUP BY sales.ChannelID
        )

        SELECT
            sales.ChannelID,
            sales.ChannelName,
            sales.TotalUnitsSold,

            COALESCE(
                returns.TotalReturnedUnits,
                0
            ) AS TotalReturnedUnits,

            CAST(
                100.0
                * COALESCE(
                    returns.TotalReturnedUnits,
                    0
                )
                /
                NULLIF(
                    sales.TotalUnitsSold,
                    0
                )
                AS DECIMAL(10,2)
            ) AS UnitReturnRatePct,

            sales.RevenueBeforeReturns,

            COALESCE(
                returns.TotalRefundAmount,
                0
            ) AS TotalRefundAmount

        FROM ChannelSales AS sales

        LEFT JOIN ChannelReturns AS returns
            ON sales.ChannelID
             = returns.ChannelID

        ORDER BY
            UnitReturnRatePct DESC;
        """,

        _params(
            start_date,
            end_date,
            emirate_id,
            store_id,
            channel_id,
            department_id,
            category_id,
            brand_id,
        ),
    )