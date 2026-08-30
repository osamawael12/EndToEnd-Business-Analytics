"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/marketing.py
Purpose     : Campaign, promotion, attribution and experiment analytics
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
# 1. Marketing KPI Summary
# =============================================================================

def get_marketing_kpis(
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
                sales.CampaignID,

                COUNT(DISTINCT sales.OrderID)
                    AS AttributedOrders,

                COUNT(DISTINCT sales.CustomerID)
                    AS AttributedCustomers,

                SUM(sales.NetSalesAmount)
                    AS AttributedRevenue,

                SUM(sales.GrossProfitAmount)
                    AS AttributedGrossProfit

            FROM dbo.vw_SalesDetail AS sales

            WHERE
                {FILTER_SQL}
                AND sales.CampaignID IS NOT NULL

            GROUP BY sales.CampaignID
        ),

        CampaignBase AS
        (
            SELECT
                sales.CampaignID,
                campaign.CampaignCost,
                sales.AttributedOrders,
                sales.AttributedCustomers,
                sales.AttributedRevenue,
                sales.AttributedGrossProfit

            FROM FilteredSales AS sales

            INNER JOIN dbo.MarketingCampaigns AS campaign
                ON sales.CampaignID = campaign.CampaignID
        )

        SELECT
            COUNT(*)
                AS CampaignsWithAttributedSales,

            COALESCE(
                SUM(CampaignCost),
                0
            ) AS CampaignCost,

            COALESCE(
                SUM(AttributedOrders),
                0
            ) AS AttributedOrders,

            COALESCE(
                SUM(AttributedCustomers),
                0
            ) AS AttributedCustomers,

            COALESCE(
                SUM(AttributedRevenue),
                0
            ) AS AttributedRevenue,

            COALESCE(
                SUM(AttributedGrossProfit),
                0
            ) AS AttributedGrossProfit,

            COALESCE(
                SUM(AttributedGrossProfit),
                0
            )
            -
            COALESCE(
                SUM(CampaignCost),
                0
            ) AS GrossProfitAfterMarketingCost,

            CAST(
                100.0
                * (
                    SUM(AttributedGrossProfit)
                    - SUM(CampaignCost)
                )
                /
                NULLIF(
                    SUM(CampaignCost),
                    0
                )
                AS DECIMAL(10,2)
            ) AS AttributedROMIPct,

            CAST(
                SUM(AttributedRevenue)
                /
                NULLIF(
                    SUM(CampaignCost),
                    0
                )
                AS DECIMAL(18,2)
            ) AS RevenueToCostRatio

        FROM CampaignBase;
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
# 2. Campaign Commercial Performance
# =============================================================================

def get_campaign_performance(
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
        WITH CampaignSales AS
        (
            SELECT
                sales.CampaignID,

                COUNT(DISTINCT sales.OrderID)
                    AS AttributedOrders,

                COUNT(DISTINCT sales.CustomerID)
                    AS AttributedCustomers,

                SUM(sales.Quantity)
                    AS AttributedUnits,

                SUM(sales.NetSalesAmount)
                    AS AttributedRevenue,

                SUM(sales.GrossProfitAmount)
                    AS AttributedGrossProfit

            FROM dbo.vw_SalesDetail AS sales

            WHERE
                {FILTER_SQL}
                AND sales.CampaignID IS NOT NULL

            GROUP BY sales.CampaignID
        )

        SELECT
            campaign.CampaignID,
            campaign.CampaignName,
            campaign.CampaignType,
            campaign.MarketingChannel,
            campaign.StartDate,
            campaign.EndDate,
            campaign.CampaignCost,
            campaign.IsExperiment,

            sales.AttributedOrders,
            sales.AttributedCustomers,
            sales.AttributedUnits,
            sales.AttributedRevenue,
            sales.AttributedGrossProfit,

            sales.AttributedGrossProfit
                - campaign.CampaignCost
                AS GrossProfitAfterMarketingCost,

            CAST(
                sales.AttributedRevenue
                / NULLIF(
                    campaign.CampaignCost,
                    0
                )
                AS DECIMAL(18,2)
            ) AS RevenueToCostRatio,

            CAST(
                100.0
                * (
                    sales.AttributedGrossProfit
                    - campaign.CampaignCost
                )
                /
                NULLIF(
                    campaign.CampaignCost,
                    0
                )
                AS DECIMAL(10,2)
            ) AS AttributedROMIPct

        FROM CampaignSales AS sales

        INNER JOIN dbo.MarketingCampaigns AS campaign
            ON sales.CampaignID = campaign.CampaignID

        ORDER BY
            sales.AttributedRevenue DESC;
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
# 3. Campaign Audience / Conversion
# Campaign lifecycle definition, not transaction filters
# =============================================================================

def get_campaign_conversion():

    return run_query(
        """
        WITH CampaignAudience AS
        (
            SELECT
                CampaignID,

                COUNT(DISTINCT CustomerID)
                    AS AssignedCustomers,

                COUNT(
                    DISTINCT CASE
                        WHEN WasExposed = 1
                            THEN CustomerID
                    END
                ) AS ExposedCustomers,

                COUNT(
                    DISTINCT CASE
                        WHEN Converted = 1
                            THEN CustomerID
                    END
                ) AS ConvertedCustomers,

                COUNT(
                    DISTINCT CASE
                        WHEN
                            WasExposed = 1
                            AND Converted = 1
                            THEN CustomerID
                    END
                ) AS ExposedConvertedCustomers

            FROM dbo.CampaignCustomers

            GROUP BY CampaignID
        )

        SELECT
            campaign.CampaignID,
            campaign.CampaignName,
            campaign.CampaignType,
            campaign.MarketingChannel,

            COALESCE(
                audience.AssignedCustomers,
                0
            ) AS AssignedCustomers,

            COALESCE(
                audience.ExposedCustomers,
                0
            ) AS ExposedCustomers,

            COALESCE(
                audience.ConvertedCustomers,
                0
            ) AS ConvertedCustomers,

            CAST(
                100.0
                * COALESCE(
                    audience.ExposedCustomers,
                    0
                )
                /
                NULLIF(
                    audience.AssignedCustomers,
                    0
                )
                AS DECIMAL(10,2)
            ) AS ExposureRatePct,

            CAST(
                100.0
                * COALESCE(
                    audience.ConvertedCustomers,
                    0
                )
                /
                NULLIF(
                    audience.AssignedCustomers,
                    0
                )
                AS DECIMAL(10,2)
            ) AS ConversionRatePct,

            CAST(
                100.0
                * COALESCE(
                    audience.ExposedConvertedCustomers,
                    0
                )
                /
                NULLIF(
                    audience.ExposedCustomers,
                    0
                )
                AS DECIMAL(10,2)
            ) AS ExposedConversionRatePct

        FROM dbo.MarketingCampaigns AS campaign

        LEFT JOIN CampaignAudience AS audience
            ON campaign.CampaignID
             = audience.CampaignID

        ORDER BY ConversionRatePct DESC;
        """,
        {},
    )


# =============================================================================
# 4. Marketing Channel Performance
# =============================================================================

def get_marketing_channel_performance(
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
        WITH CampaignSales AS
        (
            SELECT
                sales.CampaignID,

                COUNT(DISTINCT sales.OrderID)
                    AS AttributedOrders,

                SUM(sales.NetSalesAmount)
                    AS AttributedRevenue,

                SUM(sales.GrossProfitAmount)
                    AS AttributedGrossProfit

            FROM dbo.vw_SalesDetail AS sales

            WHERE
                {FILTER_SQL}
                AND sales.CampaignID IS NOT NULL

            GROUP BY sales.CampaignID
        ),

        CampaignLevel AS
        (
            SELECT
                campaign.CampaignID,
                campaign.MarketingChannel,
                campaign.CampaignCost,

                sales.AttributedOrders,
                sales.AttributedRevenue,
                sales.AttributedGrossProfit

            FROM CampaignSales AS sales

            INNER JOIN dbo.MarketingCampaigns AS campaign
                ON sales.CampaignID
                 = campaign.CampaignID
        )

        SELECT
            MarketingChannel,

            COUNT(*)
                AS CampaignsWithSales,

            SUM(AttributedOrders)
                AS AttributedOrders,

            SUM(CampaignCost)
                AS CampaignCost,

            SUM(AttributedRevenue)
                AS AttributedRevenue,

            SUM(AttributedGrossProfit)
                AS AttributedGrossProfit,

            CAST(
                100.0
                * (
                    SUM(AttributedGrossProfit)
                    - SUM(CampaignCost)
                )
                /
                NULLIF(
                    SUM(CampaignCost),
                    0
                )
                AS DECIMAL(10,2)
            ) AS AttributedROMIPct

        FROM CampaignLevel

        GROUP BY MarketingChannel

        ORDER BY
            AttributedRevenue DESC;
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
# 5. Monthly Campaign Attribution
# =============================================================================

def get_monthly_campaign_performance(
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

            COUNT(
                DISTINCT sales.CampaignID
            ) AS ActiveCampaigns,

            COUNT(
                DISTINCT sales.OrderID
            ) AS AttributedOrders,

            SUM(sales.NetSalesAmount)
                AS AttributedRevenue,

            SUM(sales.GrossProfitAmount)
                AS AttributedGrossProfit

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            {FILTER_SQL}
            AND sales.CampaignID IS NOT NULL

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
# 6. Attribution Coverage
# =============================================================================

def get_attribution_coverage(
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
        WITH OrderPerformance AS
        (
            SELECT
                sales.OrderID,
                sales.CampaignID,

                SUM(sales.NetSalesAmount)
                    AS OrderRevenue

            FROM dbo.vw_SalesDetail AS sales

            WHERE {FILTER_SQL}

            GROUP BY
                sales.OrderID,
                sales.CampaignID
        )

        SELECT
            CASE
                WHEN CampaignID IS NULL
                    THEN 'No Campaign Attribution'

                ELSE 'Campaign Attributed'
            END AS AttributionStatus,

            COUNT(*)
                AS TotalOrders,

            SUM(OrderRevenue)
                AS TotalRevenue,

            CAST(
                100.0 * COUNT(*)
                /
                NULLIF(
                    SUM(COUNT(*)) OVER (),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OrderSharePct,

            CAST(
                100.0 * SUM(OrderRevenue)
                /
                NULLIF(
                    SUM(SUM(OrderRevenue)) OVER (),
                    0
                )
                AS DECIMAL(10,2)
            ) AS RevenueSharePct

        FROM OrderPerformance

        GROUP BY
            CASE
                WHEN CampaignID IS NULL
                    THEN 'No Campaign Attribution'
                ELSE 'Campaign Attributed'
            END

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
# 7. Promotional vs Non-Promotional Performance
# =============================================================================

def get_promotion_usage(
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
            CASE
                WHEN sales.PromotionID IS NULL
                    THEN 'Non-Promotional'
                ELSE 'Promotional'
            END AS PromotionUsageType,

            COUNT(*)
                AS OrderItemRows,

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

            SUM(sales.GrossProfitAmount)
                AS TotalGrossProfit,

            CAST(
                100.0 * SUM(sales.DiscountAmount)
                / NULLIF(
                    SUM(sales.GrossSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS EffectiveDiscountRatePct,

            CAST(
                100.0 * SUM(sales.GrossProfitAmount)
                / NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE {FILTER_SQL}

        GROUP BY
            CASE
                WHEN sales.PromotionID IS NULL
                    THEN 'Non-Promotional'
                ELSE 'Promotional'
            END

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
# 8. Promotion Performance
# =============================================================================

def get_promotion_performance(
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

    top_n = max(
        1,
        min(
            int(top_n),
            50,
        ),
    )

    return run_query(
        f"""
        SELECT TOP ({top_n})
            sales.PromotionID,
            sales.PromotionName,
            sales.PromotionType,

            COUNT(DISTINCT sales.OrderID)
                AS PromotionOrders,

            COUNT(DISTINCT sales.CustomerID)
                AS PromotionCustomers,

            SUM(sales.Quantity)
                AS PromotionUnits,

            SUM(sales.DiscountAmount)
                AS PromotionDiscountAmount,

            SUM(sales.NetSalesAmount)
                AS PromotionRevenue,

            SUM(sales.GrossProfitAmount)
                AS PromotionGrossProfit,

            CAST(
                100.0
                * SUM(sales.GrossProfitAmount)
                /
                NULLIF(
                    SUM(sales.NetSalesAmount),
                    0
                )
                AS DECIMAL(10,2)
            ) AS GrossMarginPct

        FROM dbo.vw_SalesDetail AS sales

        WHERE
            {FILTER_SQL}
            AND sales.PromotionID IS NOT NULL

        GROUP BY
            sales.PromotionID,
            sales.PromotionName,
            sales.PromotionType

        ORDER BY
            PromotionRevenue DESC;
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
# 9. Experiment Summary
# =============================================================================

def get_experiment_summary():

    return run_query(
        """
        SELECT
            campaign.CampaignID,
            campaign.CampaignName,

            customer.ExperimentGroup,

            COUNT(DISTINCT customer.CustomerID)
                AS AssignedCustomers,

            COUNT(
                DISTINCT CASE
                    WHEN customer.WasExposed = 1
                        THEN customer.CustomerID
                END
            ) AS ExposedCustomers,

            COUNT(
                DISTINCT CASE
                    WHEN customer.Converted = 1
                        THEN customer.CustomerID
                END
            ) AS ConvertedCustomers,

            CAST(
                100.0
                *
                COUNT(
                    DISTINCT CASE
                        WHEN customer.Converted = 1
                            THEN customer.CustomerID
                    END
                )
                /
                NULLIF(
                    COUNT(
                        DISTINCT customer.CustomerID
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS ConversionRatePct

        FROM dbo.MarketingCampaigns AS campaign

        INNER JOIN dbo.CampaignCustomers AS customer
            ON campaign.CampaignID
             = customer.CampaignID

        WHERE
            campaign.IsExperiment = 1

            AND customer.ExperimentGroup
                IN (
                    'Control',
                    'Treatment'
                )

        GROUP BY
            campaign.CampaignID,
            campaign.CampaignName,
            customer.ExperimentGroup

        ORDER BY
            campaign.CampaignID,
            customer.ExperimentGroup;
        """,
        {},
    )