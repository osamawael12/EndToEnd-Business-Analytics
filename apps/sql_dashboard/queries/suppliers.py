"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/suppliers.py
Purpose     : Supplier and procurement performance queries
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# 1. Procurement Date Range
# =============================================================================

def get_procurement_date_range():

    return run_query(
        """
        SELECT
            MIN(OrderDate) AS MinimumDate,
            MAX(OrderDate) AS MaximumDate
        FROM dbo.vw_PurchaseOrderPerformance;
        """,
        {},
    )


# =============================================================================
# 2. Supplier / Procurement KPIs
# =============================================================================

def get_supplier_kpis(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            COUNT(DISTINCT SupplierID)
                AS ActiveSuppliers,

            COUNT(DISTINCT PurchaseOrderID)
                AS TotalPurchaseOrders,

            COUNT(DISTINCT ProductID)
                AS DistinctProducts,

            COALESCE(
                SUM(OrderedQuantity),
                0
            ) AS OrderedQuantity,

            COALESCE(
                SUM(TotalReceivedQuantity),
                0
            ) AS ReceivedQuantity,

            COALESCE(
                SUM(TotalRejectedQuantity),
                0
            ) AS RejectedQuantity,

            COALESCE(
                SUM(OrderedAmount),
                0
            ) AS ProcurementSpend,

            CAST(
                100.0
                * SUM(TotalReceivedQuantity)
                / NULLIF(
                    SUM(OrderedQuantity),
                    0
                )
                AS DECIMAL(10,2)
            ) AS ReceiptRatePct,

            CAST(
                100.0
                * SUM(TotalRejectedQuantity)
                / NULLIF(
                    SUM(TotalReceivedQuantity),
                    0
                )
                AS DECIMAL(10,2)
            ) AS RejectionRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN FirstReceiptLeadTimeDays IS NOT NULL
                            THEN FirstReceiptLeadTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageLeadTimeDays,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN FirstReceiptDeliveryStatus
                            = 'First Receipt On Time'
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN FirstReceiptDate IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeReceiptRatePct

        FROM dbo.vw_PurchaseOrderPerformance

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


# =============================================================================
# 3. Supplier Performance
# Period-specific, recalculated from PO item grain
# =============================================================================

def get_supplier_performance(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            SupplierID,
            SupplierName,
            SupplierTier,

            COUNT(DISTINCT PurchaseOrderID)
                AS TotalPurchaseOrders,

            COUNT(DISTINCT ProductID)
                AS DistinctProducts,

            SUM(OrderedQuantity)
                AS OrderedQuantity,

            SUM(TotalReceivedQuantity)
                AS ReceivedQuantity,

            SUM(TotalRejectedQuantity)
                AS RejectedQuantity,

            SUM(OrderedAmount)
                AS ProcurementSpend,

            CAST(
                100.0
                * SUM(TotalReceivedQuantity)
                / NULLIF(
                    SUM(OrderedQuantity),
                    0
                )
                AS DECIMAL(10,2)
            ) AS ReceiptRatePct,

            CAST(
                100.0
                * SUM(TotalRejectedQuantity)
                / NULLIF(
                    SUM(TotalReceivedQuantity),
                    0
                )
                AS DECIMAL(10,2)
            ) AS RejectionRatePct,

            CAST(
                AVG(
                    CASE
                        WHEN FirstReceiptLeadTimeDays IS NOT NULL
                            THEN FirstReceiptLeadTimeDays * 1.0
                    END
                )
                AS DECIMAL(18,2)
            ) AS AverageLeadTimeDays,

            CAST(
                100.0
                * SUM(
                    CASE
                        WHEN FirstReceiptDeliveryStatus
                            = 'First Receipt On Time'
                            THEN 1
                        ELSE 0
                    END
                )
                /
                NULLIF(
                    SUM(
                        CASE
                            WHEN FirstReceiptDate IS NOT NULL
                                THEN 1
                            ELSE 0
                        END
                    ),
                    0
                )
                AS DECIMAL(10,2)
            ) AS OnTimeReceiptRatePct

        FROM dbo.vw_PurchaseOrderPerformance

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

        GROUP BY
            SupplierID,
            SupplierName,
            SupplierTier

        ORDER BY ProcurementSpend DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


# =============================================================================
# 4. Monthly Procurement Trend
# =============================================================================

def get_monthly_procurement(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            YEAR(OrderDate) AS ProcurementYear,
            MONTH(OrderDate) AS ProcurementMonth,

            CONVERT(
                CHAR(7),
                OrderDate,
                126
            ) AS YearMonth,

            COUNT(DISTINCT PurchaseOrderID)
                AS PurchaseOrders,

            SUM(OrderedQuantity)
                AS OrderedQuantity,

            SUM(TotalReceivedQuantity)
                AS ReceivedQuantity,

            SUM(TotalRejectedQuantity)
                AS RejectedQuantity,

            SUM(OrderedAmount)
                AS ProcurementSpend

        FROM dbo.vw_PurchaseOrderPerformance

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

        GROUP BY
            YEAR(OrderDate),
            MONTH(OrderDate),
            CONVERT(
                CHAR(7),
                OrderDate,
                126
            )

        ORDER BY
            ProcurementYear,
            ProcurementMonth;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


# =============================================================================
# 5. Receipt Delivery Status
# =============================================================================

def get_receipt_status(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            FirstReceiptDeliveryStatus,

            COUNT(*)
                AS PurchaseOrderLines,

            SUM(OrderedQuantity)
                AS OrderedQuantity,

            SUM(TotalReceivedQuantity)
                AS ReceivedQuantity,

            SUM(OrderedAmount)
                AS OrderedAmount

        FROM dbo.vw_PurchaseOrderPerformance

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

        GROUP BY FirstReceiptDeliveryStatus

        ORDER BY PurchaseOrderLines DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


# =============================================================================
# 6. Supplier Risk / Attention Watchlist
# =============================================================================

def get_supplier_watchlist(
    start_date,
    end_date,
):

    return run_query(
        """
        WITH SupplierMetrics AS
        (
            SELECT
                SupplierID,
                SupplierName,
                SupplierTier,

                COUNT(DISTINCT PurchaseOrderID)
                    AS TotalPurchaseOrders,

                SUM(OrderedAmount)
                    AS ProcurementSpend,

                SUM(OrderedQuantity)
                    AS OrderedQuantity,

                SUM(TotalReceivedQuantity)
                    AS ReceivedQuantity,

                SUM(TotalRejectedQuantity)
                    AS RejectedQuantity,

                CAST(
                    100.0
                    * SUM(TotalReceivedQuantity)
                    / NULLIF(
                        SUM(OrderedQuantity),
                        0
                    )
                    AS DECIMAL(10,2)
                ) AS ReceiptRatePct,

                CAST(
                    100.0
                    * SUM(TotalRejectedQuantity)
                    / NULLIF(
                        SUM(TotalReceivedQuantity),
                        0
                    )
                    AS DECIMAL(10,2)
                ) AS RejectionRatePct,

                CAST(
                    AVG(
                        CASE
                            WHEN FirstReceiptLeadTimeDays
                                IS NOT NULL
                                THEN FirstReceiptLeadTimeDays * 1.0
                        END
                    )
                    AS DECIMAL(18,2)
                ) AS AverageLeadTimeDays,

                CAST(
                    100.0
                    * SUM(
                        CASE
                            WHEN FirstReceiptDeliveryStatus
                                = 'First Receipt On Time'
                                THEN 1
                            ELSE 0
                        END
                    )
                    /
                    NULLIF(
                        SUM(
                            CASE
                                WHEN FirstReceiptDate IS NOT NULL
                                    THEN 1
                                ELSE 0
                            END
                        ),
                        0
                    )
                    AS DECIMAL(10,2)
                ) AS OnTimeReceiptRatePct

            FROM dbo.vw_PurchaseOrderPerformance

            WHERE
                OrderDate >= :start_date
                AND OrderDate <= :end_date

            GROUP BY
                SupplierID,
                SupplierName,
                SupplierTier
        )

        SELECT
            *,

            CASE
                WHEN
                    COALESCE(RejectionRatePct, 0) >= 5
                    OR COALESCE(OnTimeReceiptRatePct, 100) < 70
                    OR COALESCE(ReceiptRatePct, 100) < 80
                    THEN 'Critical'

                WHEN
                    COALESCE(RejectionRatePct, 0) >= 2
                    OR COALESCE(OnTimeReceiptRatePct, 100) < 85
                    OR COALESCE(ReceiptRatePct, 100) < 90
                    THEN 'Review'

                ELSE 'Healthy'
            END AS SupplierHealth

        FROM SupplierMetrics

        ORDER BY
            CASE
                WHEN
                    COALESCE(RejectionRatePct, 0) >= 5
                    OR COALESCE(OnTimeReceiptRatePct, 100) < 70
                    OR COALESCE(ReceiptRatePct, 100) < 80
                    THEN 1

                WHEN
                    COALESCE(RejectionRatePct, 0) >= 2
                    OR COALESCE(OnTimeReceiptRatePct, 100) < 85
                    OR COALESCE(ReceiptRatePct, 100) < 90
                    THEN 2

                ELSE 3
            END,
            ProcurementSpend DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )


# =============================================================================
# 7. Purchase Order Line Exceptions
# =============================================================================

def get_procurement_exceptions(
    start_date,
    end_date,
):

    return run_query(
        """
        SELECT
            PurchaseOrderID,
            PurchaseOrderNumber,
            PurchaseOrderItemID,

            SupplierName,
            SupplierTier,

            WarehouseName,

            OrderDate,
            ExpectedDeliveryDate,
            PurchaseOrderStatus,

            SKU,
            ProductName,

            OrderedQuantity,
            TotalReceivedQuantity,
            TotalRejectedQuantity,
            OutstandingQuantity,

            FirstReceiptDate,
            FinalReceiptDate,

            FirstReceiptLeadTimeDays,
            ReceiptRatePct,
            RejectionRatePct,
            FirstReceiptDeliveryStatus

        FROM dbo.vw_PurchaseOrderPerformance

        WHERE
            OrderDate >= :start_date
            AND OrderDate <= :end_date

            AND
            (
                OutstandingQuantity > 0
                OR TotalRejectedQuantity > 0
                OR FirstReceiptDeliveryStatus
                    IN (
                        'First Receipt Late',
                        'Not Received'
                    )
            )

        ORDER BY
            OutstandingQuantity DESC,
            TotalRejectedQuantity DESC;
        """,
        {
            "start_date": start_date,
            "end_date": end_date,
        },
    )