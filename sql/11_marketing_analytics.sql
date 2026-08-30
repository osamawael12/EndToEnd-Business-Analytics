/*
===============================================================================
Project      : Emirates Retail Group (ERG)
Database     : BusinessAnalyticsDB
Script       : 11_marketing_analytics.sql
Purpose      : Campaign, Promotion, Conversion, A/B and ROMI Analysis
Schema       : dbo

Business Rules
--------------
1. Commercial revenue includes Completed orders only.
2. Campaign attributed revenue uses Orders.CampaignID.
3. Conversion flag uses CampaignCustomers.Converted.
4. Exposure uses CampaignCustomers.WasExposed.
5. Campaign revenue and experiment conversion are separate concepts.
6. Promotional sales use OrderItems.PromotionID.
7. Returns are not deducted unless explicitly stated.
8. Gross Profit = OrderItems.GrossProfitAmount before returns.
9. Campaign Cost comes from MarketingCampaigns.CampaignCost.
10. ROMI in this script is defined explicitly.
11. Observational promotion comparisons do not prove causal uplift.
12. A/B SQL outputs prepare clean experiment groups; significance testing
    should be performed in Python.
===============================================================================
*/

USE BusinessAnalyticsDB;
GO


/*=============================================================================
1. CAMPAIGN MASTER OVERVIEW

Business Question:
What campaigns exist and what are their basic characteristics?

Grain:
One row per campaign.
=============================================================================*/

SELECT
    campaign.CampaignID,
    campaign.CampaignName,
    campaign.CampaignType,
    campaign.MarketingChannel,
    campaign.StartDate,
    campaign.EndDate,

    DATEDIFF(
        DAY,
        campaign.StartDate,
        campaign.EndDate
    ) + 1 AS CampaignDurationDays,

    campaign.CampaignCost,
    campaign.IsExperiment,
    campaign.IsActive

FROM dbo.MarketingCampaigns AS campaign

ORDER BY
    campaign.StartDate,
    campaign.CampaignID;
GO


/*=============================================================================
2. CAMPAIGN REACH AND CONVERSION

Business Question:
How many customers were assigned, exposed and converted for each campaign?

Grain:
One row per campaign.

Conversion Rate:
Converted Customers / Assigned Customers

Exposed Conversion Rate:
Converted exposed customers / Exposed Customers
=============================================================================*/

WITH CampaignAudience AS
(
    SELECT
        campaignCustomer.CampaignID,

        COUNT(DISTINCT campaignCustomer.CustomerID)
            AS AssignedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.WasExposed = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ExposedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.Converted = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ConvertedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.WasExposed = 1
                 AND campaignCustomer.Converted = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ExposedConvertedCustomers

    FROM dbo.CampaignCustomers AS campaignCustomer

    GROUP BY campaignCustomer.CampaignID
)
SELECT
    campaign.CampaignID,
    campaign.CampaignName,
    campaign.CampaignType,
    campaign.MarketingChannel,

    COALESCE(audience.AssignedCustomers, 0)
        AS AssignedCustomers,

    COALESCE(audience.ExposedCustomers, 0)
        AS ExposedCustomers,

    COALESCE(audience.ConvertedCustomers, 0)
        AS ConvertedCustomers,

    CAST(
        100.0 * COALESCE(audience.ExposedCustomers, 0)
        / NULLIF(audience.AssignedCustomers, 0)
        AS DECIMAL(10,2)
    ) AS ExposureRatePct,

    CONCAT(
        CAST(
            100.0 * COALESCE(audience.ExposedCustomers, 0)
            / NULLIF(audience.AssignedCustomers, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ExposureRateDisplay,

    CAST(
        100.0 * COALESCE(audience.ConvertedCustomers, 0)
        / NULLIF(audience.AssignedCustomers, 0)
        AS DECIMAL(10,2)
    ) AS ConversionRatePct,

    CONCAT(
        CAST(
            100.0 * COALESCE(audience.ConvertedCustomers, 0)
            / NULLIF(audience.AssignedCustomers, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ConversionRateDisplay,

    CAST(
        100.0 * COALESCE(audience.ExposedConvertedCustomers, 0)
        / NULLIF(audience.ExposedCustomers, 0)
        AS DECIMAL(10,2)
    ) AS ExposedConversionRatePct,

    CONCAT(
        CAST(
            100.0 * COALESCE(audience.ExposedConvertedCustomers, 0)
            / NULLIF(audience.ExposedCustomers, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ExposedConversionRateDisplay

FROM dbo.MarketingCampaigns AS campaign

LEFT JOIN CampaignAudience AS audience
    ON campaign.CampaignID = audience.CampaignID

ORDER BY
    ConversionRatePct DESC,
    campaign.CampaignID;
GO


/*=============================================================================
3. CAMPAIGN ATTRIBUTED COMMERCIAL PERFORMANCE

Business Question:
How much completed-order revenue and gross profit is attributed to each campaign?

Attribution Rule:
Orders.CampaignID = MarketingCampaigns.CampaignID

Important:
This is recorded attribution, not causal incremental impact.

Grain:
One row per campaign.
=============================================================================*/

WITH CampaignSales AS
(
    SELECT
        ord.CampaignID,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS AttributedCustomers,

        SUM(item.Quantity)
            AS AttributedUnitsSold,

        SUM(item.GrossSalesAmount)
            AS AttributedGrossSales,

        SUM(item.DiscountAmount)
            AS AttributedDiscountAmount,

        SUM(item.NetSalesAmount)
            AS AttributedRevenue,

        SUM(item.COGSAmount)
            AS AttributedCOGS,

        SUM(item.GrossProfitAmount)
            AS AttributedGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.CampaignID IS NOT NULL

    GROUP BY ord.CampaignID
)
SELECT
    campaign.CampaignID,
    campaign.CampaignName,
    campaign.MarketingChannel,
    campaign.CampaignCost,

    COALESCE(sales.AttributedOrders, 0)
        AS AttributedOrders,

    COALESCE(sales.AttributedCustomers, 0)
        AS AttributedCustomers,

    COALESCE(sales.AttributedUnitsSold, 0)
        AS AttributedUnitsSold,

    COALESCE(sales.AttributedRevenue, 0)
        AS AttributedRevenue,

    COALESCE(sales.AttributedGrossProfit, 0)
        AS AttributedGrossProfit,

    CAST(
        COALESCE(sales.AttributedRevenue, 0)
        / NULLIF(sales.AttributedOrders, 0)
        AS DECIMAL(18,2)
    ) AS AttributedAverageOrderValue,

    CAST(
        100.0 * COALESCE(sales.AttributedGrossProfit, 0)
        / NULLIF(sales.AttributedRevenue, 0)
        AS DECIMAL(10,2)
    ) AS AttributedGrossMarginPct,

    CONCAT(
        CAST(
            100.0 * COALESCE(sales.AttributedGrossProfit, 0)
            / NULLIF(sales.AttributedRevenue, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS AttributedGrossMarginDisplay

FROM dbo.MarketingCampaigns AS campaign

LEFT JOIN CampaignSales AS sales
    ON campaign.CampaignID = sales.CampaignID

ORDER BY
    AttributedRevenue DESC;
GO


/*=============================================================================
4. CAMPAIGN ROMI

Business Question:
How does campaign-attributed gross profit compare with marketing cost?

ROMI Definition:
(Attributed Gross Profit - Campaign Cost)
/
Campaign Cost
* 100

Also Included:
Revenue-to-Cost Ratio
Gross-Profit-to-Cost Ratio

Important:
Because revenue is attributed rather than incrementally estimated,
ROMI here is an attributed commercial efficiency measure, not a causal
incremental ROMI estimate.
=============================================================================*/

WITH CampaignPerformance AS
(
    SELECT
        campaign.CampaignID,
        campaign.CampaignName,
        campaign.CampaignType,
        campaign.MarketingChannel,
        campaign.CampaignCost,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS AttributedCustomers,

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
        campaign.CampaignType,
        campaign.MarketingChannel,
        campaign.CampaignCost
)
SELECT
    CampaignID,
    CampaignName,
    CampaignType,
    MarketingChannel,

    CampaignCost,
    AttributedOrders,
    AttributedCustomers,
    AttributedRevenue,
    AttributedGrossProfit,

    AttributedGrossProfit - CampaignCost
        AS GrossProfitAfterMarketingCost,

    CAST(
        AttributedRevenue
        / NULLIF(CampaignCost, 0)
        AS DECIMAL(18,2)
    ) AS RevenueToCampaignCostRatio,

    CAST(
        AttributedGrossProfit
        / NULLIF(CampaignCost, 0)
        AS DECIMAL(18,2)
    ) AS GrossProfitToCampaignCostRatio,

    CAST(
        100.0 * (
            AttributedGrossProfit - CampaignCost
        )
        / NULLIF(CampaignCost, 0)
        AS DECIMAL(10,2)
    ) AS ROMIPct,

    CONCAT(
        CAST(
            100.0 * (
                AttributedGrossProfit - CampaignCost
            )
            / NULLIF(CampaignCost, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ROMIDisplay

FROM CampaignPerformance

ORDER BY
    ROMIPct DESC,
    AttributedRevenue DESC;
GO


/*=============================================================================
5. CAMPAIGN COMPLETE PERFORMANCE SUMMARY

Combines:
- Audience
- Exposure
- Conversion
- Revenue
- Profit
- Cost
- ROMI

Grain:
One row per campaign.
=============================================================================*/

WITH CampaignAudience AS
(
    SELECT
        campaignCustomer.CampaignID,

        COUNT(DISTINCT campaignCustomer.CustomerID)
            AS AssignedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.WasExposed = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ExposedCustomers,

        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.Converted = 1
                    THEN campaignCustomer.CustomerID
            END
        ) AS ConvertedCustomers

    FROM dbo.CampaignCustomers AS campaignCustomer

    GROUP BY campaignCustomer.CampaignID
),
CampaignSales AS
(
    SELECT
        ord.CampaignID,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

        COUNT(DISTINCT ord.CustomerID)
            AS AttributedPurchasingCustomers,

        SUM(item.Quantity)
            AS AttributedUnits,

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

    GROUP BY ord.CampaignID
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

    COALESCE(audience.AssignedCustomers, 0)
        AS AssignedCustomers,

    COALESCE(audience.ExposedCustomers, 0)
        AS ExposedCustomers,

    COALESCE(audience.ConvertedCustomers, 0)
        AS ConvertedCustomers,

    CONCAT(
        CAST(
            100.0 * COALESCE(audience.ConvertedCustomers, 0)
            / NULLIF(audience.AssignedCustomers, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ConversionRateDisplay,

    COALESCE(sales.AttributedOrders, 0)
        AS AttributedOrders,

    COALESCE(sales.AttributedPurchasingCustomers, 0)
        AS AttributedPurchasingCustomers,

    COALESCE(sales.AttributedUnits, 0)
        AS AttributedUnits,

    COALESCE(sales.AttributedRevenue, 0)
        AS AttributedRevenue,

    COALESCE(sales.AttributedGrossProfit, 0)
        AS AttributedGrossProfit,

    COALESCE(sales.AttributedGrossProfit, 0)
        - campaign.CampaignCost
        AS GrossProfitAfterMarketingCost,

    CONCAT(
        CAST(
            100.0 * (
                COALESCE(sales.AttributedGrossProfit, 0)
                - campaign.CampaignCost
            )
            / NULLIF(campaign.CampaignCost, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ROMIDisplay

FROM dbo.MarketingCampaigns AS campaign

LEFT JOIN CampaignAudience AS audience
    ON campaign.CampaignID = audience.CampaignID

LEFT JOIN CampaignSales AS sales
    ON campaign.CampaignID = sales.CampaignID

ORDER BY
    AttributedRevenue DESC;
GO


/*=============================================================================
6. MARKETING CHANNEL PERFORMANCE

Business Question:
Which marketing channels generate the strongest campaign performance?

Important:
Campaign cost is aggregated once per campaign before channel-level analysis.
=============================================================================*/

WITH CampaignAudience AS
(
    SELECT
        campaignCustomer.CampaignID,

        COUNT(DISTINCT campaignCustomer.CustomerID)
            AS AssignedCustomers,

        SUM(
            CASE
                WHEN campaignCustomer.WasExposed = 1 THEN 1
                ELSE 0
            END
        ) AS ExposedCustomers,

        SUM(
            CASE
                WHEN campaignCustomer.Converted = 1 THEN 1
                ELSE 0
            END
        ) AS ConvertedCustomers

    FROM dbo.CampaignCustomers AS campaignCustomer

    GROUP BY campaignCustomer.CampaignID
),
CampaignSales AS
(
    SELECT
        ord.CampaignID,

        COUNT(DISTINCT ord.OrderID)
            AS AttributedOrders,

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

    GROUP BY ord.CampaignID
),
CampaignBase AS
(
    SELECT
        campaign.CampaignID,
        campaign.MarketingChannel,
        campaign.CampaignCost,

        COALESCE(audience.AssignedCustomers, 0)
            AS AssignedCustomers,

        COALESCE(audience.ExposedCustomers, 0)
            AS ExposedCustomers,

        COALESCE(audience.ConvertedCustomers, 0)
            AS ConvertedCustomers,

        COALESCE(sales.AttributedOrders, 0)
            AS AttributedOrders,

        COALESCE(sales.AttributedRevenue, 0)
            AS AttributedRevenue,

        COALESCE(sales.AttributedGrossProfit, 0)
            AS AttributedGrossProfit

    FROM dbo.MarketingCampaigns AS campaign

    LEFT JOIN CampaignAudience AS audience
        ON campaign.CampaignID = audience.CampaignID

    LEFT JOIN CampaignSales AS sales
        ON campaign.CampaignID = sales.CampaignID
)
SELECT
    MarketingChannel,

    COUNT(*) AS TotalCampaigns,

    SUM(AssignedCustomers)
        AS AssignedCustomers,

    SUM(ExposedCustomers)
        AS ExposedCustomers,

    SUM(ConvertedCustomers)
        AS ConvertedCustomers,

    SUM(AttributedOrders)
        AS AttributedOrders,

    SUM(CampaignCost)
        AS TotalCampaignCost,

    SUM(AttributedRevenue)
        AS AttributedRevenue,

    SUM(AttributedGrossProfit)
        AS AttributedGrossProfit,

    CAST(
        100.0 * SUM(ConvertedCustomers)
        / NULLIF(SUM(AssignedCustomers), 0)
        AS DECIMAL(10,2)
    ) AS ConversionRatePct,

    CONCAT(
        CAST(
            100.0 * SUM(ConvertedCustomers)
            / NULLIF(SUM(AssignedCustomers), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ConversionRateDisplay,

    CAST(
        100.0 * (
            SUM(AttributedGrossProfit)
            - SUM(CampaignCost)
        )
        / NULLIF(SUM(CampaignCost), 0)
        AS DECIMAL(10,2)
    ) AS ROMIPct,

    CONCAT(
        CAST(
            100.0 * (
                SUM(AttributedGrossProfit)
                - SUM(CampaignCost)
            )
            / NULLIF(SUM(CampaignCost), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ROMIDisplay

FROM CampaignBase

GROUP BY MarketingChannel

ORDER BY
    AttributedRevenue DESC;
GO


/*=============================================================================
7. CAMPAIGN TYPE PERFORMANCE
=============================================================================*/

WITH CampaignSales AS
(
    SELECT
        ord.CampaignID,
        COUNT(DISTINCT ord.OrderID) AS AttributedOrders,
        SUM(item.NetSalesAmount) AS AttributedRevenue,
        SUM(item.GrossProfitAmount) AS AttributedGrossProfit

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.CampaignID IS NOT NULL

    GROUP BY ord.CampaignID
),
CampaignLevel AS
(
    SELECT
        campaign.CampaignID,
        campaign.CampaignType,
        campaign.CampaignCost,

        COALESCE(sales.AttributedOrders, 0)
            AS AttributedOrders,

        COALESCE(sales.AttributedRevenue, 0)
            AS AttributedRevenue,

        COALESCE(sales.AttributedGrossProfit, 0)
            AS AttributedGrossProfit

    FROM dbo.MarketingCampaigns AS campaign

    LEFT JOIN CampaignSales AS sales
        ON campaign.CampaignID = sales.CampaignID
)
SELECT
    CampaignType,

    COUNT(*) AS TotalCampaigns,

    SUM(AttributedOrders)
        AS AttributedOrders,

    SUM(CampaignCost)
        AS TotalCampaignCost,

    SUM(AttributedRevenue)
        AS AttributedRevenue,

    SUM(AttributedGrossProfit)
        AS AttributedGrossProfit,

    CONCAT(
        CAST(
            100.0 * (
                SUM(AttributedGrossProfit)
                - SUM(CampaignCost)
            )
            / NULLIF(SUM(CampaignCost), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ROMIDisplay

FROM CampaignLevel

GROUP BY CampaignType

ORDER BY AttributedRevenue DESC;
GO


/*=============================================================================
8. CAMPAIGN CUSTOMER CONVERSION TIMING

Business Question:
How long after campaign assignment do converted customers convert?

Grain:
One row per converted Campaign-Customer.
=============================================================================*/

SELECT
    campaign.CampaignID,
    campaign.CampaignName,

    campaignCustomer.CustomerID,

    campaignCustomer.ExperimentGroup,
    campaignCustomer.AssignedDate,
    campaignCustomer.ConversionDate,

    DATEDIFF(
        DAY,
        campaignCustomer.AssignedDate,
        campaignCustomer.ConversionDate
    ) AS DaysToConversion

FROM dbo.CampaignCustomers AS campaignCustomer

INNER JOIN dbo.MarketingCampaigns AS campaign
    ON campaignCustomer.CampaignID = campaign.CampaignID

WHERE
    campaignCustomer.Converted = 1
    AND campaignCustomer.ConversionDate IS NOT NULL

ORDER BY
    campaign.CampaignID,
    DaysToConversion;
GO


/*=============================================================================
9. CAMPAIGN CONVERSION TIMING SUMMARY
=============================================================================*/

SELECT
    campaign.CampaignID,
    campaign.CampaignName,

    COUNT(*) AS ConvertedCustomers,

    CAST(
        AVG(
            DATEDIFF(
                DAY,
                campaignCustomer.AssignedDate,
                campaignCustomer.ConversionDate
            ) * 1.0
        )
        AS DECIMAL(18,2)
    ) AS AverageDaysToConversion,

    MIN(
        DATEDIFF(
            DAY,
            campaignCustomer.AssignedDate,
            campaignCustomer.ConversionDate
        )
    ) AS MinimumDaysToConversion,

    MAX(
        DATEDIFF(
            DAY,
            campaignCustomer.AssignedDate,
            campaignCustomer.ConversionDate
        )
    ) AS MaximumDaysToConversion

FROM dbo.CampaignCustomers AS campaignCustomer

INNER JOIN dbo.MarketingCampaigns AS campaign
    ON campaignCustomer.CampaignID = campaign.CampaignID

WHERE
    campaignCustomer.Converted = 1
    AND campaignCustomer.ConversionDate IS NOT NULL

GROUP BY
    campaign.CampaignID,
    campaign.CampaignName

ORDER BY AverageDaysToConversion;
GO


/*=============================================================================
10. A/B TEST GROUP SUMMARY

Business Question:
For experiment campaigns, how do Control and Treatment groups compare?

Grain:
One row per Campaign + ExperimentGroup.

Important:
No statistical significance claim is made here.
=============================================================================*/

SELECT
    campaign.CampaignID,
    campaign.CampaignName,

    campaignCustomer.ExperimentGroup,

    COUNT(DISTINCT campaignCustomer.CustomerID)
        AS AssignedCustomers,

    COUNT(
        DISTINCT CASE
            WHEN campaignCustomer.WasExposed = 1
                THEN campaignCustomer.CustomerID
        END
    ) AS ExposedCustomers,

    COUNT(
        DISTINCT CASE
            WHEN campaignCustomer.Converted = 1
                THEN campaignCustomer.CustomerID
        END
    ) AS ConvertedCustomers,

    CAST(
        100.0 *
        COUNT(
            DISTINCT CASE
                WHEN campaignCustomer.Converted = 1
                    THEN campaignCustomer.CustomerID
            END
        )
        / NULLIF(
            COUNT(DISTINCT campaignCustomer.CustomerID),
            0
        )
        AS DECIMAL(10,2)
    ) AS ConversionRatePct,

    CONCAT(
        CAST(
            100.0 *
            COUNT(
                DISTINCT CASE
                    WHEN campaignCustomer.Converted = 1
                        THEN campaignCustomer.CustomerID
                END
            )
            / NULLIF(
                COUNT(DISTINCT campaignCustomer.CustomerID),
                0
            )
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ConversionRateDisplay

FROM dbo.MarketingCampaigns AS campaign

INNER JOIN dbo.CampaignCustomers AS campaignCustomer
    ON campaign.CampaignID = campaignCustomer.CampaignID

WHERE
    campaign.IsExperiment = 1
    AND campaignCustomer.ExperimentGroup IN
    (
        'Control',
        'Treatment'
    )

GROUP BY
    campaign.CampaignID,
    campaign.CampaignName,
    campaignCustomer.ExperimentGroup

ORDER BY
    campaign.CampaignID,
    campaignCustomer.ExperimentGroup;
GO


/*=============================================================================
11. A/B TEST CONVERSION LIFT PREPARATION

Business Question:
What is the observed conversion-rate difference between Treatment and Control?

Observed Lift:
Treatment Conversion Rate - Control Conversion Rate

Relative Lift:
(Treatment Rate - Control Rate) / Control Rate

Important:
Observed differences must be statistically tested before inference.
=============================================================================*/

WITH ExperimentGroups AS
(
    SELECT
        campaign.CampaignID,
        campaign.CampaignName,
        campaignCustomer.ExperimentGroup,

        COUNT(*) AS AssignedCustomers,

        SUM(
            CASE
                WHEN campaignCustomer.Converted = 1 THEN 1
                ELSE 0
            END
        ) AS ConvertedCustomers

    FROM dbo.MarketingCampaigns AS campaign

    INNER JOIN dbo.CampaignCustomers AS campaignCustomer
        ON campaign.CampaignID = campaignCustomer.CampaignID

    WHERE
        campaign.IsExperiment = 1
        AND campaignCustomer.ExperimentGroup IN
        (
            'Control',
            'Treatment'
        )

    GROUP BY
        campaign.CampaignID,
        campaign.CampaignName,
        campaignCustomer.ExperimentGroup
),
ExperimentPivot AS
(
    SELECT
        CampaignID,
        CampaignName,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Control'
                    THEN AssignedCustomers
            END
        ) AS ControlCustomers,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Control'
                    THEN ConvertedCustomers
            END
        ) AS ControlConversions,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Treatment'
                    THEN AssignedCustomers
            END
        ) AS TreatmentCustomers,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Treatment'
                    THEN ConvertedCustomers
            END
        ) AS TreatmentConversions

    FROM ExperimentGroups

    GROUP BY
        CampaignID,
        CampaignName
),
ExperimentRates AS
(
    SELECT
        CampaignID,
        CampaignName,
        ControlCustomers,
        ControlConversions,
        TreatmentCustomers,
        TreatmentConversions,

        1.0 * ControlConversions
        / NULLIF(ControlCustomers, 0)
            AS ControlConversionRate,

        1.0 * TreatmentConversions
        / NULLIF(TreatmentCustomers, 0)
            AS TreatmentConversionRate

    FROM ExperimentPivot
)
SELECT
    CampaignID,
    CampaignName,

    ControlCustomers,
    ControlConversions,

    CONCAT(
        CAST(
            100.0 * ControlConversionRate
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS ControlConversionRateDisplay,

    TreatmentCustomers,
    TreatmentConversions,

    CONCAT(
        CAST(
            100.0 * TreatmentConversionRate
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS TreatmentConversionRateDisplay,

    CAST(
        100.0 * (
            TreatmentConversionRate
            - ControlConversionRate
        )
        AS DECIMAL(10,2)
    ) AS AbsoluteLiftPercentagePoints,

    CONCAT(
        CAST(
            100.0 * (
                TreatmentConversionRate
                - ControlConversionRate
            )
            AS DECIMAL(10,2)
        ),
        ' pp'
    ) AS AbsoluteLiftDisplay,

    CAST(
        100.0 * (
            TreatmentConversionRate
            - ControlConversionRate
        )
        / NULLIF(ControlConversionRate, 0)
        AS DECIMAL(10,2)
    ) AS RelativeLiftPct,

    CONCAT(
        CAST(
            100.0 * (
                TreatmentConversionRate
                - ControlConversionRate
            )
            / NULLIF(ControlConversionRate, 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RelativeLiftDisplay

FROM ExperimentRates

ORDER BY CampaignID;
GO


/*=============================================================================
12. A/B TEST CUSTOMER-LEVEL EXPORT

Purpose:
Prepare clean customer-level experiment data for statistical testing in Python.

Grain:
One row per Campaign + Customer.
=============================================================================*/

SELECT
    campaign.CampaignID,
    campaign.CampaignName,
    campaign.CampaignType,
    campaign.MarketingChannel,

    campaignCustomer.CustomerID,
    campaignCustomer.ExperimentGroup,
    campaignCustomer.AssignedDate,
    campaignCustomer.WasExposed,
    campaignCustomer.Converted,
    campaignCustomer.ConversionDate,

    customer.AcquisitionChannel,
    customer.IsLoyaltyMember

FROM dbo.MarketingCampaigns AS campaign

INNER JOIN dbo.CampaignCustomers AS campaignCustomer
    ON campaign.CampaignID = campaignCustomer.CampaignID

INNER JOIN dbo.Customers AS customer
    ON campaignCustomer.CustomerID = customer.CustomerID

WHERE
    campaign.IsExperiment = 1
    AND campaignCustomer.ExperimentGroup IN
    (
        'Control',
        'Treatment'
    )

ORDER BY
    campaign.CampaignID,
    campaignCustomer.ExperimentGroup,
    campaignCustomer.CustomerID;
GO


/*=============================================================================
13. PROMOTION MASTER OVERVIEW
=============================================================================*/

SELECT
    promotion.PromotionID,
    promotion.PromotionName,
    promotion.PromotionType,
    promotion.StartDate,
    promotion.EndDate,

    DATEDIFF(
        DAY,
        promotion.StartDate,
        promotion.EndDate
    ) + 1 AS PromotionDurationDays,

    promotion.DiscountValue,
    promotion.MinimumSpend,
    promotion.IsActive

FROM dbo.Promotions AS promotion

ORDER BY
    promotion.StartDate,
    promotion.PromotionID;
GO


/*=============================================================================
14. PROMOTION PERFORMANCE

Business Question:
What are the commercial results associated with each promotion?

Grain:
One row per promotion.

Important:
PromotionID is recorded at OrderItem grain.
=============================================================================*/

SELECT
    promotion.PromotionID,
    promotion.PromotionName,
    promotion.PromotionType,

    COUNT(DISTINCT ord.OrderID)
        AS PromotionOrders,

    COUNT(DISTINCT ord.CustomerID)
        AS PromotionCustomers,

    SUM(item.Quantity)
        AS PromotionUnits,

    SUM(item.GrossSalesAmount)
        AS PromotionGrossSales,

    SUM(item.DiscountAmount)
        AS PromotionDiscountAmount,

    SUM(item.NetSalesAmount)
        AS PromotionRevenue,

    SUM(item.GrossProfitAmount)
        AS PromotionGrossProfit,

    CAST(
        100.0 * SUM(item.DiscountAmount)
        / NULLIF(SUM(item.GrossSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay

FROM dbo.Promotions AS promotion

INNER JOIN dbo.OrderItems AS item
    ON promotion.PromotionID = item.PromotionID

INNER JOIN dbo.Orders AS ord
    ON item.OrderID = ord.OrderID

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    promotion.PromotionID,
    promotion.PromotionName,
    promotion.PromotionType

ORDER BY PromotionRevenue DESC;
GO


/*=============================================================================
15. PROMOTIONAL VS NON-PROMOTIONAL ITEM PERFORMANCE

Business Question:
How do transactions with recorded promotions compare with transactions without?

Important:
This comparison is descriptive and does not prove promotional uplift.

Grain:
One row per Promotion Usage Type.
=============================================================================*/

SELECT
    CASE
        WHEN item.PromotionID IS NULL
            THEN 'Non-Promotional'
        ELSE 'Promotional'
    END AS PromotionUsageType,

    COUNT(item.OrderItemID)
        AS OrderItemRows,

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

    SUM(item.GrossProfitAmount)
        AS TotalGrossProfit,

    CAST(
        SUM(item.NetSalesAmount)
        / NULLIF(SUM(item.Quantity), 0)
        AS DECIMAL(18,2)
    ) AS AverageSellingPrice,

    CAST(
        100.0 * SUM(item.DiscountAmount)
        / NULLIF(SUM(item.GrossSalesAmount), 0)
        AS DECIMAL(10,2)
    ) AS EffectiveDiscountRatePct,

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

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    CASE
        WHEN item.PromotionID IS NULL
            THEN 'Non-Promotional'
        ELSE 'Promotional'
    END

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
16. PROMOTION TYPE PERFORMANCE
=============================================================================*/

SELECT
    promotion.PromotionType,

    COUNT(DISTINCT promotion.PromotionID)
        AS PromotionsUsed,

    COUNT(DISTINCT ord.OrderID)
        AS PromotionOrders,

    COUNT(DISTINCT ord.CustomerID)
        AS PromotionCustomers,

    SUM(item.Quantity)
        AS PromotionUnits,

    SUM(item.NetSalesAmount)
        AS PromotionRevenue,

    SUM(item.GrossProfitAmount)
        AS PromotionGrossProfit,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS GrossMarginDisplay

FROM dbo.OrderItems AS item

INNER JOIN dbo.Orders AS ord
    ON item.OrderID = ord.OrderID

INNER JOIN dbo.Promotions AS promotion
    ON item.PromotionID = promotion.PromotionID

WHERE ord.OrderStatus = 'Completed'

GROUP BY promotion.PromotionType

ORDER BY PromotionRevenue DESC;
GO


/*=============================================================================
17. PROMOTION CUSTOMER PARTICIPATION

Business Question:
What share of purchasing customers used at least one recorded promotion?
=============================================================================*/

WITH CustomerPromotionUsage AS
(
    SELECT
        ord.CustomerID,

        MAX(
            CASE
                WHEN item.PromotionID IS NOT NULL
                    THEN 1
                ELSE 0
            END
        ) AS UsedPromotion

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY ord.CustomerID
)
SELECT
    CASE
        WHEN UsedPromotion = 1
            THEN 'Promotion User'
        ELSE 'No Promotion Used'
    END AS CustomerPromotionStatus,

    COUNT(*) AS TotalCustomers,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS CustomerShareDisplay

FROM CustomerPromotionUsage

GROUP BY UsedPromotion

ORDER BY TotalCustomers DESC;
GO


/*=============================================================================
18. PROMOTION BY PRODUCT

Business Question:
Which products generate the most promotional revenue?
=============================================================================*/

SELECT
    product.ProductID,
    product.SKU,
    product.ProductName,

    COUNT(DISTINCT item.PromotionID)
        AS DistinctPromotionsUsed,

    SUM(item.Quantity)
        AS PromotionUnits,

    SUM(item.NetSalesAmount)
        AS PromotionRevenue,

    SUM(item.DiscountAmount)
        AS PromotionDiscountAmount,

    SUM(item.GrossProfitAmount)
        AS PromotionGrossProfit,

    CONCAT(
        CAST(
            100.0 * SUM(item.GrossProfitAmount)
            / NULLIF(SUM(item.NetSalesAmount), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS PromotionGrossMarginDisplay

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.Products AS product
    ON item.ProductID = product.ProductID

WHERE
    ord.OrderStatus = 'Completed'
    AND item.PromotionID IS NOT NULL

GROUP BY
    product.ProductID,
    product.SKU,
    product.ProductName

ORDER BY PromotionRevenue DESC;
GO


/*=============================================================================
19. CAMPAIGN ATTRIBUTED REVENUE BY MONTH

Business Question:
How does campaign-attributed performance change over time?
=============================================================================*/

SELECT
    cal.[Year] AS SalesYear,
    cal.MonthNumber AS SalesMonthNumber,
    cal.YearMonth AS SalesYearMonth,

    campaign.CampaignID,
    campaign.CampaignName,

    COUNT(DISTINCT ord.OrderID)
        AS AttributedOrders,

    SUM(item.NetSalesAmount)
        AS AttributedRevenue,

    SUM(item.GrossProfitAmount)
        AS AttributedGrossProfit

FROM dbo.Orders AS ord

INNER JOIN dbo.OrderItems AS item
    ON ord.OrderID = item.OrderID

INNER JOIN dbo.MarketingCampaigns AS campaign
    ON ord.CampaignID = campaign.CampaignID

INNER JOIN dbo.Calendar AS cal
    ON cal.[Date] = CAST(ord.OrderDateTime AS DATE)

WHERE ord.OrderStatus = 'Completed'

GROUP BY
    cal.[Year],
    cal.MonthNumber,
    cal.YearMonth,
    campaign.CampaignID,
    campaign.CampaignName

ORDER BY
    SalesYear,
    SalesMonthNumber,
    AttributedRevenue DESC;
GO


/*=============================================================================
20. CAMPAIGN ATTRIBUTION COVERAGE

Business Question:
What share of completed sales is recorded against a campaign?

This is a data/attribution coverage metric, not campaign effectiveness.
=============================================================================*/

WITH OrderPerformance AS
(
    SELECT
        ord.OrderID,
        ord.CampaignID,

        SUM(item.NetSalesAmount)
            AS OrderRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE ord.OrderStatus = 'Completed'

    GROUP BY
        ord.OrderID,
        ord.CampaignID
)
SELECT
    CASE
        WHEN CampaignID IS NULL
            THEN 'No Campaign Attribution'
        ELSE 'Campaign Attributed'
    END AS CampaignAttributionStatus,

    COUNT(*) AS TotalOrders,

    SUM(OrderRevenue) AS TotalRevenue,

    CONCAT(
        CAST(
            100.0 * COUNT(*)
            / NULLIF(SUM(COUNT(*)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS OrderShareDisplay,

    CONCAT(
        CAST(
            100.0 * SUM(OrderRevenue)
            / NULLIF(SUM(SUM(OrderRevenue)) OVER (), 0)
            AS DECIMAL(10,2)
        ),
        '%'
    ) AS RevenueShareDisplay

FROM OrderPerformance

GROUP BY
    CASE
        WHEN CampaignID IS NULL
            THEN 'No Campaign Attribution'
        ELSE 'Campaign Attributed'
    END

ORDER BY TotalRevenue DESC;
GO


/*=============================================================================
21. CAMPAIGN CONVERSION CONSISTENCY CHECK

Purpose:
Identify CampaignCustomers records requiring investigation.

Examples:
- Converted = 0 but ConversionDate exists
- Converted = 1 but ConversionDate is missing

The schema currently constrains date ordering but not this full consistency rule.
=============================================================================*/

SELECT
    campaignCustomer.CampaignCustomerID,
    campaignCustomer.CampaignID,
    campaignCustomer.CustomerID,

    campaignCustomer.WasExposed,
    campaignCustomer.Converted,
    campaignCustomer.AssignedDate,
    campaignCustomer.ConversionDate,

    CASE
        WHEN
            campaignCustomer.Converted = 0
            AND campaignCustomer.ConversionDate IS NOT NULL
            THEN 'Not Converted But Conversion Date Exists'

        WHEN
            campaignCustomer.Converted = 1
            AND campaignCustomer.ConversionDate IS NULL
            THEN 'Converted But Conversion Date Missing'

        ELSE 'Valid'
    END AS ConversionConsistencyStatus

FROM dbo.CampaignCustomers AS campaignCustomer

WHERE
       (
           campaignCustomer.Converted = 0
           AND campaignCustomer.ConversionDate IS NOT NULL
       )
    OR (
           campaignCustomer.Converted = 1
           AND campaignCustomer.ConversionDate IS NULL
       )

ORDER BY
    campaignCustomer.CampaignID,
    campaignCustomer.CustomerID;
GO


/*=============================================================================
22. EXPERIMENT GROUP BALANCE

Business Question:
Are Control and Treatment sample sizes reasonably balanced?

This is a preparation/control check only.
=============================================================================*/

WITH ExperimentGroupSizes AS
(
    SELECT
        campaign.CampaignID,
        campaign.CampaignName,
        campaignCustomer.ExperimentGroup,

        COUNT(*) AS GroupCustomers

    FROM dbo.MarketingCampaigns AS campaign

    INNER JOIN dbo.CampaignCustomers AS campaignCustomer
        ON campaign.CampaignID = campaignCustomer.CampaignID

    WHERE
        campaign.IsExperiment = 1
        AND campaignCustomer.ExperimentGroup IN
        (
            'Control',
            'Treatment'
        )

    GROUP BY
        campaign.CampaignID,
        campaign.CampaignName,
        campaignCustomer.ExperimentGroup
),
ExperimentBalance AS
(
    SELECT
        CampaignID,
        CampaignName,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Control'
                    THEN GroupCustomers
            END
        ) AS ControlCustomers,

        MAX(
            CASE
                WHEN ExperimentGroup = 'Treatment'
                    THEN GroupCustomers
            END
        ) AS TreatmentCustomers

    FROM ExperimentGroupSizes

    GROUP BY
        CampaignID,
        CampaignName
)
SELECT
    CampaignID,
    CampaignName,

    ControlCustomers,
    TreatmentCustomers,

    ABS(
        COALESCE(ControlCustomers, 0)
        - COALESCE(TreatmentCustomers, 0)
    ) AS AbsoluteSampleSizeDifference,

    CAST(
        100.0 * ABS(
            COALESCE(ControlCustomers, 0)
            - COALESCE(TreatmentCustomers, 0)
        )
        / NULLIF(
            COALESCE(ControlCustomers, 0)
            + COALESCE(TreatmentCustomers, 0),
            0
        )
        AS DECIMAL(10,2)
    ) AS SampleImbalancePct

FROM ExperimentBalance

ORDER BY CampaignID;
GO


/*=============================================================================
23. MARKETING ANALYTICS VALIDATION

Validation:
Campaign-attributed revenue aggregated by campaign should equal revenue from
all completed orders with CampaignID populated.
=============================================================================*/

WITH CampaignRevenue AS
(
    SELECT
        ord.CampaignID,
        SUM(item.NetSalesAmount) AS AttributedRevenue

    FROM dbo.Orders AS ord

    INNER JOIN dbo.OrderItems AS item
        ON ord.OrderID = item.OrderID

    WHERE
        ord.OrderStatus = 'Completed'
        AND ord.CampaignID IS NOT NULL

    GROUP BY ord.CampaignID
),
ValidationMetrics AS
(
    SELECT
        (
            SELECT SUM(AttributedRevenue)
            FROM CampaignRevenue
        ) AS CampaignSummaryRevenue,

        (
            SELECT SUM(item.NetSalesAmount)

            FROM dbo.Orders AS ord

            INNER JOIN dbo.OrderItems AS item
                ON ord.OrderID = item.OrderID

            WHERE
                ord.OrderStatus = 'Completed'
                AND ord.CampaignID IS NOT NULL
        ) AS DirectAttributedRevenue
)
SELECT
    CampaignSummaryRevenue,
    DirectAttributedRevenue,

    CampaignSummaryRevenue
        - DirectAttributedRevenue
        AS RevenueDifference,

    CASE
        WHEN
            ABS(
                COALESCE(CampaignSummaryRevenue, 0)
                - COALESCE(DirectAttributedRevenue, 0)
            ) < 0.01
            THEN 'PASS'

        ELSE 'CHECK'
    END AS MarketingAnalyticsValidationStatus

FROM ValidationMetrics;
GO


/*=============================================================================
END OF SCRIPT

11_marketing_analytics.sql Coverage
-----------------------------------
01. Campaign Master Overview
02. Reach / Exposure / Conversion
03. Campaign Attributed Sales
04. Campaign ROMI
05. Complete Campaign Performance
06. Marketing Channel Performance
07. Campaign Type Performance
08. Customer Conversion Timing
09. Conversion Timing Summary
10. A/B Group Summary
11. Observed A/B Lift
12. Customer-Level Experiment Export
13. Promotion Master
14. Promotion Performance
15. Promotional vs Non-Promotional Sales
16. Promotion Type Performance
17. Promotion Customer Participation
18. Promotion by Product
19. Monthly Campaign Revenue
20. Campaign Attribution Coverage
21. Conversion Consistency Checks
22. Experiment Group Balance
23. Marketing Validation

Important Interpretation
------------------------
- Attributed Revenue does NOT automatically equal incremental revenue.
- CampaignCustomers.Converted and Orders.CampaignID measure different concepts.
- ROMI here uses attributed gross profit, not experimentally estimated uplift.
- Promotion comparisons are descriptive.
- A/B statistical significance should be calculated in Python.
- CampaignCost is never joined directly to OrderItems before aggregation,
  preventing campaign cost multiplication.

Next Script:
12_profitability_analysis.sql
=============================================================================*/