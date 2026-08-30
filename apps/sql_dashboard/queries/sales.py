"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/sales.py
Purpose     : Sales Dashboard analytical queries
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Helpers
# =============================================================================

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


# =============================================================================
# KPI Summary
# =============================================================================

def get_sales_kpis(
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
                COALESCE(SUM(sales.NetSalesAmount), 0)
                /
                NULLIF(COUNT(DISTINCT sales.OrderID), 0)
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                COALESCE(SUM(sales.NetSalesAmount), 0)
                /
                NULLIF(COALESCE(SUM(sales.Quantity), 0), 0)
                AS DECIMAL(18,2)
            ) AS AverageSellingPrice,

            CAST(
                100.0
                * COALESCE(SUM(sales.GrossProfitAmount), 0)
                /
                NULLIF(
                    COALESCE(SUM(sales.NetSalesAmount), 0),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                100.0
                * COALESCE(SUM(sales.DiscountAmount), 0)
                /
                NULLIF(
                    COALESCE(SUM(sales.GrossSalesAmount), 0),
                    0
                )
                AS DECIMAL(10,2)
            ) AS EffectiveDiscountRatePct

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
# Monthly Trend
# =============================================================================

def get_monthly_sales(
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
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth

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
# Channel Performance
# =============================================================================

def get_channel_sales(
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
            sales.ChannelName,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                SUM(sales.NetSalesAmount)
                / NULLIF(COUNT(DISTINCT sales.OrderID), 0)
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY sales.ChannelName

        ORDER BY TotalRevenue DESC;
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
# Day of Week
# =============================================================================

def get_day_of_week_sales(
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
            sales.DayOfWeekName,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY sales.DayOfWeekName;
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
# Department Performance
# =============================================================================

def get_department_sales(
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
            sales.DepartmentName,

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
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY sales.DepartmentName

        ORDER BY TotalRevenue DESC;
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
# Category Performance
# =============================================================================

def get_category_sales(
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
            sales.DepartmentName,
            sales.CategoryName,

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
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.DepartmentName,
            sales.CategoryName

        ORDER BY TotalRevenue DESC;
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
# Brand Performance
# =============================================================================

def get_brand_sales(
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
            sales.BrandName,
            sales.BrandTier,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.BrandName,
            sales.BrandTier

        ORDER BY TotalRevenue DESC;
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
# Top Products
# =============================================================================

def get_top_products(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
    top_n=15,
):
    top_n = max(1, min(int(top_n), 100))

    return run_query(
        f"""
        SELECT TOP ({top_n})
            sales.ProductID,
            sales.SKU,
            sales.ProductName,
            sales.BrandName,
            sales.CategoryName,
            sales.DepartmentName,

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
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.ProductID,
            sales.SKU,
            sales.ProductName,
            sales.BrandName,
            sales.CategoryName,
            sales.DepartmentName

        ORDER BY TotalRevenue DESC;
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
# Order Value Distribution
# =============================================================================

def get_order_value_distribution(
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
        WITH FilteredOrderValue AS
        (
            SELECT
                sales.OrderID,
                SUM(sales.NetSalesAmount) AS OrderRevenue

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY sales.OrderID
        ),
        ClassifiedOrders AS
        (
            SELECT
                OrderID,
                OrderRevenue,

                CASE
                    WHEN OrderRevenue < 100
                        THEN '< 100'
                    WHEN OrderRevenue < 250
                        THEN '100 - 249'
                    WHEN OrderRevenue < 500
                        THEN '250 - 499'
                    WHEN OrderRevenue < 1000
                        THEN '500 - 999'
                    WHEN OrderRevenue < 2500
                        THEN '1K - 2.49K'
                    ELSE '2.5K+'
                END AS OrderValueBand,

                CASE
                    WHEN OrderRevenue < 100 THEN 1
                    WHEN OrderRevenue < 250 THEN 2
                    WHEN OrderRevenue < 500 THEN 3
                    WHEN OrderRevenue < 1000 THEN 4
                    WHEN OrderRevenue < 2500 THEN 5
                    ELSE 6
                END AS BandSort

            FROM FilteredOrderValue
        )

        SELECT
            OrderValueBand,
            COUNT(*) AS TotalOrders,
            SUM(OrderRevenue) AS TotalRevenue

        FROM ClassifiedOrders

        GROUP BY
            OrderValueBand,
            BandSort

        ORDER BY BandSort;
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