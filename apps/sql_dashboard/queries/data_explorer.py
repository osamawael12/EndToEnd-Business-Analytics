"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
File        : queries/data_explorer.py
Purpose     : Safe exploration of approved analytical views
===============================================================================
"""

from __future__ import annotations

from .common import run_query


# =============================================================================
# Approved Views
# =============================================================================

APPROVED_VIEWS = {
    "Sales Detail": {
        "view": "dbo.vw_SalesDetail",
        "grain": "One row per completed OrderItem",
        "description": "Detailed completed sales transactions.",
    },

    "Order Summary": {
        "view": "dbo.vw_OrderSummary",
        "grain": "One row per completed Order",
        "description": "Safe order-level commercial summary.",
    },

    "Daily Sales": {
        "view": "dbo.vw_DailySales",
        "grain": "One row per calendar date",
        "description": "Daily commercial performance including zero-sales dates.",
    },

    "Monthly Sales": {
        "view": "dbo.vw_MonthlySales",
        "grain": "One row per active sales month",
        "description": "Monthly commercial performance.",
    },

    "Customer Summary": {
        "view": "dbo.vw_CustomerSummary",
        "grain": "One row per purchasing customer",
        "description": "Customer lifetime commercial summary.",
    },

    "Product Performance": {
        "view": "dbo.vw_ProductPerformance",
        "grain": "One row per product",
        "description": "Product-level sales, profit and return performance.",
    },

    "Store Performance": {
        "view": "dbo.vw_StorePerformance",
        "grain": "One row per store",
        "description": "Physical store commercial performance.",
    },

    "Return Analysis": {
        "view": "dbo.vw_ReturnAnalysis",
        "grain": "One row per returned OrderItem",
        "description": "Aggregated return performance by sold item.",
    },

    "Inventory Snapshots": {
        "view": "dbo.vw_InventoryStatus",
        "grain": "One row per inventory snapshot record",
        "description": "Historical point-in-time inventory snapshots.",
    },

    "Current Inventory": {
        "view": "dbo.vw_CurrentInventoryStatus",
        "grain": "One row per product and inventory location",
        "description": "Latest inventory position per product/location.",
    },

    "Purchase Order Performance": {
        "view": "dbo.vw_PurchaseOrderPerformance",
        "grain": "One row per PurchaseOrderItem",
        "description": "Procurement and receipt performance.",
    },

    "Supplier Performance": {
        "view": "dbo.vw_SupplierPerformance",
        "grain": "One row per supplier",
        "description": "Supplier procurement and quality performance.",
    },

    "Campaign Performance": {
        "view": "dbo.vw_CampaignPerformance",
        "grain": "One row per marketing campaign",
        "description": "Campaign audience, attribution and commercial metrics.",
    },

    "Fulfillment Performance": {
        "view": "dbo.vw_FulfillmentPerformance",
        "grain": "One row per shipment",
        "description": "Shipment and delivery performance.",
    },

    "Carrier Performance": {
        "view": "dbo.vw_CarrierPerformance",
        "grain": "One row per carrier",
        "description": "Carrier-level fulfillment performance.",
    },

    "Payment Performance": {
        "view": "dbo.vw_PaymentPerformance",
        "grain": "One row per payment event",
        "description": "Payment event analysis.",
    },
}


# =============================================================================
# View Configuration
# =============================================================================

def get_approved_views() -> dict:
    """Return the approved view registry."""

    return APPROVED_VIEWS.copy()


def _get_view_config(
    display_name: str,
) -> dict:

    if display_name not in APPROVED_VIEWS:

        raise ValueError(
            "The requested analytical view "
            "is not approved for Data Explorer."
        )

    return APPROVED_VIEWS[
        display_name
    ]


# =============================================================================
# Column Metadata
# =============================================================================

def get_view_columns(
    display_name: str,
):

    config = _get_view_config(
        display_name
    )

    view_name = (
        config["view"]
        .split(".")[-1]
    )

    return run_query(
        """
        SELECT
            COLUMN_NAME AS ColumnName,
            DATA_TYPE AS DataType,
            CHARACTER_MAXIMUM_LENGTH
                AS MaximumLength,
            NUMERIC_PRECISION
                AS NumericPrecision,
            NUMERIC_SCALE
                AS NumericScale,
            IS_NULLABLE
                AS IsNullable,
            ORDINAL_POSITION
                AS OrdinalPosition

        FROM INFORMATION_SCHEMA.COLUMNS

        WHERE
            TABLE_SCHEMA = 'dbo'
            AND TABLE_NAME = :view_name

        ORDER BY
            ORDINAL_POSITION;
        """,
        {
            "view_name": view_name,
        },
    )


# =============================================================================
# Row Count
# =============================================================================

def get_view_row_count(
    display_name: str,
):

    config = _get_view_config(
        display_name
    )

    view_name = config["view"]

    return run_query(
        f"""
        SELECT
            COUNT_BIG(*) AS TotalRows
        FROM {view_name};
        """,
        {},
    )


# =============================================================================
# View Preview
# =============================================================================

def get_view_preview(
    display_name: str,
    row_limit: int = 500,
):

    config = _get_view_config(
        display_name
    )

    view_name = config["view"]

    row_limit = max(
        1,
        min(
            int(row_limit),
            5000,
        ),
    )

    return run_query(
        f"""
        SELECT TOP ({row_limit})
            *
        FROM {view_name};
        """,
        {},
    )


# =============================================================================
# NULL Profile
# =============================================================================

def get_null_profile(
    display_name: str,
    columns: list[str],
):

    config = _get_view_config(
        display_name
    )

    view_name = config["view"]

    metadata = get_view_columns(
        display_name
    )

    allowed_columns = set(
        metadata[
            "ColumnName"
        ].tolist()
    )

    safe_columns = [
        column
        for column in columns
        if column in allowed_columns
    ]


    if not safe_columns:

        return None


    expressions = []


    for column in safe_columns:

        escaped_column = (
            column.replace(
                "]",
                "]]",
            )
        )

        expressions.append(
            f"""
            SUM(
                CASE
                    WHEN [{escaped_column}] IS NULL
                        THEN 1
                    ELSE 0
                END
            ) AS [{escaped_column}]
            """
        )


    select_sql = ",\n".join(
        expressions
    )


    return run_query(
        f"""
        SELECT
            COUNT_BIG(*) AS TotalRows,
            {select_sql}

        FROM {view_name};
        """,
        {},
    )