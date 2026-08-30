"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/fulfillment.py
Purpose     : Fulfillment, delivery and carrier performance queries
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# 1. Fulfillment Date Range
# =============================================================================

def get_fulfillment_date_range():

    return run_query(
        """
        SELECT
            MIN(CAST(OrderDateTime AS DATE))
                AS MinimumDate,

            MAX(CAST(OrderDateTime AS DATE))
                AS MaximumDate

        FROM dbo.vw_FulfillmentPerformance;
        """,
        {},
    )


# =============================================================================
# 2. Fulfillment KPIs
# =============================================================================

def get_fulfillment_kpis(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            COUNT(*)
                AS TotalShipments,

            COUNT(DISTINCT OrderID)
                AS OrdersWithShipments,

            COUNT(DISTINCT CarrierID)
                AS ActiveCarriers,

            SUM(
                CASE
                    WHEN DeliveredDateTime IS NOT NULL
                        THEN 1
                    ELSE 0
                END
            ) AS DeliveredShipments,

            SUM(
                CASE
                    WHEN DeliveredDateTime IS NULL
                        THEN 1
                    ELSE 0
                END
            ) AS UndeliveredShipments,

            SUM(
                CASE
                    WHEN IsDeliveredOnTime = 1
                        THEN 1
                    ELSE 0
                END
            ) AS OnTimeShipments,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN IsDeliveredOnTime = 1
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN DeliveredDateTime IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeDeliveryRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN DeliveredDateTime IS NOT NULL
                            THEN DeliveryTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryTimeDays,

            CAST(
                AVG(
                    DeliveryAttemptCount * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryAttempts,

            COALESCE(
                SUM(ShippingFee),
                0
            ) AS RecordedShippingFees

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                >= :start_date

            AND CAST(OrderDateTime AS DATE)
                <= :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            );
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 3. Delivery Status
# =============================================================================

def get_delivery_status(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            DeliveryPerformanceStatus,

            COUNT(*)
                AS TotalShipments,

            COUNT(DISTINCT OrderID)
                AS TotalOrders,

            COALESCE(
                SUM(ShippingFee),
                0
            ) AS RecordedShippingFees

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                BETWEEN :start_date AND :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            )

        GROUP BY
            DeliveryPerformanceStatus

        ORDER BY
            TotalShipments DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 4. Carrier Performance
# Period-specific
# =============================================================================

def get_carrier_performance(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            CarrierID,
            CarrierName,

            COUNT(*)
                AS TotalShipments,

            COUNT(DISTINCT OrderID)
                AS TotalOrders,

            SUM(
                CASE
                    WHEN DeliveredDateTime IS NOT NULL
                        THEN 1
                    ELSE 0
                END
            ) AS DeliveredShipments,

            SUM(
                CASE
                    WHEN IsDeliveredOnTime = 1
                        THEN 1
                    ELSE 0
                END
            ) AS OnTimeShipments,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN IsDeliveredOnTime = 1
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN DeliveredDateTime IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeDeliveryRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN DeliveredDateTime IS NOT NULL
                            THEN DeliveryTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryTimeDays,

            CAST(
                AVG(
                    DeliveryAttemptCount * 1.0
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryAttempts,

            SUM(ShippingFee)
                AS RecordedShippingFees

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                BETWEEN :start_date AND :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            )

        GROUP BY
            CarrierID,
            CarrierName

        ORDER BY
            TotalShipments DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 5. Emirate Fulfillment Performance
# =============================================================================

def get_emirate_fulfillment(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            BillingEmirateID,
            BillingEmirateName,

            COUNT(*)
                AS TotalShipments,

            COUNT(DISTINCT OrderID)
                AS TotalOrders,

            SUM(
                CASE
                    WHEN DeliveredDateTime IS NOT NULL
                        THEN 1
                    ELSE 0
                END
            ) AS DeliveredShipments,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN IsDeliveredOnTime = 1
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN DeliveredDateTime IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeDeliveryRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN DeliveredDateTime IS NOT NULL
                            THEN DeliveryTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryTimeDays,

            SUM(ShippingFee)
                AS RecordedShippingFees

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                BETWEEN :start_date AND :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            )

        GROUP BY
            BillingEmirateID,
            BillingEmirateName

        ORDER BY
            TotalShipments DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 6. Monthly Fulfillment Trend
# =============================================================================

def get_monthly_fulfillment(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            YEAR(OrderDateTime)
                AS FulfillmentYear,

            MONTH(OrderDateTime)
                AS FulfillmentMonth,

            CONVERT(
                CHAR(7),
                OrderDateTime,
                126
            ) AS YearMonth,

            COUNT(*)
                AS TotalShipments,

            SUM(
                CASE
                    WHEN DeliveredDateTime IS NOT NULL
                        THEN 1
                    ELSE 0
                END
            ) AS DeliveredShipments,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN IsDeliveredOnTime = 1
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN DeliveredDateTime IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeDeliveryRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN DeliveredDateTime IS NOT NULL
                            THEN DeliveryTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageDeliveryTimeDays

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                BETWEEN :start_date AND :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            )

        GROUP BY
            YEAR(OrderDateTime),
            MONTH(OrderDateTime),
            CONVERT(
                CHAR(7),
                OrderDateTime,
                126
            )

        ORDER BY
            FulfillmentYear,
            FulfillmentMonth;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 7. Delivery Time Distribution
# =============================================================================

def get_delivery_time_distribution(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        WITH DeliveryBands AS
        (
            SELECT
                CASE
                    WHEN DeliveryTimeDays <= 1
                        THEN '0-1 Days'

                    WHEN DeliveryTimeDays <= 2
                        THEN '2 Days'

                    WHEN DeliveryTimeDays <= 3
                        THEN '3 Days'

                    WHEN DeliveryTimeDays <= 5
                        THEN '4-5 Days'

                    ELSE '6+ Days'
                END AS DeliveryBand,

                CASE
                    WHEN DeliveryTimeDays <= 1 THEN 1
                    WHEN DeliveryTimeDays <= 2 THEN 2
                    WHEN DeliveryTimeDays <= 3 THEN 3
                    WHEN DeliveryTimeDays <= 5 THEN 4
                    ELSE 5
                END AS BandSort

            FROM dbo.vw_FulfillmentPerformance

            WHERE
                DeliveredDateTime IS NOT NULL

                AND CAST(OrderDateTime AS DATE)
                    BETWEEN :start_date AND :end_date

                AND (
                    :emirate_id IS NULL
                    OR BillingEmirateID
                        = :emirate_id
                )
        )

        SELECT
            DeliveryBand,

            COUNT(*)
                AS TotalShipments,

            CAST(
                100.0 * COUNT(*)
                /
                NULLIF(
                    SUM(COUNT(*)) OVER (),
                    0
                )
                AS DECIMAL(10,2)
            ) AS ShipmentSharePct

        FROM DeliveryBands

        GROUP BY
            DeliveryBand,
            BandSort

        ORDER BY BandSort;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )


# =============================================================================
# 8. Fulfillment Exception Watchlist
# =============================================================================

def get_fulfillment_exceptions(
    start_date,
    end_date,
    emirate_id=None,
):

    return run_query(
        """
        SELECT
            ShipmentID,
            OrderID,
            OrderNumber,
            CustomerID,

            OrderDateTime,

            BillingEmirateName,

            CarrierName,

            ShippedDateTime,
            PromisedDeliveryDate,
            DeliveredDateTime,

            ShippingFee,
            ShipmentStatus,
            DeliveryAttemptCount,
            DeliveryTimeDays,

            DeliveryPerformanceStatus

        FROM dbo.vw_FulfillmentPerformance

        WHERE
            CAST(OrderDateTime AS DATE)
                BETWEEN :start_date AND :end_date

            AND (
                :emirate_id IS NULL
                OR BillingEmirateID
                    = :emirate_id
            )

            AND
            (
                DeliveryPerformanceStatus
                    IN (
                        'Late',
                        'Not Delivered'
                    )

                OR DeliveryAttemptCount > 1
            )

        ORDER BY
            CASE
                WHEN DeliveryPerformanceStatus
                    = 'Not Delivered'
                    THEN 1

                WHEN DeliveryPerformanceStatus
                    = 'Late'
                    THEN 2

                ELSE 3
            END,

            DeliveryAttemptCount DESC,
            OrderDateTime;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
            "emirate_id": emirate_id,
        },
    )