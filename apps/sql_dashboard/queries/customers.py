"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/customers.py
Purpose     : Customer analytics, RFM, inactivity and cohort retention
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Shared Transaction Filters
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
    """Build the standard parameter dictionary."""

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
# 1. Customer KPI Summary
# Selected-period analysis
# =============================================================================

def get_customer_kpis(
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
        WITH CustomerPeriod AS
        (
            SELECT
                sales.CustomerID,

                COUNT(DISTINCT sales.OrderID)
                    AS TotalOrders,

                SUM(sales.Quantity)
                    AS TotalUnits,

                SUM(sales.NetSalesAmount)
                    AS TotalRevenue,

                SUM(sales.GrossProfitAmount)
                    AS TotalGrossProfit

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY sales.CustomerID
        )

        SELECT
            COUNT(*)
                AS PurchasingCustomers,

            COALESCE(
                SUM(TotalOrders),
                0
            ) AS TotalOrders,

            COALESCE(
                SUM(TotalUnits),
                0
            ) AS TotalUnits,

            COALESCE(
                SUM(TotalRevenue),
                0
            ) AS TotalRevenue,

            COALESCE(
                SUM(TotalGrossProfit),
                0
            ) AS TotalGrossProfit,

            CAST(
                AVG(TotalOrders * 1.0)
                AS DECIMAL(18,2)
            ) AS AverageOrdersPerCustomer,

            CAST(
                AVG(TotalRevenue)
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerCustomer,

            CAST(
                SUM(TotalRevenue)
                / NULLIF(
                    SUM(TotalOrders),
                    0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0
                * SUM(TotalGrossProfit)
                / NULLIF(
                    SUM(TotalRevenue),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM CustomerPeriod;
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
# 2. Top Customers
# Selected-period analysis
# =============================================================================

def get_top_customers(
    start_date,
    end_date,
    emirate_id=None,
    store_id=None,
    channel_id=None,
    department_id=None,
    category_id=None,
    brand_id=None,
    top_n=20,
):

    top_n = max(
        1,
        min(
            int(top_n),
            100,
        ),
    )

    return run_query(
        f"""
        SELECT TOP ({top_n})

            sales.CustomerID,
            sales.CustomerNumber,

            COUNT(DISTINCT sales.OrderID)
                AS TotalOrders,

            SUM(sales.Quantity)
                AS TotalUnits,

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
            ) AS AverageOrderValue

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            sales.CustomerID,
            sales.CustomerNumber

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
# 3. Repeat Purchase Distribution
# Lifetime analysis
# =============================================================================

def get_repeat_purchase_distribution():

    return run_query(
        """
        WITH FrequencyBands AS
        (
            SELECT
                CustomerID,
                TotalCompletedOrders,

                CASE
                    WHEN TotalCompletedOrders = 1
                        THEN '1 Order'

                    WHEN TotalCompletedOrders = 2
                        THEN '2 Orders'

                    WHEN TotalCompletedOrders
                         BETWEEN 3 AND 5
                        THEN '3-5 Orders'

                    ELSE '6+ Orders'
                END AS PurchaseFrequencyBand,

                CASE
                    WHEN TotalCompletedOrders = 1
                        THEN 1

                    WHEN TotalCompletedOrders = 2
                        THEN 2

                    WHEN TotalCompletedOrders
                         BETWEEN 3 AND 5
                        THEN 3

                    ELSE 4
                END AS BandSort

            FROM dbo.vw_CustomerSummary
        )

        SELECT
            PurchaseFrequencyBand,

            COUNT(*)
                AS TotalCustomers,

            CAST(
                100.0 * COUNT(*)
                /
                NULLIF(
                    SUM(COUNT(*)) OVER (),
                    0
                )
                AS DECIMAL(10,2)
            ) AS CustomerSharePct

        FROM FrequencyBands

        GROUP BY
            PurchaseFrequencyBand,
            BandSort

        ORDER BY BandSort;
        """,
        {},
    )


# =============================================================================
# 4. Loyalty Comparison
# Lifetime analysis
# Association only — not causal
# =============================================================================

def get_loyalty_comparison():

    return run_query(
        """
        SELECT
            CASE
                WHEN IsLoyaltyMember = 1
                    THEN 'Loyalty Member'

                ELSE 'Non-Loyalty Member'
            END AS LoyaltyStatus,

            COUNT(*)
                AS TotalCustomers,

            SUM(TotalCompletedOrders)
                AS TotalOrders,

            SUM(TotalUnitsPurchased)
                AS TotalUnits,

            SUM(LifetimeRevenue)
                AS TotalRevenue,

            SUM(LifetimeGrossProfit)
                AS TotalGrossProfit,

            CAST(
                AVG(
                    TotalCompletedOrders * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrdersPerCustomer,

            CAST(
                AVG(LifetimeRevenue)
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerCustomer,

            CAST(
                SUM(LifetimeRevenue)
                /
                NULLIF(
                    SUM(TotalCompletedOrders),
                    0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrderValue,

            CAST(
                100.0 * SUM(LifetimeGrossProfit)
                /
                NULLIF(
                    SUM(LifetimeRevenue),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_CustomerSummary

        GROUP BY IsLoyaltyMember

        ORDER BY
            AverageRevenuePerCustomer DESC;
        """,
        {},
    )


# =============================================================================
# 5. Acquisition Channel Performance
# Lifetime analysis
# =============================================================================

def get_acquisition_channel_performance():

    return run_query(
        """
        SELECT
            AcquisitionChannel,

            COUNT(*)
                AS TotalCustomers,

            SUM(TotalCompletedOrders)
                AS TotalOrders,

            SUM(LifetimeRevenue)
                AS TotalRevenue,

            SUM(LifetimeGrossProfit)
                AS TotalGrossProfit,

            CAST(
                AVG(
                    TotalCompletedOrders * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrdersPerCustomer,

            CAST(
                AVG(LifetimeRevenue)
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerCustomer,

            CAST(
                100.0 * SUM(LifetimeGrossProfit)
                /
                NULLIF(
                    SUM(LifetimeRevenue),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_CustomerSummary

        GROUP BY AcquisitionChannel

        ORDER BY
            TotalRevenue DESC;
        """,
        {},
    )


# =============================================================================
# 6. Customer Inactivity Summary
# Lifetime analysis
# =============================================================================

def get_inactivity_summary():

    return run_query(
        """
        WITH AnalysisDate AS
        (
            SELECT
                DATEADD(
                    DAY,
                    1,
                    MAX(LastPurchaseDate)
                ) AS AnalysisDate

            FROM dbo.vw_CustomerSummary
        ),

        CustomerActivity AS
        (
            SELECT
                customer.CustomerID,
                customer.TotalCompletedOrders,
                customer.LifetimeRevenue,

                DATEDIFF(
                    DAY,
                    customer.LastPurchaseDate,
                    analysis.AnalysisDate
                ) AS RecencyDays

            FROM dbo.vw_CustomerSummary
                AS customer

            CROSS JOIN AnalysisDate
                AS analysis
        ),

        Classified AS
        (
            SELECT
                CustomerID,
                TotalCompletedOrders,
                LifetimeRevenue,
                RecencyDays,

                CASE
                    WHEN RecencyDays <= 30
                        THEN 'Recently Active'

                    WHEN RecencyDays <= 60
                        THEN 'Active'

                    WHEN RecencyDays <= 90
                        THEN 'Cooling'

                    WHEN RecencyDays <= 180
                        THEN 'At Risk'

                    ELSE 'Inactive'
                END AS ActivityStatus

            FROM CustomerActivity
        )

        SELECT
            ActivityStatus,

            COUNT(*)
                AS TotalCustomers,

            SUM(TotalCompletedOrders)
                AS HistoricalOrders,

            SUM(LifetimeRevenue)
                AS HistoricalRevenue,

            CAST(
                AVG(
                    RecencyDays * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageRecencyDays,

            CAST(
                AVG(
                    TotalCompletedOrders * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrdersPerCustomer,

            CAST(
                AVG(LifetimeRevenue)
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerCustomer

        FROM Classified

        GROUP BY ActivityStatus

        ORDER BY
            HistoricalRevenue DESC;
        """,
        {},
    )


# =============================================================================
# 7. RFM Segment Summary
# Lifetime analysis
# =============================================================================

def get_rfm_segments():

    return run_query(
        """
        WITH AnalysisDate AS
        (
            SELECT
                DATEADD(
                    DAY,
                    1,
                    MAX(LastPurchaseDate)
                ) AS AnalysisDate

            FROM dbo.vw_CustomerSummary
        ),

        CustomerRFMMetrics AS
        (
            SELECT
                customer.CustomerID,

                DATEDIFF(
                    DAY,
                    customer.LastPurchaseDate,
                    analysis.AnalysisDate
                ) AS RecencyDays,

                customer.TotalCompletedOrders
                    AS FrequencyOrders,

                customer.LifetimeRevenue
                    AS MonetaryValue

            FROM dbo.vw_CustomerSummary
                AS customer

            CROSS JOIN AnalysisDate
                AS analysis
        ),

        RFMTiles AS
        (
            SELECT
                CustomerID,
                RecencyDays,
                FrequencyOrders,
                MonetaryValue,

                NTILE(5) OVER
                (
                    ORDER BY
                        RecencyDays DESC,
                        CustomerID
                ) AS RecencyTile,

                NTILE(5) OVER
                (
                    ORDER BY
                        FrequencyOrders ASC,
                        CustomerID
                ) AS FrequencyScore,

                NTILE(5) OVER
                (
                    ORDER BY
                        MonetaryValue ASC,
                        CustomerID
                ) AS MonetaryScore

            FROM CustomerRFMMetrics
        ),

        RFMScores AS
        (
            SELECT
                CustomerID,
                RecencyDays,
                FrequencyOrders,
                MonetaryValue,

                6 - RecencyTile
                    AS RecencyScore,

                FrequencyScore,
                MonetaryScore

            FROM RFMTiles
        ),

        CustomerSegments AS
        (
            SELECT
                CustomerID,
                RecencyDays,
                FrequencyOrders,
                MonetaryValue,
                RecencyScore,
                FrequencyScore,
                MonetaryScore,

                CASE
                    WHEN
                        RecencyScore >= 4
                        AND FrequencyScore >= 4
                        THEN 'Champions'

                    WHEN
                        RecencyScore >= 3
                        AND FrequencyScore >= 4
                        THEN 'Loyal Customers'

                    WHEN
                        RecencyScore >= 4
                        AND FrequencyScore
                            BETWEEN 2 AND 3
                        THEN 'Potential Loyalists'

                    WHEN
                        RecencyScore = 5
                        AND FrequencyScore = 1
                        THEN 'New Customers'

                    WHEN
                        RecencyScore = 4
                        AND FrequencyScore = 1
                        THEN 'Promising'

                    WHEN
                        RecencyScore = 3
                        AND FrequencyScore
                            BETWEEN 2 AND 3
                        THEN 'Need Attention'

                    WHEN
                        RecencyScore <= 2
                        AND FrequencyScore >= 4
                        THEN 'Cannot Lose Them'

                    WHEN
                        RecencyScore = 2
                        AND FrequencyScore
                            BETWEEN 2 AND 3
                        THEN 'At Risk'

                    WHEN
                        RecencyScore <= 2
                        AND FrequencyScore = 1
                        THEN 'Lost'

                    ELSE 'Hibernating'
                END AS RFMSegment

            FROM RFMScores
        )

        SELECT
            RFMSegment,

            COUNT(*)
                AS TotalCustomers,

            SUM(MonetaryValue)
                AS TotalRevenue,

            CAST(
                AVG(
                    RecencyDays * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageRecencyDays,

            CAST(
                AVG(
                    FrequencyOrders * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageOrdersPerCustomer,

            CAST(
                AVG(MonetaryValue)
                AS DECIMAL(18,2)
            ) AS AverageRevenuePerCustomer

        FROM CustomerSegments

        GROUP BY RFMSegment

        ORDER BY
            TotalRevenue DESC;
        """,
        {},
    )


# =============================================================================
# 8. High-Value At-Risk Watchlist
# Lifetime RFM analysis
# =============================================================================

def get_high_value_at_risk(
    top_n=50,
):

    top_n = max(
        1,
        min(
            int(top_n),
            200,
        ),
    )

    return run_query(
        f"""
        WITH AnalysisDate AS
        (
            SELECT
                DATEADD(
                    DAY,
                    1,
                    MAX(LastPurchaseDate)
                ) AS AnalysisDate

            FROM dbo.vw_CustomerSummary
        ),

        CustomerMetrics AS
        (
            SELECT
                customer.CustomerID,
                customer.CustomerNumber,
                customer.AcquisitionChannel,
                customer.IsLoyaltyMember,
                customer.LastPurchaseDate,
                customer.TotalCompletedOrders,
                customer.LifetimeRevenue,
                customer.LifetimeGrossProfit,

                DATEDIFF(
                    DAY,
                    customer.LastPurchaseDate,
                    analysis.AnalysisDate
                ) AS RecencyDays

            FROM dbo.vw_CustomerSummary
                AS customer

            CROSS JOIN AnalysisDate
                AS analysis
        ),

        RFMScores AS
        (
            SELECT
                *,

                6 - NTILE(5) OVER
                (
                    ORDER BY
                        RecencyDays DESC,
                        CustomerID
                ) AS RecencyScore,

                NTILE(5) OVER
                (
                    ORDER BY
                        LifetimeRevenue ASC,
                        CustomerID
                ) AS MonetaryScore

            FROM CustomerMetrics
        )

        SELECT TOP ({top_n})
            CustomerID,
            CustomerNumber,
            AcquisitionChannel,
            IsLoyaltyMember,
            LastPurchaseDate,
            RecencyDays,
            TotalCompletedOrders,
            LifetimeRevenue,
            LifetimeGrossProfit,
            RecencyScore,
            MonetaryScore,

            CASE
                WHEN RecencyScore = 1
                    THEN 'Critical'

                WHEN RecencyScore = 2
                    THEN 'High'

                ELSE 'Normal'
            END AS ReactivationPriority

        FROM RFMScores

        WHERE
            RecencyScore <= 2
            AND MonetaryScore >= 4

        ORDER BY
            MonetaryScore DESC,
            LifetimeRevenue DESC,
            RecencyDays DESC;
        """,
        {},
    )


# =============================================================================
# 9. Cohort Retention
# Long-format dataset for heatmap
# =============================================================================

def get_cohort_retention(
    max_month=12,
):

    max_month = max(
        1,
        min(
            int(max_month),
            36,
        ),
    )

    return run_query(
        f"""
        WITH CustomerFirstPurchase AS
        (
            SELECT
                CustomerID,

                DATEFROMPARTS(
                    YEAR(FirstPurchaseDate),
                    MONTH(FirstPurchaseDate),
                    1
                ) AS CohortMonth

            FROM dbo.vw_CustomerSummary
        ),

        CohortSizes AS
        (
            SELECT
                CohortMonth,

                COUNT(*)
                    AS CohortSize

            FROM CustomerFirstPurchase

            GROUP BY CohortMonth
        ),

        MonthlyActivity AS
        (
            SELECT DISTINCT
                CustomerID,

                DATEFROMPARTS(
                    SalesYear,
                    SalesMonthNumber,
                    1
                ) AS ActivityMonth

            FROM dbo.vw_SalesDetail
        ),

        RetentionCounts AS
        (
            SELECT
                cohort.CohortMonth,

                DATEDIFF(
                    MONTH,
                    cohort.CohortMonth,
                    activity.ActivityMonth
                ) AS CohortIndex,

                COUNT(
                    DISTINCT cohort.CustomerID
                ) AS ActiveCustomers

            FROM CustomerFirstPurchase
                AS cohort

            INNER JOIN MonthlyActivity
                AS activity

                ON cohort.CustomerID
                 = activity.CustomerID

            WHERE
                activity.ActivityMonth
                    >= cohort.CohortMonth

            GROUP BY
                cohort.CohortMonth,

                DATEDIFF(
                    MONTH,
                    cohort.CohortMonth,
                    activity.ActivityMonth
                )
        )

        SELECT
            retention.CohortMonth,

            CONVERT(
                CHAR(7),
                retention.CohortMonth,
                126
            ) AS CohortYearMonth,

            retention.CohortIndex,

            cohort.CohortSize,

            retention.ActiveCustomers,

            CAST(
                100.0
                * retention.ActiveCustomers
                /
                NULLIF(
                    cohort.CohortSize,
                    0
                )
                AS DECIMAL(10,2)
            ) AS RetentionPct

        FROM RetentionCounts
            AS retention

        INNER JOIN CohortSizes
            AS cohort

            ON retention.CohortMonth
             = cohort.CohortMonth

        WHERE
            retention.CohortIndex
                BETWEEN 0 AND {max_month}

        ORDER BY
            retention.CohortMonth,
            retention.CohortIndex;
        """,
        {},
    )


# =============================================================================
# 10. Weighted Retention Curve
# Correctly excludes cohorts that have not matured to each CohortIndex
# =============================================================================

def get_retention_curve(
    max_month=12,
):

    max_month = max(
        1,
        min(
            int(max_month),
            36,
        ),
    )

    return run_query(
        f"""
        WITH DatasetEnd AS
        (
            SELECT
                DATEFROMPARTS(
                    YEAR(MAX(OrderDate)),
                    MONTH(MAX(OrderDate)),
                    1
                ) AS DatasetEndMonth

            FROM dbo.vw_SalesDetail
        ),

        CustomerFirstPurchase AS
        (
            SELECT
                CustomerID,

                DATEFROMPARTS(
                    YEAR(FirstPurchaseDate),
                    MONTH(FirstPurchaseDate),
                    1
                ) AS CohortMonth

            FROM dbo.vw_CustomerSummary
        ),

        CohortSizes AS
        (
            SELECT
                CohortMonth,

                COUNT(*)
                    AS CohortSize

            FROM CustomerFirstPurchase

            GROUP BY CohortMonth
        ),

        MonthlyActivity AS
        (
            SELECT DISTINCT
                CustomerID,

                DATEFROMPARTS(
                    SalesYear,
                    SalesMonthNumber,
                    1
                ) AS ActivityMonth

            FROM dbo.vw_SalesDetail
        ),

        RetentionCounts AS
        (
            SELECT
                cohort.CohortMonth,

                DATEDIFF(
                    MONTH,
                    cohort.CohortMonth,
                    activity.ActivityMonth
                ) AS CohortIndex,

                COUNT(
                    DISTINCT cohort.CustomerID
                ) AS ActiveCustomers

            FROM CustomerFirstPurchase
                AS cohort

            INNER JOIN MonthlyActivity
                AS activity

                ON cohort.CustomerID
                 = activity.CustomerID

            WHERE
                activity.ActivityMonth
                    >= cohort.CohortMonth

            GROUP BY
                cohort.CohortMonth,

                DATEDIFF(
                    MONTH,
                    cohort.CohortMonth,
                    activity.ActivityMonth
                )
        ),

        EligibleRetention AS
        (
            SELECT
                retention.CohortIndex,
                retention.ActiveCustomers,
                cohort.CohortSize

            FROM RetentionCounts
                AS retention

            INNER JOIN CohortSizes
                AS cohort

                ON retention.CohortMonth
                 = cohort.CohortMonth

            CROSS JOIN DatasetEnd
                AS dataset

            WHERE
                retention.CohortIndex
                    BETWEEN 0 AND {max_month}

                AND DATEADD(
                    MONTH,
                    retention.CohortIndex,
                    retention.CohortMonth
                ) <= dataset.DatasetEndMonth
        )

        SELECT
            CohortIndex,

            SUM(ActiveCustomers)
                AS TotalActiveCustomers,

            SUM(CohortSize)
                AS TotalEligibleCustomers,

            CAST(
                100.0
                * SUM(ActiveCustomers)
                /
                NULLIF(
                    SUM(CohortSize),
                    0
                )
                AS DECIMAL(10,2)
            ) AS WeightedRetentionPct

        FROM EligibleRetention

        GROUP BY CohortIndex

        ORDER BY CohortIndex;
        """,
        {},
    )