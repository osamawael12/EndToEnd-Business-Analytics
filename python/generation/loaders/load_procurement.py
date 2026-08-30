"""
ERG Procurement Loader
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.purchase_orders import generate_procurement


def main():

    print("=" * 60)
    print("ERG PROCUREMENT LOAD")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ DEPENDENCIES
    # =========================================================

    print("\n[1/5] Reading Products...")

    products = pd.read_sql(
        "SELECT * FROM dbo.Products;",
        engine,
    )

    print("[2/5] Reading Suppliers...")

    suppliers = pd.read_sql(
        "SELECT * FROM dbo.Suppliers;",
        engine,
    )

    print("[3/5] Reading ProductSuppliers...")

    product_suppliers = pd.read_sql(
        "SELECT * FROM dbo.ProductSuppliers;",
        engine,
    )

    print("[4/5] Reading Warehouses...")

    warehouses = pd.read_sql(
        "SELECT * FROM dbo.Warehouses;",
        engine,
    )

    # =========================================================
    # GENERATE
    # =========================================================

    print("[5/5] Generating procurement data...")

    (
        purchase_orders,
        purchase_order_items,
        goods_receipts,
    ) = generate_procurement(
        products=products,
        suppliers=suppliers,
        product_suppliers=product_suppliers,
        warehouses=warehouses,
        seed=42,
        purchase_order_count=2500,
    )

    print("\nGENERATED DATA")
    print("-" * 60)

    print(
        f"Purchase Orders     : "
        f"{len(purchase_orders):,}"
    )

    print(
        f"Purchase Order Items: "
        f"{len(purchase_order_items):,}"
    )

    print(
        f"Goods Receipts      : "
        f"{len(goods_receipts):,}"
    )

    # =========================================================
    # PRE-LOAD VALIDATION
    # =========================================================

    assert purchase_orders[
        "PurchaseOrderID"
    ].is_unique

    assert purchase_orders[
        "PurchaseOrderNumber"
    ].is_unique

    assert purchase_order_items[
        "PurchaseOrderItemID"
    ].is_unique

    assert goods_receipts[
        "GoodsReceiptID"
    ].is_unique

    assert purchase_orders[
        "SupplierID"
    ].isin(
        suppliers["SupplierID"]
    ).all()

    assert purchase_orders[
        "WarehouseID"
    ].isin(
        warehouses["WarehouseID"]
    ).all()

    assert purchase_order_items[
        "PurchaseOrderID"
    ].isin(
        purchase_orders[
            "PurchaseOrderID"
        ]
    ).all()

    assert purchase_order_items[
        "ProductID"
    ].isin(
        products["ProductID"]
    ).all()

    assert goods_receipts[
        "PurchaseOrderItemID"
    ].isin(
        purchase_order_items[
            "PurchaseOrderItemID"
        ]
    ).all()

    print(
        "Pre-load validation PASSED."
    )

    # =========================================================
    # LOAD IN FK ORDER
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        purchase_orders,
        "PurchaseOrders",
    )

    load_dataframe(
        purchase_order_items,
        "PurchaseOrderItems",
    )

    load_dataframe(
        goods_receipts,
        "GoodsReceipts",
    )

    # =========================================================
    # SQL COUNTS
    # =========================================================

    with engine.connect() as connection:

        counts = connection.execute(
            text(
                """
                SELECT

                    (
                        SELECT COUNT(*)
                        FROM dbo.PurchaseOrders
                    ) AS PurchaseOrders,

                    (
                        SELECT COUNT(*)
                        FROM dbo.PurchaseOrderItems
                    ) AS PurchaseOrderItems,

                    (
                        SELECT COUNT(*)
                        FROM dbo.GoodsReceipts
                    ) AS GoodsReceipts;
                """
            )
        ).mappings().one()

    print("\nSQL SERVER COUNTS")
    print("-" * 60)

    print(
        f"Purchase Orders     : "
        f"{counts['PurchaseOrders']:,}"
    )

    print(
        f"Purchase Order Items: "
        f"{counts['PurchaseOrderItems']:,}"
    )

    print(
        f"Goods Receipts      : "
        f"{counts['GoodsReceipts']:,}"
    )

    # =========================================================
    # SQL QUALITY CHECKS
    # =========================================================

    with engine.connect() as connection:

        quantity_errors = connection.execute(
            text(
                """
                WITH ReceiptTotals AS
                (
                    SELECT
                        PurchaseOrderItemID,
                        SUM(
                            ReceivedQuantity
                        ) AS ReceivedQuantity
                    FROM dbo.GoodsReceipts
                    GROUP BY
                        PurchaseOrderItemID
                )
                SELECT COUNT(*)

                FROM dbo.PurchaseOrderItems AS poi

                LEFT JOIN ReceiptTotals AS rt
                    ON poi.PurchaseOrderItemID
                     = rt.PurchaseOrderItemID

                WHERE
                    poi.OrderedQuantity
                    <>
                    COALESCE(
                        rt.ReceivedQuantity,
                        0
                    );
                """
            )
        ).scalar_one()

        invalid_dates = connection.execute(
            text(
                """
                SELECT COUNT(*)

                FROM dbo.GoodsReceipts AS gr

                INNER JOIN dbo.PurchaseOrderItems AS poi
                    ON gr.PurchaseOrderItemID
                     = poi.PurchaseOrderItemID

                INNER JOIN dbo.PurchaseOrders AS po
                    ON poi.PurchaseOrderID
                     = po.PurchaseOrderID

                WHERE
                    gr.ReceiptDate
                    <
                    po.OrderDate;
                """
            )
        ).scalar_one()

        invalid_amounts = connection.execute(
            text(
                """
                SELECT COUNT(*)

                FROM dbo.PurchaseOrderItems

                WHERE
                    ABS(
                        OrderedAmount
                        -
                        ROUND(
                            OrderedQuantity
                            * UnitPurchaseCost,
                            2
                        )
                    ) > 0.01;
                """
            )
        ).scalar_one()

        invalid_rejections = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.GoodsReceipts
                WHERE
                    RejectedQuantity
                    >
                    ReceivedQuantity;
                """
            )
        ).scalar_one()

    print("\nSQL QUALITY VALIDATION")
    print("-" * 60)

    print(
        f"Quantity Mismatches : "
        f"{quantity_errors:,}"
    )

    print(
        f"Invalid Dates       : "
        f"{invalid_dates:,}"
    )

    print(
        f"Amount Errors       : "
        f"{invalid_amounts:,}"
    )

    print(
        f"Invalid Rejections  : "
        f"{invalid_rejections:,}"
    )

    # =========================================================
    # PROCUREMENT VALUE
    # =========================================================

    with engine.connect() as connection:

        procurement = connection.execute(
            text(
                """
                SELECT
                    CAST(
                        SUM(OrderedAmount)
                        AS DECIMAL(18,2)
                    ) AS ProcurementSpend,

                    SUM(
                        OrderedQuantity
                    ) AS OrderedUnits

                FROM dbo.PurchaseOrderItems;
                """
            )
        ).mappings().one()

    print("\nPROCUREMENT CONTROLS")
    print("-" * 60)

    print(
        f"Procurement Spend : "
        f"AED "
        f"{procurement['ProcurementSpend']:,.2f}"
    )

    print(
        f"Ordered Units     : "
        f"{procurement['OrderedUnits']:,}"
    )

    # =========================================================
    # SUPPLIER TIER PERFORMANCE
    # =========================================================

    with engine.connect() as connection:

        performance = connection.execute(
            text(
                """
                WITH POReceipt AS
                (
                    SELECT
                        po.PurchaseOrderID,
                        po.SupplierID,
                        po.ExpectedDeliveryDate,
                        MAX(
                            gr.ReceiptDate
                        ) AS FinalReceiptDate

                    FROM dbo.PurchaseOrders AS po

                    INNER JOIN dbo.PurchaseOrderItems AS poi
                        ON po.PurchaseOrderID
                         = poi.PurchaseOrderID

                    INNER JOIN dbo.GoodsReceipts AS gr
                        ON poi.PurchaseOrderItemID
                         = gr.PurchaseOrderItemID

                    GROUP BY
                        po.PurchaseOrderID,
                        po.SupplierID,
                        po.ExpectedDeliveryDate
                )

                SELECT
                    s.SupplierTier,

                    COUNT(*) AS PurchaseOrders,

                    SUM(
                        CASE
                            WHEN pr.FinalReceiptDate
                                 >
                                 pr.ExpectedDeliveryDate
                            THEN 1
                            ELSE 0
                        END
                    ) AS LateOrders,

                    CAST(
                        100.0
                        *
                        SUM(
                            CASE
                                WHEN pr.FinalReceiptDate
                                     >
                                     pr.ExpectedDeliveryDate
                                THEN 1
                                ELSE 0
                            END
                        )
                        /
                        COUNT(*)
                        AS DECIMAL(6,2)
                    ) AS LateRatePct

                FROM POReceipt AS pr

                INNER JOIN dbo.Suppliers AS s
                    ON pr.SupplierID
                     = s.SupplierID

                GROUP BY
                    s.SupplierTier

                ORDER BY
                    LateRatePct;
                """
            )
        ).mappings().all()

    print("\nSUPPLIER TIER PERFORMANCE")
    print("-" * 60)

    for row in performance:

        print(
            f"{row['SupplierTier']:<12}"
            f" | "
            f"{row['PurchaseOrders']:>5,} POs"
            f" | "
            f"{row['LateRatePct']:>6}% late"
        )

    # =========================================================
    # FINAL ASSERTIONS
    # =========================================================

    assert (
        counts["PurchaseOrders"]
        == len(purchase_orders)
    )

    assert (
        counts["PurchaseOrderItems"]
        == len(purchase_order_items)
    )

    assert (
        counts["GoodsReceipts"]
        == len(goods_receipts)
    )

    assert quantity_errors == 0
    assert invalid_dates == 0
    assert invalid_amounts == 0
    assert invalid_rejections == 0

    print()
    print("=" * 60)
    print(
        "PROCUREMENT LOAD & VALIDATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()