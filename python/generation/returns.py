"""
ERG Synthetic Returns Generator
"""

import random
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd


DEPARTMENT_RETURN_RATE = {
    "Electronics": 0.055,
    "Fashion": 0.135,
    "Beauty & Personal Care": 0.045,
    "Home & Kitchen": 0.050,
    "Sports & Fitness": 0.060,
    "Toys & Kids": 0.055,
    "Grocery & Essentials": 0.012,
}


RETURN_REASON_WEIGHTS = {
    "Electronics": {
        "Defective": 0.35,
        "Wrong Item": 0.10,
        "Changed Mind": 0.18,
        "Size/Fit": 0.00,
        "Damaged": 0.17,
        "Not as Expected": 0.20,
    },

    "Fashion": {
        "Defective": 0.05,
        "Wrong Item": 0.07,
        "Changed Mind": 0.20,
        "Size/Fit": 0.42,
        "Damaged": 0.06,
        "Not as Expected": 0.20,
    },

    "Beauty & Personal Care": {
        "Defective": 0.10,
        "Wrong Item": 0.10,
        "Changed Mind": 0.22,
        "Size/Fit": 0.00,
        "Damaged": 0.13,
        "Not as Expected": 0.45,
    },

    "Home & Kitchen": {
        "Defective": 0.18,
        "Wrong Item": 0.10,
        "Changed Mind": 0.25,
        "Size/Fit": 0.00,
        "Damaged": 0.22,
        "Not as Expected": 0.25,
    },

    "Sports & Fitness": {
        "Defective": 0.10,
        "Wrong Item": 0.08,
        "Changed Mind": 0.20,
        "Size/Fit": 0.22,
        "Damaged": 0.10,
        "Not as Expected": 0.30,
    },

    "Toys & Kids": {
        "Defective": 0.18,
        "Wrong Item": 0.10,
        "Changed Mind": 0.25,
        "Size/Fit": 0.05,
        "Damaged": 0.17,
        "Not as Expected": 0.25,
    },

    "Grocery & Essentials": {
        "Defective": 0.10,
        "Wrong Item": 0.20,
        "Changed Mind": 0.15,
        "Size/Fit": 0.00,
        "Damaged": 0.25,
        "Not as Expected": 0.30,
    },
}


def money(value) -> float:

    return float(
        Decimal(
            str(value)
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )


def choose_return_reason(
    department: str,
    rng: random.Random,
) -> str:

    configuration = (
        RETURN_REASON_WEIGHTS[
            department
        ]
    )

    reasons = list(
        configuration.keys()
    )

    weights = list(
        configuration.values()
    )

    return rng.choices(
        reasons,
        weights=weights,
        k=1,
    )[0]


def generate_returns(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    subcategories: pd.DataFrame,
    categories: pd.DataFrame,
    departments: pd.DataFrame,
    shipments: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    # =========================================================
    # PRODUCT → DEPARTMENT
    # =========================================================

    product_hierarchy = (
        products[
            [
                "ProductID",
                "SubcategoryID",
            ]
        ]
        .merge(
            subcategories[
                [
                    "SubcategoryID",
                    "CategoryID",
                ]
            ],
            on="SubcategoryID",
            how="left",
            validate="many_to_one",
        )
        .merge(
            categories[
                [
                    "CategoryID",
                    "DepartmentID",
                ]
            ],
            on="CategoryID",
            how="left",
            validate="many_to_one",
        )
        .merge(
            departments[
                [
                    "DepartmentID",
                    "DepartmentName",
                ]
            ],
            on="DepartmentID",
            how="left",
            validate="many_to_one",
        )
    )

    department_map = dict(
        zip(
            product_hierarchy[
                "ProductID"
            ],
            product_hierarchy[
                "DepartmentName"
            ],
        )
    )

    # =========================================================
    # ORDER LOOKUPS
    # =========================================================

    order_lookup = (
        orders
        .set_index(
            "OrderID"
        )
    )

    # =========================================================
    # SHIPMENT / DELIVERY LOOKUPS
    # =========================================================

    shipment_info = (
        shipments.copy()
    )

    if not shipment_info.empty:

        shipment_info[
            "DeliveredDateTime"
        ] = pd.to_datetime(
            shipment_info[
                "DeliveredDateTime"
            ]
        )

        shipment_info[
            "IsDelayed"
        ] = (
            shipment_info[
                "ShipmentStatus"
            ]
            == "Delayed"
        )

        shipment_summary = (
            shipment_info
            .groupby(
                "OrderID"
            )
            .agg(
                LastDelivery=(
                    "DeliveredDateTime",
                    "max",
                ),
                HasDelay=(
                    "IsDelayed",
                    "max",
                ),
            )
        )

        delivery_map = (
            shipment_summary[
                "LastDelivery"
            ].to_dict()
        )

        delay_map = (
            shipment_summary[
                "HasDelay"
            ].to_dict()
        )

    else:

        delivery_map = {}
        delay_map = {}

    # =========================================================
    # PRODUCT QUALITY PROPENSITY
    # =========================================================

    # Small product-level risk differences.
    quality_factor = {
        int(product_id): float(
            np_rng.lognormal(
                mean=0,
                sigma=0.20,
            )
        )
        for product_id in products[
            "ProductID"
        ]
    }

    # Avoid extreme probabilities.
    quality_factor = {
        product_id: min(
            max(
                factor,
                0.65,
            ),
            1.55,
        )
        for product_id, factor
        in quality_factor.items()
    }

    # =========================================================
    # GENERATE
    # =========================================================

    rows = []
    return_id = 1

    for item in order_items.itertuples(
        index=False
    ):

        order = order_lookup.loc[
            item.OrderID
        ]

        department = department_map[
            item.ProductID
        ]

        base_probability = (
            DEPARTMENT_RETURN_RATE[
                department
            ]
        )

        return_probability = (
            base_probability
            * quality_factor[
                item.ProductID
            ]
        )

        # -----------------------------------------------------
        # Channel effect
        # -----------------------------------------------------

        if order["ChannelID"] == 2:

            return_probability *= 1.35

        # -----------------------------------------------------
        # Discount effect
        # -----------------------------------------------------

        if item.DiscountRate >= 0.25:

            return_probability *= 1.15

        # -----------------------------------------------------
        # Delivery delay effect
        # -----------------------------------------------------

        has_delay = bool(
            delay_map.get(
                item.OrderID,
                False,
            )
        )

        if has_delay:

            return_probability *= 1.30

        return_probability = min(
            return_probability,
            0.35,
        )

        # -----------------------------------------------------
        # Does return happen?
        # -----------------------------------------------------

        if (
            rng.random()
            >= return_probability
        ):
            continue

        # =====================================================
        # RETURN QUANTITY
        # =====================================================

        if item.Quantity == 1:

            return_quantity = 1

        else:

            # Usually partial return.
            return_quantity = rng.choices(
                population=list(
                    range(
                        1,
                        item.Quantity + 1,
                    )
                ),
                weights=[
                    1 / quantity
                    for quantity in range(
                        1,
                        item.Quantity + 1,
                    )
                ],
                k=1,
            )[0]

        # =====================================================
        # RETURN REASON
        # =====================================================

        return_reason = (
            choose_return_reason(
                department,
                rng,
            )
        )

        # =====================================================
        # RETURN CONDITION
        # =====================================================

        if return_reason == "Defective":

            return_condition = (
                "Defective"
            )

        elif return_reason == "Damaged":

            return_condition = (
                "Damaged"
            )

        else:

            return_condition = (
                rng.choices(
                    [
                        "Resellable",
                        "Damaged",
                    ],
                    weights=[
                        0.90,
                        0.10,
                    ],
                    k=1,
                )[0]
            )

        # =====================================================
        # RETURN CHANNEL
        # =====================================================

        if order["ChannelID"] == 1:

            return_channel = "Store"

        else:

            return_channel = (
                rng.choices(
                    [
                        "Courier",
                        "Store",
                    ],
                    weights=[
                        0.78,
                        0.22,
                    ],
                    k=1,
                )[0]
            )

        # =====================================================
        # RETURN DATE
        # =====================================================

        order_datetime = pd.Timestamp(
            order[
                "OrderDateTime"
            ]
        )

        if (
            order["ChannelID"] == 2
            and
            item.OrderID
            in delivery_map
        ):

            base_date = pd.Timestamp(
                delivery_map[
                    item.OrderID
                ]
            )

        else:

            base_date = (
                order_datetime
            )

        return_date = (
            base_date.date()
            +
            timedelta(
                days=rng.randint(
                    1,
                    30,
                )
            )
        )

        # =====================================================
        # REFUND VALUE
        # =====================================================

        refund_amount = money(
            Decimal(
                str(
                    return_quantity
                )
            )
            *
            Decimal(
                str(
                    item.UnitSellingPrice
                )
            )
        )

        rows.append({
            "ReturnID":
                return_id,

            "OrderItemID":
                int(
                    item.OrderItemID
                ),

            "ReturnDate":
                return_date,

            "ReturnQuantity":
                int(
                    return_quantity
                ),

            "ReturnReason":
                return_reason,

            "ReturnChannel":
                return_channel,

            "RefundAmount":
                refund_amount,

            "ReturnCondition":
                return_condition,
        })

        return_id += 1

    returns = pd.DataFrame(
        rows
    )

    if returns.empty:

        raise RuntimeError(
            "Returns generation produced no records."
        )

    return returns