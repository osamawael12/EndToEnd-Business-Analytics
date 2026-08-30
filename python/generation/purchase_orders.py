"""
ERG Synthetic Procurement Generator

Generates:
- PurchaseOrders
- PurchaseOrderItems
- GoodsReceipts
"""

import random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd


def money(value) -> float:
    return float(
        Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )


SUPPLIER_PERFORMANCE = {
    "Strategic": {
        "late_probability": 0.08,
        "partial_probability": 0.08,
        "rejection_probability": 0.015,
    },
    "Preferred": {
        "late_probability": 0.15,
        "partial_probability": 0.14,
        "rejection_probability": 0.025,
    },
    "Standard": {
        "late_probability": 0.27,
        "partial_probability": 0.22,
        "rejection_probability": 0.045,
    },
}


def generate_procurement(
    products: pd.DataFrame,
    suppliers: pd.DataFrame,
    product_suppliers: pd.DataFrame,
    warehouses: pd.DataFrame,
    seed: int = 42,
    purchase_order_count: int = 2500,
):

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    supplier_lookup = (
        suppliers
        .set_index("SupplierID")
    )

    warehouse_ids = (
        warehouses[
            "WarehouseID"
        ].tolist()
    )

    product_supplier_groups = (
        product_suppliers
        .groupby("SupplierID")
    )

    # Suppliers that actually have products.
    available_supplier_ids = list(
        product_supplier_groups.groups.keys()
    )

    purchase_order_rows = []
    purchase_order_item_rows = []
    goods_receipt_rows = []

    purchase_order_item_id = 1
    goods_receipt_id = 1

    # =========================================================
    # PURCHASE ORDERS
    # =========================================================

    for po_id in range(
        1,
        purchase_order_count + 1,
    ):

        supplier_id = int(
            rng.choice(
                available_supplier_ids
            )
        )

        supplier = supplier_lookup.loc[
            supplier_id
        ]

        supplier_tier = (
            supplier["SupplierTier"]
        )

        standard_lead_time = int(
            supplier[
                "StandardLeadTimeDays"
            ]
        )

        warehouse_id = int(
            rng.choice(
                warehouse_ids
            )
        )

        # Procurement history starts slightly before
        # sales history to allow opening inventory.
        start = date(2021, 7, 1)
        end = date(2025, 11, 30)

        order_date = (
            start
            + timedelta(
                days=rng.randint(
                    0,
                    (end - start).days,
                )
            )
        )

        expected_delivery_date = (
            order_date
            + timedelta(
                days=standard_lead_time
            )
        )

        purchase_order_number = (
            f"PO-{po_id:08d}"
        )

        # -----------------------------------------------------
        # Products available from selected supplier
        # -----------------------------------------------------

        supplier_products = (
            product_suppliers[
                product_suppliers[
                    "SupplierID"
                ]
                == supplier_id
            ]
        )

        max_lines = min(
            8,
            len(supplier_products),
        )

        line_count = rng.randint(
            1,
            max_lines,
        )

        selected_lines = (
            supplier_products
            .sample(
                n=line_count,
                replace=False,
                random_state=rng.randint(
                    1,
                    1_000_000,
                ),
            )
        )

        po_item_ids = []

        # =====================================================
        # PURCHASE ORDER ITEMS
        # =====================================================

        for relationship in (
            selected_lines.itertuples(
                index=False
            )
        ):

            moq = int(
                relationship.MinimumOrderQuantity
            )

            quantity_multiplier = (
                rng.choices(
                    [1, 2, 3, 4, 5],
                    weights=[
                        0.24,
                        0.30,
                        0.23,
                        0.15,
                        0.08,
                    ],
                    k=1,
                )[0]
            )

            ordered_quantity = (
                moq
                * quantity_multiplier
            )

            cost_variation = (
                np_rng.normal(
                    loc=1.0,
                    scale=0.025,
                )
            )

            unit_purchase_cost = money(
                float(
                    relationship.CurrentUnitCost
                )
                * cost_variation
            )

            unit_purchase_cost = max(
                0.01,
                unit_purchase_cost,
            )

            ordered_amount = money(
                Decimal(
                    str(
                        ordered_quantity
                    )
                )
                *
                Decimal(
                    str(
                        unit_purchase_cost
                    )
                )
            )

            purchase_order_item_rows.append({
                "PurchaseOrderItemID":
                    purchase_order_item_id,

                "PurchaseOrderID":
                    po_id,

                "ProductID":
                    int(
                        relationship.ProductID
                    ),

                "OrderedQuantity":
                    ordered_quantity,

                "UnitPurchaseCost":
                    unit_purchase_cost,

                "OrderedAmount":
                    ordered_amount,
            })

            po_item_ids.append(
                purchase_order_item_id
            )

            # =================================================
            # GOODS RECEIPTS
            # =================================================

            performance = (
                SUPPLIER_PERFORMANCE[
                    supplier_tier
                ]
            )

            is_late = (
                rng.random()
                <
                performance[
                    "late_probability"
                ]
            )

            if is_late:

                delivery_shift = (
                    rng.randint(
                        1,
                        12,
                    )
                )

            else:

                delivery_shift = (
                    -rng.randint(
                        0,
                        min(
                            3,
                            standard_lead_time,
                        ),
                    )
                )

            first_receipt_date = (
                expected_delivery_date
                + timedelta(
                    days=delivery_shift
                )
            )

            # Never before PO date.
            if (
                first_receipt_date
                < order_date
            ):
                first_receipt_date = (
                    order_date
                )

            is_partial = (
                ordered_quantity >= 2
                and
                rng.random()
                <
                performance[
                    "partial_probability"
                ]
            )

            if is_partial:

                first_quantity = int(
                    round(
                        ordered_quantity
                        * rng.uniform(
                            0.45,
                            0.80,
                        )
                    )
                )

                first_quantity = max(
                    1,
                    min(
                        first_quantity,
                        ordered_quantity - 1,
                    ),
                )

                receipt_quantities = [
                    first_quantity,
                    (
                        ordered_quantity
                        - first_quantity
                    ),
                ]

            else:

                receipt_quantities = [
                    ordered_quantity
                ]

            for receipt_number, gross_received in enumerate(
                receipt_quantities
            ):

                receipt_date = (
                    first_receipt_date
                    + timedelta(
                        days=(
                            receipt_number
                            * rng.randint(
                                2,
                                7,
                            )
                        )
                    )
                )

                rejection_probability = (
                    performance[
                        "rejection_probability"
                    ]
                )

                if (
                    rng.random()
                    <
                    rejection_probability
                ):

                    max_rejected = max(
                        1,
                        int(
                            gross_received
                            * 0.08
                        ),
                    )

                    rejected_quantity = (
                        rng.randint(
                            1,
                            min(
                                gross_received,
                                max_rejected,
                            ),
                        )
                    )

                    rejection_reason = (
                        rng.choice(
                            [
                                "Damaged",
                                "Quality Failure",
                                "Packaging Damage",
                                "Specification Issue",
                            ]
                        )
                    )

                else:

                    rejected_quantity = 0
                    rejection_reason = None

                goods_receipt_rows.append({
                    "GoodsReceiptID":
                        goods_receipt_id,

                    "PurchaseOrderItemID":
                        purchase_order_item_id,

                    "ReceiptDate":
                        receipt_date,

                    "ReceivedQuantity":
                        gross_received,

                    "RejectedQuantity":
                        rejected_quantity,

                    "RejectionReason":
                        rejection_reason,
                })

                goods_receipt_id += 1

            purchase_order_item_id += 1

        # All generated POs receive their quantities
        # in this synthetic development dataset.
        po_status = "Received"

        purchase_order_rows.append({
            "PurchaseOrderID":
                po_id,

            "PurchaseOrderNumber":
                purchase_order_number,

            "SupplierID":
                supplier_id,

            "WarehouseID":
                warehouse_id,

            "OrderDate":
                order_date,

            "ExpectedDeliveryDate":
                expected_delivery_date,

            "PurchaseOrderStatus":
                po_status,
        })

    return (
        pd.DataFrame(
            purchase_order_rows
        ),
        pd.DataFrame(
            purchase_order_item_rows
        ),
        pd.DataFrame(
            goods_receipt_rows
        ),
    )