"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : streamlit/sql_dashboard/queries/executive.py
Purpose : Executive Dashboard SQL queries
===============================================================================
"""

from __future__ import annotations

from .common import run_query


def get_executive_kpis(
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
        """
        SELECT
            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS TotalCustomers,

            COALESCE(
                SUM(sales.Quantity),
                0
            ) AS TotalUnitsSold,

            COALESCE(
                SUM(sales.NetSalesAmount),
                0
            ) AS TotalRevenue,

            COALESCE(
                SUM(sales.GrossProfitAmount),
                0
            ) AS TotalGrossProfit,

            COALESCE(
                SUM(sales.COGSAmount),
                0
            ) AS TotalCOGS,

            COALESCE(
                SUM(sales.DiscountAmount),
                0
            ) AS TotalDiscountAmount,

            COALESCE(
                SUM(sales.GrossSalesAmount),
                0
            ) AS TotalGrossSales,

            CAST(
                COALESCE(
                    SUM(sales.NetSalesAmount),
                    0
                )
                /
                NULLIF(
                    COUNT(
                        DISTINCT sales.OrderID
                    ),
                    0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0
                * COALESCE(
                    SUM(
                        sales.GrossProfitAmount
                    ),
                    0
                )
                /
                NULLIF(
                    COALESCE(
                        SUM(
                            sales.NetSalesAmount
                        ),
                        0
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            sales.OrderDate >= :start_date
            AND sales.OrderDate <= :end_date

            AND (
                :emirate_id IS NULL
                OR sales.BillingEmirateID
                    = :emirate_id
            )

            AND (
                :store_id IS NULL
                OR sales.StoreID
                    = :store_id
            )

            AND (
                :channel_id IS NULL
                OR sales.ChannelID
                    = :channel_id
            )

            AND (
                :department_id IS NULL
                OR sales.DepartmentID
                    = :department_id
            )

            AND (
                :category_id IS NULL
                OR sales.CategoryID
                    = :category_id
            )

            AND (
                :brand_id IS NULL
                OR sales.BrandID
                    = :brand_id
            );
        """,

        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
            "store_id": store_id,
            "channel_id": channel_id,
            "department_id": department_id,
            "category_id": category_id,
            "brand_id": brand_id,
        },
    )


def get_monthly_trend(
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
        """
        SELECT
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth,

            COUNT(
                DISTINCT sales.OrderID
            ) AS TotalOrders,

            SUM(sales.Quantity)
                AS TotalUnitsSold,

            SUM(sales.NetSalesAmount)
                AS TotalRevenue,

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            sales.OrderDate >= :start_date
            AND sales.OrderDate <= :end_date

            AND (
                :emirate_id IS NULL
                OR sales.BillingEmirateID
                    = :emirate_id
            )

            AND (
                :store_id IS NULL
                OR sales.StoreID
                    = :store_id
            )

            AND (
                :channel_id IS NULL
                OR sales.ChannelID
                    = :channel_id
            )

            AND (
                :department_id IS NULL
                OR sales.DepartmentID
                    = :department_id
            )

            AND (
                :category_id IS NULL
                OR sales.CategoryID
                    = :category_id
            )

            AND (
                :brand_id IS NULL
                OR sales.BrandID
                    = :brand_id
            )

        GROUP BY
            sales.SalesYear,
            sales.SalesMonthNumber,
            sales.SalesYearMonth

        ORDER BY
            sales.SalesYear,
            sales.SalesMonthNumber;
        """,

        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
            "store_id": store_id,
            "channel_id": channel_id,
            "department_id": department_id,
            "category_id": category_id,
            "brand_id": brand_id,
        },
    )


def get_revenue_by_emirate(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            BillingEmirateName
                AS EmirateName,

            SUM(NetSalesAmount)
                AS TotalRevenue,

            SUM(GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

        GROUP BY
            BillingEmirateName

        ORDER BY
            TotalRevenue DESC;
        """,

        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


def get_channel_performance(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            ChannelName,

            COUNT(DISTINCT OrderID)
                AS TotalOrders,

            SUM(NetSalesAmount)
                AS TotalRevenue,

            SUM(GrossProfitAmount)
                AS TotalGrossProfit

        FROM dbo.vw_SalesDetail

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

        GROUP BY
            ChannelName

        ORDER BY
            TotalRevenue DESC;
        """,

        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


def get_top_categories(
    start_date,
    end_date,
    top_n=10,
):

    top_n = max(
        1,
        min(
            int(top_n),
            50,
        ),
    )


    query = f"""
    SELECT TOP ({top_n})
        CategoryName,

        SUM(NetSalesAmount)
            AS TotalRevenue,

        SUM(GrossProfitAmount)
            AS TotalGrossProfit,

        SUM(Quantity)
            AS TotalUnitsSold

    FROM dbo.vw_SalesDetail

    WHERE
        OrderDate >= :start_date
        AND OrderDate <= :end_date

    GROUP BY
        CategoryName

    ORDER BY
        TotalRevenue DESC;
    """


    return run_query(
        query,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )