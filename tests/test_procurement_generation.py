"""
ERG Procurement Generation Test
"""

import pandas as pd

from python.database.connection import get_engine
from python.generation.purchase_orders import (
    generate_procurement,
)


def main():

    print("=" * 60)
    print("ERG PROCUREMENT GENERATION TEST")
    print("=" * 60)

    engine = get_engine()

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

    print("[5/5] Generating Procurement...")

    po, poi, receipts = generate_procurement(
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
        f"{len(po):,}"
    )

    print(
        f"Purchase Order Items: "
        f"{len(poi):,}"
    )

    print(
        f"Goods Receipts      : "
        f"{len(receipts):,}"
    )

    # =========================================================
    # PK
    # =========================================================

    assert po[
        "PurchaseOrderID"
    ].is_unique

    assert po[
        "PurchaseOrderNumber"
    ].is_unique

    assert poi[
        "PurchaseOrderItemID"
    ].is_unique

    assert receipts[
        "GoodsReceiptID"
    ].is_unique

    # =========================================================
    # FK
    # =========================================================

    invalid_supplier = (
        ~po[
            "SupplierID"
        ].isin(
            suppliers[
                "SupplierID"
            ]
        )
    ).sum()

    invalid_warehouse = (
        ~po[
            "WarehouseID"
        ].isin(
            warehouses[
                "WarehouseID"
            ]
        )
    ).sum()

    invalid_po = (
        ~poi[
            "PurchaseOrderID"
        ].isin(
            po[
                "PurchaseOrderID"
            ]
        )
    ).sum()

    invalid_product = (
        ~poi[
            "ProductID"
        ].isin(
            products[
                "ProductID"
            ]
        )
    ).sum()

    invalid_receipt_item = (
        ~receipts[
            "PurchaseOrderItemID"
        ].isin(
            poi[
                "PurchaseOrderItemID"
            ]
        )
    ).sum()

    print("\nFOREIGN KEY VALIDATION")
    print("-" * 60)

    print(
        f"Invalid Supplier       : "
        f"{invalid_supplier}"
    )

    print(
        f"Invalid Warehouse      : "
        f"{invalid_warehouse}"
    )

    print(
        f"Invalid PO             : "
        f"{invalid_po}"
    )

    print(
        f"Invalid Product        : "
        f"{invalid_product}"
    )

    print(
        f"Invalid Receipt Item   : "
        f"{invalid_receipt_item}"
    )

    # =========================================================
    # AMOUNTS
    # =========================================================

    expected_amount = (
        poi[
            "OrderedQuantity"
        ]
        *
        poi[
            "UnitPurchaseCost"
        ]
    ).round(2)

    amount_errors = (
        poi[
            "OrderedAmount"
        ].round(2)
        != expected_amount
    ).sum()

    print(
        f"\nOrdered Amount Errors : "
        f"{amount_errors}"
    )

    # =========================================================
    # RECEIPT QUANTITIES
    # =========================================================

    ordered = (
        poi
        .set_index(
            "PurchaseOrderItemID"
        )[
            "OrderedQuantity"
        ]
    )

    received = (
        receipts
        .groupby(
            "PurchaseOrderItemID"
        )[
            "ReceivedQuantity"
        ]
        .sum()
    )

    quantity_compare = (
        ordered
        .to_frame("Ordered")
        .join(
            received.to_frame(
                "Received"
            ),
            how="left",
        )
        .fillna(0)
    )

    quantity_errors = (
        quantity_compare[
            "Ordered"
        ]
        !=
        quantity_compare[
            "Received"
        ]
    ).sum()

    print(
        f"Receipt Quantity Errors: "
        f"{quantity_errors}"
    )

    invalid_rejections = (
        receipts[
            "RejectedQuantity"
        ]
        >
        receipts[
            "ReceivedQuantity"
        ]
    ).sum()

    print(
        f"Invalid Rejections     : "
        f"{invalid_rejections}"
    )

    # =========================================================
    # DATES
    # =========================================================

    receipt_context = (
        receipts
        .merge(
            poi[
                [
                    "PurchaseOrderItemID",
                    "PurchaseOrderID",
                ]
            ],
            on="PurchaseOrderItemID",
            validate="many_to_one",
        )
        .merge(
            po[
                [
                    "PurchaseOrderID",
                    "OrderDate",
                ]
            ],
            on="PurchaseOrderID",
            validate="many_to_one",
        )
    )

    invalid_dates = (
        receipt_context[
            "ReceiptDate"
        ]
        <
        receipt_context[
            "OrderDate"
        ]
    ).sum()

    print(
        f"Invalid Receipt Dates  : "
        f"{invalid_dates}"
    )

    # =========================================================
    # SUPPLIER PERFORMANCE
    # =========================================================

    performance = (
        receipt_context
        .merge(
            po[
                [
                    "PurchaseOrderID",
                    "SupplierID",
                    "ExpectedDeliveryDate",
                ]
            ],
            on="PurchaseOrderID",
            how="left",
            validate="many_to_one",
            suffixes=("", "_PO"),
        )
        .merge(
            suppliers[
                [
                    "SupplierID",
                    "SupplierTier",
                ]
            ],
            on="SupplierID",
            validate="many_to_one",
        )
    )

    performance[
        "Late"
    ] = (
        performance[
            "ReceiptDate"
        ]
        >
        performance[
            "ExpectedDeliveryDate"
        ]
    )

    tier_performance = (
        performance
        .groupby(
            "SupplierTier"
        )["Late"]
        .mean()
        .mul(100)
        .round(2)
    )

    print("\nLATE RECEIPT RATE BY TIER")
    print("-" * 60)

    print(tier_performance)

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert invalid_supplier == 0
    assert invalid_warehouse == 0
    assert invalid_po == 0
    assert invalid_product == 0
    assert invalid_receipt_item == 0

    assert amount_errors == 0
    assert quantity_errors == 0
    assert invalid_rejections == 0
    assert invalid_dates == 0

    print()
    print("=" * 60)
    print("PROCUREMENT TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()