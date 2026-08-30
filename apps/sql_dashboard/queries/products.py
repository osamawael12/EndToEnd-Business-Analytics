"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/products.py
Purpose     : Product portfolio and profitability queries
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
# 1. Product KPI Summary
# =============================================================================

def get_product_kpis(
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
            COUNT(DISTINCT sales.ProductID)
                AS ProductsSold,

            COUNT(DISTINCT sales.BrandID)
                AS BrandsSold,

            COUNT(DISTINCT sales.CategoryID)
                AS CategoriesSold,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.COGSAmount)
                AS TotalCOGS,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            SUM(sales.DiscountAmount)
                AS TotalDiscountAmount,

            SUM(sales.GrossSalesAmount)
                AS TotalGrossSales,

            CAST(
                SUM(sales.NetSalesAmount)
                / NULLIF(SUM(sales.Quantity), 0)
                AS DECIMAL(18,2)
            ) AS AverageSellingPrice,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                / NULLIF(SUM(sales.NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                100.0 * SUM(sales.DiscountAmount)
                / NULLIF(SUM(sales.GrossSalesAmount), 0)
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
# 2. Product Performance
# =============================================================================

def get_product_performance(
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
            sales.ProductID,
            sales.SKU,
            sales.ProductName,
            sales.BrandName,
            sales.BrandTier,
            sales.SubcategoryName,
            sales.CategoryName,
            sales.DepartmentName,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS TotalCustomers,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.GrossSalesAmount)
                AS TotalGrossSales,

            SUM(sales.DiscountAmount)
                AS TotalDiscountAmount,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.COGSAmount)
                AS TotalCOGS,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                SUM(sales.NetSalesAmount)
                / NULLIF(SUM(sales.Quantity), 0)
                AS DECIMAL(18,2)
            ) AS AverageSellingPrice,

            CAST(
                100.0 * SUM(sales.DiscountAmount)
                / NULLIF(SUM(sales.GrossSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS EffectiveDiscountRatePct,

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
            sales.BrandTier,
            sales.SubcategoryName,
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
# 3. Category Performance
# =============================================================================

def get_category_performance(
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

            COUNT(DISTINCT sales.ProductID)
                AS ProductsSold,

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
# 4. Brand Performance
# =============================================================================

def get_brand_performance(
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
            sales.BrandID,
            sales.BrandName,
            sales.BrandTier,

            COUNT(DISTINCT sales.ProductID)
                AS ProductsSold,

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
            sales.BrandID,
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
# 5. Product Performance Matrix
# =============================================================================

def get_product_matrix(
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
        WITH ProductPerformance AS
        (
            SELECT
                sales.ProductID,
                sales.SKU,
                sales.ProductName,
                sales.BrandName,
                sales.CategoryName,

                SUM(sales.Quantity)
                    AS TotalUnitsSold,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue,

                SUM(sales.GrossProfitAmount)
                    AS TotalGrossProfit

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY
                sales.ProductID,
                sales.SKU,
                sales.ProductName,
                sales.BrandName,
                sales.CategoryName
        ),

        Benchmarks AS
        (
            SELECT
                AVG(TotalRevenue)
                    AS AverageProductRevenue,

                100.0 * SUM(TotalGrossProfit)
                / NULLIF(SUM(TotalRevenue), 0)
                    AS PortfolioGrossMarginPct

            FROM ProductPerformance
        )

        SELECT
            product.ProductID,
            product.SKU,
            product.ProductName,
            product.BrandName,
            product.CategoryName,
            product.TotalUnitsSold,
            product.TotalRevenue,
            product.TotalGrossProfit,

            CAST(
                100.0 * product.TotalGrossProfit
                / NULLIF(product.TotalRevenue, 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                benchmark.AverageProductRevenue
                AS DECIMAL(18,2)
            ) AS AverageProductRevenue,

            CAST(
                benchmark.PortfolioGrossMarginPct
                AS DECIMAL(10,2)
            ) AS PortfolioGrossMarginPct,

            CASE
                WHEN
                    product.TotalRevenue
                        >= benchmark.AverageProductRevenue

                    AND

                    100.0 * product.TotalGrossProfit
                    / NULLIF(product.TotalRevenue, 0)
                        >= benchmark.PortfolioGrossMarginPct

                    THEN 'Star Product'

                WHEN
                    product.TotalRevenue
                        >= benchmark.AverageProductRevenue

                    AND

                    100.0 * product.TotalGrossProfit
                    / NULLIF(product.TotalRevenue, 0)
                        < benchmark.PortfolioGrossMarginPct

                    THEN 'Volume Driver / Margin Opportunity'

                WHEN
                    product.TotalRevenue
                        < benchmark.AverageProductRevenue

                    AND

                    100.0 * product.TotalGrossProfit
                    / NULLIF(product.TotalRevenue, 0)
                        >= benchmark.PortfolioGrossMarginPct

                    THEN 'Niche High Margin'

                ELSE 'Low Performer'
            END AS ProductClassification

        FROM ProductPerformance AS product

        CROSS JOIN Benchmarks AS benchmark

        ORDER BY product.TotalRevenue DESC;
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
# 6. Discount Band Profitability
# =============================================================================

def get_discount_band_performance(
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
        WITH DiscountClassification AS
        (
            SELECT
                sales.Quantity,
                sales.GrossSalesAmount,
                sales.DiscountAmount,
                sales.NetSalesAmount,
                sales.GrossProfitAmount,

                CASE
                    WHEN sales.DiscountRate = 0
                        THEN 'No Discount'

                    WHEN sales.DiscountRate <= 0.05
                        THEN '0-5%'

                    WHEN sales.DiscountRate <= 0.10
                        THEN '5-10%'

                    WHEN sales.DiscountRate <= 0.20
                        THEN '10-20%'

                    WHEN sales.DiscountRate <= 0.30
                        THEN '20-30%'

                    ELSE '30%+'
                END AS DiscountBand,

                CASE
                    WHEN sales.DiscountRate = 0 THEN 1
                    WHEN sales.DiscountRate <= 0.05 THEN 2
                    WHEN sales.DiscountRate <= 0.10 THEN 3
                    WHEN sales.DiscountRate <= 0.20 THEN 4
                    WHEN sales.DiscountRate <= 0.30 THEN 5
                    ELSE 6
                END AS BandSort

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}
        )

        SELECT
            DiscountBand,

            COUNT(*) AS OrderItemRows,

            SUM(Quantity)
                AS TotalUnitsSold,

            SUM(GrossSalesAmount)
                AS TotalGrossSales,

            SUM(DiscountAmount)
                AS TotalDiscountAmount,

            SUM(NetSalesAmount)
                AS TotalRevenue,

            SUM(GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                100.0 * SUM(GrossProfitAmount)
                / NULLIF(SUM(NetSalesAmount), 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM DiscountClassification

        GROUP BY
            DiscountBand,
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


# =============================================================================
# 7. Product Pareto
# =============================================================================

def get_product_pareto(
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
        WITH ProductRevenue AS
        (
            SELECT
                sales.ProductID,
                sales.SKU,
                sales.ProductName,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY
                sales.ProductID,
                sales.SKU,
                sales.ProductName
        ),

        Pareto AS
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
                ) AS ProductRank,

                COUNT(*) OVER ()
                    AS TotalProducts,

                SUM(TotalRevenue) OVER ()
                    AS PortfolioRevenue,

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
            ProductRank,
            TotalProducts,
            TotalRevenue,

            CAST(
                100.0 * ProductRank
                / NULLIF(TotalProducts, 0)
                AS DECIMAL(10,2)
            ) AS CumulativeProductPct,

            CAST(
                100.0 * CumulativeRevenue
                / NULLIF(PortfolioRevenue, 0)
                AS DECIMAL(10,2)
            ) AS CumulativeRevenuePct

        FROM Pareto

        ORDER BY ProductRank;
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
# 8. High-Revenue / Low-Margin Watchlist
# =============================================================================

def get_margin_opportunities(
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
        WITH ProductPerformance AS
        (
            SELECT
                sales.ProductID,
                sales.SKU,
                sales.ProductName,
                sales.BrandName,
                sales.CategoryName,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue,

                SUM(sales.GrossProfitAmount)
                    AS TotalGrossProfit,

                SUM(sales.DiscountAmount)
                    AS TotalDiscountAmount,

                SUM(sales.GrossSalesAmount)
                    AS TotalGrossSales

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY
                sales.ProductID,
                sales.SKU,
                sales.ProductName,
                sales.BrandName,
                sales.CategoryName
        ),

        Benchmark AS
        (
            SELECT
                AVG(TotalRevenue)
                    AS AverageProductRevenue,

                100.0 * SUM(TotalGrossProfit)
                / NULLIF(SUM(TotalRevenue), 0)
                    AS PortfolioGrossMarginPct

            FROM ProductPerformance
        )

        SELECT
            product.ProductID,
            product.SKU,
            product.ProductName,
            product.BrandName,
            product.CategoryName,
            product.TotalRevenue,
            product.TotalGrossProfit,

            CAST(
                100.0 * product.TotalGrossProfit
                / NULLIF(product.TotalRevenue, 0)
                AS DECIMAL(10,2)
            ) AS GrossMarginPct,

            CAST(
                100.0 * product.TotalDiscountAmount
                / NULLIF(product.TotalGrossSales, 0)
                AS DECIMAL(10,2)
            ) AS EffectiveDiscountRatePct,

            CAST(
                benchmark.PortfolioGrossMarginPct
                AS DECIMAL(10,2)
            ) AS PortfolioGrossMarginPct

        FROM ProductPerformance AS product

        CROSS JOIN Benchmark AS benchmark

        WHERE
            product.TotalRevenue
                >= benchmark.AverageProductRevenue

            AND

            100.0 * product.TotalGrossProfit
            / NULLIF(product.TotalRevenue, 0)
                < benchmark.PortfolioGrossMarginPct

        ORDER BY
            product.TotalRevenue DESC;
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