"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : python/ml/feature_engineering.py
Purpose : Build temporally valid customer-inactivity ML datasets
===============================================================================

Prediction unit:
    One eligible customer at one prediction cutoff date.

Target:
    InactiveTarget = 1
    if customer makes NO completed purchase during the future outcome window.

Leakage rule:
    All features use events on or before CutoffDate.
    Target uses events strictly after CutoffDate.
===============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import logging

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
DATA_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SnapshotConfig:
    name: str
    cutoff_date: str
    outcome_days: int = 180
    min_history_days: int = 90


# Replace these dates after confirming the actual dataset range.
SNAPSHOTS = [
    SnapshotConfig(
        name="train",
        cutoff_date="2024-06-30",
        outcome_days=180,
    ),
    SnapshotConfig(
        name="validation",
        cutoff_date="2024-12-31",
        outcome_days=180,
    ),
    SnapshotConfig(
        name="test",
        cutoff_date="2025-06-30",
        outcome_days=180,
    ),
]


def get_engine() -> Engine:
    """
    SQL Server connection.

    Adjust server/driver if your local SQL Server configuration differs.
    """

    connection_url = (
        "mssql+pyodbc://localhost/BusinessAnalyticsDB"
        "?driver=ODBC+Driver+17+for+SQL+Server"
        "&trusted_connection=yes"
    )

    return create_engine(
        connection_url,
        fast_executemany=True,
        pool_pre_ping=True,
    )


FEATURE_QUERY = text(
    """
    DECLARE @CutoffDate DATE = :cutoff_date;
    DECLARE @OutcomeDays INT = :outcome_days;
    DECLARE @MinimumHistoryDays INT = :min_history_days;

    /* ================================================================
       1. Eligible customers

       Requirements:
       - Joined sufficiently before cutoff
       - Has at least one completed purchase by cutoff
       ================================================================ */

    WITH EligibleCustomers AS
    (
        SELECT
            customer.CustomerID,
            customer.JoinDate,
            customer.IsLoyaltyMember,
            customer.LoyaltyJoinDate,
            customer.AcquisitionChannel

        FROM dbo.Customers AS customer

        WHERE
            customer.JoinDate <= DATEADD(
                DAY,
                -@MinimumHistoryDays,
                @CutoffDate
            )

            AND EXISTS
            (
                SELECT 1
                FROM dbo.Orders AS ord
                WHERE
                    ord.CustomerID = customer.CustomerID
                    AND ord.OrderStatus = 'Completed'
                    AND ord.OrderDateTime < DATEADD(
                        DAY,
                        1,
                        @CutoffDate
                    )
            )
    ),

    /* ================================================================
       2. Historical completed orders
       ================================================================ */

    HistoricalOrders AS
    (
        SELECT
            ord.OrderID,
            ord.CustomerID,
            ord.OrderDateTime,
            ord.ChannelID,

            SUM(item.Quantity)
                AS OrderUnits,

            SUM(item.GrossSalesAmount)
                AS OrderGrossSales,

            SUM(item.DiscountAmount)
                AS OrderDiscountAmount,

            SUM(item.NetSalesAmount)
                AS OrderRevenue,

            SUM(item.GrossProfitAmount)
                AS OrderGrossProfit,

            MAX(
                CASE
                    WHEN item.DiscountAmount > 0 THEN 1
                    ELSE 0
                END
            ) AS UsedDiscount

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE
            ord.OrderStatus = 'Completed'

            AND ord.OrderDateTime < DATEADD(
                DAY,
                1,
                @CutoffDate
            )

        GROUP BY
            ord.OrderID,
            ord.CustomerID,
            ord.OrderDateTime,
            ord.ChannelID
    ),

    /* ================================================================
       3. Order sequencing
       ================================================================ */

    HistoricalOrderSequence AS
    (
        SELECT
            historicalOrder.*,

            LAG(historicalOrder.OrderDateTime) OVER
            (
                PARTITION BY historicalOrder.CustomerID
                ORDER BY
                    historicalOrder.OrderDateTime,
                    historicalOrder.OrderID
            ) AS PreviousOrderDateTime,

            ROW_NUMBER() OVER
            (
                PARTITION BY historicalOrder.CustomerID
                ORDER BY
                    historicalOrder.OrderDateTime DESC,
                    historicalOrder.OrderID DESC
            ) AS ReverseOrderSequence

        FROM HistoricalOrders AS historicalOrder
    ),

    /* ================================================================
       4. Customer commercial features
       ================================================================ */

    CustomerCommercialFeatures AS
    (
        SELECT
            historicalOrder.CustomerID,

            MIN(CAST(historicalOrder.OrderDateTime AS DATE))
                AS FirstPurchaseDate,

            MAX(CAST(historicalOrder.OrderDateTime AS DATE))
                AS LastPurchaseDate,

            DATEDIFF(
                DAY,
                MAX(CAST(historicalOrder.OrderDateTime AS DATE)),
                @CutoffDate
            ) AS RecencyDays,

            MAX(
                CASE
                    WHEN historicalOrder.ReverseOrderSequence = 1
                         AND historicalOrder.PreviousOrderDateTime IS NOT NULL
                    THEN DATEDIFF(
                        DAY,
                        historicalOrder.PreviousOrderDateTime,
                        historicalOrder.OrderDateTime
                    )
                END
            ) AS DaysSincePreviousOrder,

            COUNT(*)
                AS LifetimeOrders,

            SUM(
                CASE
                    WHEN historicalOrder.OrderDateTime
                         >= DATEADD(DAY, -30, @CutoffDate)
                    THEN 1 ELSE 0
                END
            ) AS OrdersLast30Days,

            SUM(
                CASE
                    WHEN historicalOrder.OrderDateTime
                         >= DATEADD(DAY, -90, @CutoffDate)
                    THEN 1 ELSE 0
                END
            ) AS OrdersLast90Days,

            SUM(
                CASE
                    WHEN historicalOrder.OrderDateTime
                         >= DATEADD(DAY, -180, @CutoffDate)
                    THEN 1 ELSE 0
                END
            ) AS OrdersLast180Days,

            SUM(historicalOrder.OrderRevenue)
                AS LifetimeRevenue,

            SUM(
                CASE
                    WHEN historicalOrder.OrderDateTime
                         >= DATEADD(DAY, -90, @CutoffDate)
                    THEN historicalOrder.OrderRevenue
                    ELSE 0
                END
            ) AS RevenueLast90Days,

            SUM(
                CASE
                    WHEN historicalOrder.OrderDateTime
                         >= DATEADD(DAY, -180, @CutoffDate)
                    THEN historicalOrder.OrderRevenue
                    ELSE 0
                END
            ) AS RevenueLast180Days,

            SUM(historicalOrder.OrderGrossProfit)
                AS LifetimeGrossProfit,

            SUM(historicalOrder.OrderRevenue)
            / NULLIF(COUNT(*), 0)
                AS AverageOrderValue,

            100.0 * SUM(historicalOrder.OrderGrossProfit)
            / NULLIF(SUM(historicalOrder.OrderRevenue), 0)
                AS AverageGrossMarginPct,

            100.0 * SUM(historicalOrder.OrderDiscountAmount)
            / NULLIF(SUM(historicalOrder.OrderGrossSales), 0)
                AS AverageDiscountRatePct,

            1.0 * SUM(historicalOrder.UsedDiscount)
            / NULLIF(COUNT(*), 0)
                AS DiscountedOrderShare,

            COUNT(DISTINCT historicalOrder.ChannelID)
                AS DistinctChannelsUsed

        FROM HistoricalOrderSequence AS historicalOrder

        GROUP BY historicalOrder.CustomerID
    ),

    /* ================================================================
       5. Channel features
       ================================================================ */

    CustomerChannelFeatures AS
    (
        SELECT
            historicalOrder.CustomerID,

            1.0 * SUM(
                CASE
                    WHEN channel.ChannelName = 'E-commerce'
                    THEN 1 ELSE 0
                END
            )
            / NULLIF(COUNT(*), 0)
                AS EcommerceOrderShare,

            1.0 * SUM(
                CASE
                    WHEN channel.ChannelName <> 'E-commerce'
                    THEN 1 ELSE 0
                END
            )
            / NULLIF(COUNT(*), 0)
                AS StoreOrderShare

        FROM HistoricalOrders AS historicalOrder

        INNER JOIN dbo.SalesChannels AS channel
            ON historicalOrder.ChannelID = channel.ChannelID

        GROUP BY historicalOrder.CustomerID
    ),

    /* ================================================================
       6. Product diversity features
       ================================================================ */

    ProductFeatures AS
    (
        SELECT
            ord.CustomerID,

            COUNT(DISTINCT category.CategoryID)
                AS CategoryDiversity,

            COUNT(DISTINCT department.DepartmentID)
                AS DepartmentDiversity,

            1.0 * SUM(
                CASE
                    WHEN brand.BrandTier = 'Premium'
                    THEN item.Quantity
                    ELSE 0
                END
            )
            / NULLIF(SUM(item.Quantity), 0)
                AS PremiumProductShare

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        INNER JOIN dbo.Products AS product
            ON item.ProductID = product.ProductID

        INNER JOIN dbo.Brands AS brand
            ON product.BrandID = brand.BrandID

        INNER JOIN dbo.Subcategories AS subcategory
            ON product.SubcategoryID = subcategory.SubcategoryID

        INNER JOIN dbo.Categories AS category
            ON subcategory.CategoryID = category.CategoryID

        INNER JOIN dbo.Departments AS department
            ON category.DepartmentID = department.DepartmentID

        WHERE
            ord.OrderStatus = 'Completed'
            AND ord.OrderDateTime < DATEADD(
                DAY,
                1,
                @CutoffDate
            )

        GROUP BY ord.CustomerID
    ),

    /* ================================================================
       7. Historical returns

       Only returns observed by cutoff are included.
       ================================================================ */

    HistoricalReturns AS
    (
        SELECT
            ord.CustomerID,

            SUM(ret.ReturnQuantity)
                AS HistoricalReturnedUnits,

            SUM(ret.RefundAmount)
                AS HistoricalReturnedValue

        FROM dbo.Returns AS ret

        INNER JOIN dbo.OrderItems AS item
            ON ret.OrderItemID = item.OrderItemID

        INNER JOIN dbo.Orders AS ord
            ON item.OrderID = ord.OrderID

        WHERE
            ord.OrderStatus = 'Completed'
            AND ret.ReturnDate <= @CutoffDate

        GROUP BY ord.CustomerID
    ),

    HistoricalSoldUnits AS
    (
        SELECT
            ord.CustomerID,
            SUM(item.Quantity) AS HistoricalSoldUnits

        FROM dbo.Orders AS ord

        INNER JOIN dbo.OrderItems AS item
            ON ord.OrderID = item.OrderID

        WHERE
            ord.OrderStatus = 'Completed'
            AND ord.OrderDateTime < DATEADD(
                DAY,
                1,
                @CutoffDate
            )

        GROUP BY ord.CustomerID
    ),

    /* ================================================================
       8. Historical delivery experience

       Shipment outcomes are included only if delivery outcome was observed
       by the cutoff.
       ================================================================ */

    DeliveryFeatures AS
    (
        SELECT
            ord.CustomerID,

            AVG(
                CAST(
                    DATEDIFF(
                        DAY,
                        shipment.ShippedDateTime,
                        shipment.DeliveredDateTime
                    )
                    AS DECIMAL(18,4)
                )
            ) AS AverageDeliveryTimeDays,

            1.0 * SUM(
                CASE
                    WHEN
                        CAST(shipment.DeliveredDateTime AS DATE)
                        > shipment.PromisedDeliveryDate
                    THEN 1 ELSE 0
                END
            )
            / NULLIF(COUNT(*), 0)
                AS HistoricalDelayedDeliveryRate

        FROM dbo.Shipments AS shipment

        INNER JOIN dbo.Orders AS ord
            ON shipment.OrderID = ord.OrderID

        WHERE
            ord.OrderStatus = 'Completed'

            AND shipment.DeliveredDateTime IS NOT NULL

            AND shipment.DeliveredDateTime < DATEADD(
                DAY,
                1,
                @CutoffDate
            )

        GROUP BY ord.CustomerID
    ),

    /* ================================================================
       9. Future target

       Target = 1 when there is NO completed order after cutoff and within
       the future outcome window.
       ================================================================ */

    FutureActivity AS
    (
        SELECT
            ord.CustomerID,

            COUNT(*) AS FutureCompletedOrders

        FROM dbo.Orders AS ord

        WHERE
            ord.OrderStatus = 'Completed'

            AND ord.OrderDateTime >= DATEADD(
                DAY,
                1,
                @CutoffDate
            )

            AND ord.OrderDateTime < DATEADD(
                DAY,
                @OutcomeDays + 1,
                @CutoffDate
            )

        GROUP BY ord.CustomerID
    )

    /* ================================================================
       10. Final ML snapshot
       ================================================================ */

    SELECT
        eligible.CustomerID,

        @CutoffDate AS CutoffDate,

        DATEADD(
            DAY,
            @OutcomeDays,
            @CutoffDate
        ) AS OutcomeEndDate,

        commercial.RecencyDays,

        COALESCE(
            commercial.DaysSincePreviousOrder,
            commercial.RecencyDays
        ) AS DaysSincePreviousOrder,

        commercial.LifetimeOrders,
        commercial.OrdersLast30Days,
        commercial.OrdersLast90Days,
        commercial.OrdersLast180Days,

        commercial.LifetimeRevenue,
        commercial.RevenueLast90Days,
        commercial.RevenueLast180Days,
        commercial.AverageOrderValue,

        commercial.LifetimeGrossProfit,
        commercial.AverageGrossMarginPct,

        DATEDIFF(
            DAY,
            eligible.JoinDate,
            @CutoffDate
        ) AS CustomerTenureDays,

        eligible.IsLoyaltyMember,

        CASE
            WHEN
                eligible.IsLoyaltyMember = 1
                AND eligible.LoyaltyJoinDate IS NOT NULL
                AND eligible.LoyaltyJoinDate <= @CutoffDate
            THEN DATEDIFF(
                DAY,
                eligible.LoyaltyJoinDate,
                @CutoffDate
            )
            ELSE 0
        END AS LoyaltyTenureDays,

        eligible.AcquisitionChannel,

        commercial.AverageDiscountRatePct,
        commercial.DiscountedOrderShare,

        COALESCE(
            returns.HistoricalReturnedUnits,
            0
        ) AS HistoricalReturnedUnits,

        COALESCE(
            returns.HistoricalReturnedValue,
            0
        ) AS HistoricalReturnedValue,

        1.0 * COALESCE(
            returns.HistoricalReturnedUnits,
            0
        )
        / NULLIF(soldUnits.HistoricalSoldUnits, 0)
            AS HistoricalReturnRate,

        COALESCE(
            channelFeatures.EcommerceOrderShare,
            0
        ) AS EcommerceOrderShare,

        COALESCE(
            channelFeatures.StoreOrderShare,
            0
        ) AS StoreOrderShare,

        CASE
            WHEN commercial.DistinctChannelsUsed > 1
                THEN 1
            ELSE 0
        END AS OmnichannelFlag,

        COALESCE(
            productFeatures.CategoryDiversity,
            0
        ) AS CategoryDiversity,

        COALESCE(
            productFeatures.DepartmentDiversity,
            0
        ) AS DepartmentDiversity,

        COALESCE(
            productFeatures.PremiumProductShare,
            0
        ) AS PremiumProductShare,

        COALESCE(
            delivery.AverageDeliveryTimeDays,
            0
        ) AS AverageDeliveryTimeDays,

        COALESCE(
            delivery.HistoricalDelayedDeliveryRate,
            0
        ) AS HistoricalDelayedDeliveryRate,

        CASE
            WHEN COALESCE(
                future.FutureCompletedOrders,
                0
            ) = 0
                THEN 1
            ELSE 0
        END AS InactiveTarget

    FROM EligibleCustomers AS eligible

    INNER JOIN CustomerCommercialFeatures AS commercial
        ON eligible.CustomerID = commercial.CustomerID

    INNER JOIN HistoricalSoldUnits AS soldUnits
        ON eligible.CustomerID = soldUnits.CustomerID

    LEFT JOIN HistoricalReturns AS returns
        ON eligible.CustomerID = returns.CustomerID

    LEFT JOIN CustomerChannelFeatures AS channelFeatures
        ON eligible.CustomerID = channelFeatures.CustomerID

    LEFT JOIN ProductFeatures AS productFeatures
        ON eligible.CustomerID = productFeatures.CustomerID

    LEFT JOIN DeliveryFeatures AS delivery
        ON eligible.CustomerID = delivery.CustomerID

    LEFT JOIN FutureActivity AS future
        ON eligible.CustomerID = future.CustomerID

    ORDER BY eligible.CustomerID;
    """
)


def build_snapshot(
    engine: Engine,
    config: SnapshotConfig,
) -> pd.DataFrame:
    """Build one temporally isolated customer snapshot."""

    logger.info(
        "Building %s snapshot | cutoff=%s | outcome=%s days",
        config.name,
        config.cutoff_date,
        config.outcome_days,
    )

    with engine.connect() as connection:
        df = pd.read_sql_query(
            FEATURE_QUERY,
            connection,
            params={
                "cutoff_date": config.cutoff_date,
                "outcome_days": config.outcome_days,
                "min_history_days": config.min_history_days,
            },
        )

    if df.empty:
        raise ValueError(
            f"{config.name} snapshot produced zero eligible customers."
        )

    return df


def validate_snapshot(
    df: pd.DataFrame,
    config: SnapshotConfig,
) -> None:
    """Run basic leakage and dataset-integrity checks."""

    if df["CustomerID"].duplicated().any():
        raise ValueError(
            f"{config.name}: duplicate CustomerID detected."
        )

    if not df["InactiveTarget"].isin([0, 1]).all():
        raise ValueError(
            f"{config.name}: target contains invalid values."
        )

    if (df["RecencyDays"] < 0).any():
        raise ValueError(
            f"{config.name}: negative RecencyDays detected."
        )

    if (df["LifetimeOrders"] <= 0).any():
        raise ValueError(
            f"{config.name}: customer without historical purchase detected."
        )

    cutoff = pd.Timestamp(config.cutoff_date)

    if not (pd.to_datetime(df["CutoffDate"]) == cutoff).all():
        raise ValueError(
            f"{config.name}: inconsistent cutoff dates."
        )

    target_rate = df["InactiveTarget"].mean()

    logger.info(
        "%s | customers=%s | inactive=%s | positive_rate=%.2f%%",
        config.name,
        len(df),
        int(df["InactiveTarget"].sum()),
        target_rate * 100,
    )

    if target_rate == 0 or target_rate == 1:
        logger.warning(
            "%s snapshot contains only one target class.",
            config.name,
        )


def save_snapshot(
    df: pd.DataFrame,
    config: SnapshotConfig,
) -> Path:
    """Save snapshot as CSV."""

    output_path = (
        DATA_DIR
        / f"customer_inactivity_{config.name}.csv"
    )

    df.to_csv(
        output_path,
        index=False,
    )

    logger.info(
        "Saved %s",
        output_path,
    )

    return output_path


def build_all_snapshots() -> None:
    """Create train, validation and test datasets."""

    engine = get_engine()

    datasets: dict[str, pd.DataFrame] = {}

    try:
        for config in SNAPSHOTS:
            df = build_snapshot(
                engine=engine,
                config=config,
            )

            validate_snapshot(
                df=df,
                config=config,
            )

            save_snapshot(
                df=df,
                config=config,
            )

            datasets[config.name] = df

    finally:
        engine.dispose()

    print("\nML DATASET SUMMARY")
    print("=" * 70)

    for name, df in datasets.items():
        print(
            f"{name:<12} "
            f"rows={len(df):>8,} | "
            f"inactive={df['InactiveTarget'].sum():>8,} | "
            f"rate={df['InactiveTarget'].mean():>7.2%}"
        )


if __name__ == "__main__":
    build_all_snapshots()