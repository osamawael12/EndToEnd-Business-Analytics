"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/stores.py
Purpose     : Store performance, productivity and growth queries
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Shared Filters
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

    AND sales.StoreID IS NOT NULL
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
# 1. Store KPI Summary
# =============================================================================

def get_store_kpis(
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
        SELECT
            COUNT(DISTINCT sales.StoreID)
                AS ActiveSellingStores,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS TotalCustomers,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                SUM(sales.NetSalesAmount)
                / NULLIF(
                    COUNT(DISTINCT sales.OrderID),
                    0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                / NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL};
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
# 2. Store Performance & Productivity
# =============================================================================

def get_store_performance(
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
        SELECT
            sales.StoreID,
            sales.StoreName,

            MAX(sales.StoreType)
                AS StoreType,

            MAX(store.StoreSizeSqM)
                AS StoreSizeSqM,

            MAX(emirate.EmirateName)
                AS EmirateName,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS TotalCustomers,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                SUM(sales.NetSalesAmount)
                /
                NULLIF(
                    COUNT(DISTINCT sales.OrderID),
                    0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                /
                NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                SUM(sales.NetSalesAmount)
                /
                NULLIF(
                    MAX(store.StoreSizeSqM),
                    0
                )
                AS DECIMAL(18,2)
            ) AS RevenuePerSquareMeter,

            CAST(
                SUM(sales.GrossProfitAmount)
                /
                NULLIF(
                    MAX(store.StoreSizeSqM),
                    0
                )
                AS DECIMAL(18,2)
            ) AS GrossProfitPerSquareMeter

        FROM dbo.vw_SalesDetail AS sales

        INNER JOIN dbo.Stores AS store
            ON sales.StoreID = store.StoreID

        INNER JOIN dbo.Emirates AS emirate
            ON store.EmirateID = emirate.EmirateID

        WHERE {FILTER_SQL}

        GROUP BY
            sales.StoreID,
            sales.StoreName

        ORDER BY
            TotalRevenue DESC;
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
# 3. Monthly Store Performance
# =============================================================================

def get_monthly_store_performance(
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
        SELECT
            sales.StoreID,
            sales.StoreName,
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                /
                NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.StoreID,
            sales.StoreName,
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth

        ORDER BY
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.StoreName;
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
# 4. Store Revenue Concentration
# =============================================================================

def get_store_concentration(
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
        WITH StoreRevenue AS
        (
            SELECT
                sales.StoreID,
                sales.StoreName,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY
                sales.StoreID,
                sales.StoreName
        ),

        StoreContribution AS
        (
            SELECT
                StoreID,
                StoreName,
                TotalRevenue,

                ROW_NUMBER() OVER
                (
                    ORDER BY
                        TotalRevenue DESC,
                        StoreID
                ) AS RevenueRank,

                SUM(TotalRevenue) OVER ()
                    AS TotalStoreRevenue,

                SUM(TotalRevenue) OVER
                (
                    ORDER BY
                        TotalRevenue DESC,
                        StoreID

                    ROWS BETWEEN
                        UNBOUNDED PRECEDING
                        AND CURRENT ROW
                ) AS CumulativeRevenue

            FROM StoreRevenue
        )

        SELECT
            StoreID,
            StoreName,
            RevenueRank,
            TotalRevenue,

            CAST(
                100.0 * TotalRevenue
                /
                NULLIF(
                    TotalStoreRevenue,
                    0
                )
                AS DECIMAL(10,2)
            ) AS RevenueContributionPct,

            CAST(
                100.0 * CumulativeRevenue
                /
                NULLIF(
                    TotalStoreRevenue,
                    0
                )
                AS DECIMAL(10,2)
            ) AS CumulativeRevenuePct

        FROM StoreContribution

        ORDER BY RevenueRank;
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
# 5. Store Performance Matrix
# =============================================================================

def get_store_matrix(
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
        WITH StorePerformance AS
        (
            SELECT
                sales.StoreID,
                sales.StoreName,

                MAX(store.StoreSizeSqM)
                    AS StoreSizeSqM,

                MAX(emirate.EmirateName)
                    AS EmirateName,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue,

                SUM(sales.GrossProfitAmount)
                    AS TotalGrossProfit,

                COUNT(DISTINCT sales.OrderID)
                    AS TotalOrders

            FROM dbo.vw_SalesDetail AS sales

            INNER JOIN dbo.Stores AS store
                ON sales.StoreID = store.StoreID

            INNER JOIN dbo.Emirates AS emirate
                ON store.EmirateID = emirate.EmirateID

            WHERE {FILTER_SQL}

            GROUP BY
                sales.StoreID,
                sales.StoreName
        ),

        Metrics AS
        (
            SELECT
                *,

                100.0 * TotalGrossProfit
                /
                NULLIF(
                    TotalRevenue,
                    0
                ) AS GrossMarginPct,

                TotalRevenue
                /
                NULLIF(
                    StoreSizeSqM,
                    0
                ) AS RevenuePerSquareMeter

            FROM StorePerformance
        ),

        Benchmark AS
        (
            SELECT
                AVG(TotalRevenue)
                    AS AverageStoreRevenue,

                AVG(RevenuePerSquareMeter)
                    AS AverageRevenuePerSquareMeter

            FROM Metrics
        )

        SELECT
            metrics.StoreID,
            metrics.StoreName,
            metrics.EmirateName,
            metrics.StoreSizeSqM,
            metrics.TotalOrders,
            metrics.TotalRevenue,
            metrics.TotalGrossProfit,

            CAST(
                metrics.GrossMarginPct
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                metrics.RevenuePerSquareMeter
                AS DECIMAL(18,2)
            ) AS RevenuePerSquareMeter,

            CAST(
                benchmark.AverageStoreRevenue
                AS DECIMAL(18,2)
            ) AS AverageStoreRevenue,

            CAST(
                benchmark.AverageRevenuePerSquareMeter
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerSquareMeter,

            CASE
                WHEN
                    metrics.TotalRevenue
                        >= benchmark.AverageStoreRevenue

                    AND

                    metrics.RevenuePerSquareMeter
                        >= benchmark.AverageRevenuePerSquareMeter

                    THEN 'Top Performer'

                WHEN
                    metrics.TotalRevenue
                        >= benchmark.AverageStoreRevenue

                    THEN 'High Revenue / Productivity Opportunity'

                WHEN
                    metrics.RevenuePerSquareMeter
                        >= benchmark.AverageRevenuePerSquareMeter

                    THEN 'Efficient Store'

                ELSE 'Performance Opportunity'
            END AS StoreClassification

        FROM Metrics AS metrics

        CROSS JOIN Benchmark AS benchmark

        ORDER BY
            metrics.TotalRevenue DESC;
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
# 6. Emirate Store Performance
# =============================================================================

def get_store_emirate_performance(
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
        SELECT
            emirate.EmirateName,

            COUNT(DISTINCT sales.StoreID)
                AS SellingStores,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                /
                NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        INNER JOIN dbo.Stores AS store
            ON sales.StoreID = store.StoreID

        INNER JOIN dbo.Emirates AS emirate
            ON store.EmirateID = emirate.EmirateID

        WHERE {FILTER_SQL}

        GROUP BY
            emirate.EmirateName

        ORDER BY
            TotalRevenue DESC;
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