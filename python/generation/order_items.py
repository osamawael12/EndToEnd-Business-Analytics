"""
ERG Synthetic Order Items Generator
"""

import random
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd


def money(value) -> float:
    """
    Round monetary values to 2 decimals using
    commercial ROUND_HALF_UP.
    """
    return float(
        Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )


def generate_order_items(
    orders: pd.DataFrame,
    products: pd.DataFrame,
    subcategories: pd.DataFrame,
    categories: pd.DataFrame,
    departments: pd.DataFrame,
    promotions: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    # =========================================================
    # PRODUCT HIERARCHY
    # =========================================================

    product_info = (
        products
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

    if product_info[
        "DepartmentName"
    ].isna().any():

        raise ValueError(
            "Some products have unresolved hierarchy."
        )

    # =========================================================
    # DATE NORMALIZATION
    # =========================================================

    product_info[
        "LaunchDate"
    ] = pd.to_datetime(
        product_info[
            "LaunchDate"
        ]
    ).dt.date

    product_info[
        "DiscontinuedDate"
    ] = pd.to_datetime(
        product_info[
            "DiscontinuedDate"
        ],
        errors="coerce",
    ).dt.date

    product_lookup = (
        product_info
        .set_index("ProductID")
    )

    product_ids = (
        product_info[
            "ProductID"
        ].tolist()
    )

    # =========================================================
    # PRODUCT DEMAND WEIGHTS
    # =========================================================

    demand_weights = (
        np_rng.lognormal(
            mean=0,
            sigma=0.8,
            size=len(product_ids),
        )
    )

    demand_weights = (
        demand_weights
        / demand_weights.sum()
    )

    product_weight_map = dict(
        zip(
            product_ids,
            demand_weights,
        )
    )

    # =========================================================
    # PROMOTIONS
    # =========================================================

    promotions = (
        promotions.copy()
    )

    promotions[
        "StartDate"
    ] = pd.to_datetime(
        promotions[
            "StartDate"
        ]
    ).dt.date

    promotions[
        "EndDate"
    ] = pd.to_datetime(
        promotions[
            "EndDate"
        ]
    ).dt.date

    # =========================================================
    # OUTPUT
    # =========================================================

    rows = []

    order_item_id = 1

    # =========================================================
    # ORDERS
    # =========================================================

    for order in orders.itertuples(
        index=False
    ):

        # Cancelled orders have no sales lines
        # in the current project model.
        if (
            order.OrderStatus
            == "Cancelled"
        ):
            continue

        order_date = (
            pd.Timestamp(
                order.OrderDateTime
            ).date()
        )

        # =====================================================
        # BASKET SIZE
        # =====================================================

        basket_size = (
            rng.choices(
                population=[
                    1,
                    2,
                    3,
                    4,
                    5,
                    6,
                    7,
                ],
                weights=[
                    0.36,
                    0.29,
                    0.17,
                    0.09,
                    0.05,
                    0.025,
                    0.015,
                ],
                k=1,
            )[0]
        )

        # =====================================================
        # ELIGIBLE PRODUCTS
        # =====================================================

        eligible = (
            product_info[
                (
                    product_info[
                        "LaunchDate"
                    ]
                    <= order_date
                )
                &
                (
                    product_info[
                        "DiscontinuedDate"
                    ].isna()
                    |
                    (
                        product_info[
                            "DiscontinuedDate"
                        ]
                        >= order_date
                    )
                )
            ]
        )

        if eligible.empty:
            raise RuntimeError(
                f"No eligible products "
                f"for OrderID "
                f"{order.OrderID}"
            )

        eligible_ids = (
            eligible[
                "ProductID"
            ].tolist()
        )

        eligible_weights = (
            np.array(
                [
                    product_weight_map[
                        product_id
                    ]
                    for product_id
                    in eligible_ids
                ],
                dtype=float,
            )
        )

        eligible_weights /= (
            eligible_weights.sum()
        )

        actual_basket_size = min(
            basket_size,
            len(eligible_ids),
        )

        selected_products = (
            np_rng.choice(
                eligible_ids,
                size=actual_basket_size,
                replace=False,
                p=eligible_weights,
            )
        )

        # =====================================================
        # ACTIVE PROMOTIONS
        # =====================================================

        active_promotions = (
            promotions[
                (
                    promotions[
                        "StartDate"
                    ]
                    <= order_date
                )
                &
                (
                    promotions[
                        "EndDate"
                    ]
                    >= order_date
                )
            ]
        )

        # =====================================================
        # ORDER ITEMS
        # =====================================================

        for product_id in (
            selected_products
        ):

            product_id = int(
                product_id
            )

            product = (
                product_lookup.loc[
                    product_id
                ]
            )

            department = (
                product[
                    "DepartmentName"
                ]
            )

            # =================================================
            # QUANTITY
            # =================================================

            if (
                department
                == "Grocery & Essentials"
            ):

                quantity = (
                    rng.choices(
                        population=[
                            1,
                            2,
                            3,
                            4,
                            5,
                            6,
                        ],
                        weights=[
                            0.25,
                            0.28,
                            0.20,
                            0.13,
                            0.09,
                            0.05,
                        ],
                        k=1,
                    )[0]
                )

            else:

                quantity = (
                    rng.choices(
                        population=[
                            1,
                            2,
                            3,
                            4,
                        ],
                        weights=[
                            0.75,
                            0.18,
                            0.055,
                            0.015,
                        ],
                        k=1,
                    )[0]
                )

            # =================================================
            # HISTORICAL LIST PRICE
            # =================================================

            base_price = float(
                product[
                    "ListPrice"
                ]
            )

            price_factor = (
                np_rng.normal(
                    loc=1.0,
                    scale=0.035,
                )
            )

            unit_list_price = (
                base_price
                * price_factor
            )

            minimum_price = (
                base_price
                * 0.85
            )

            maximum_price = (
                base_price
                * 1.15
            )

            unit_list_price = max(
                minimum_price,
                unit_list_price,
            )

            unit_list_price = min(
                maximum_price,
                unit_list_price,
            )

            unit_list_price = money(
                unit_list_price
            )

            # =================================================
            # PROMOTION / DISCOUNT
            # =================================================

            promotion_id = None

            discount_rate = 0.0

            use_promotion = (
                not active_promotions.empty
                and
                rng.random() < 0.22
            )

            if use_promotion:

                promotion = (
                    active_promotions
                    .sample(
                        n=1,
                        random_state=(
                            rng.randint(
                                1,
                                1_000_000,
                            )
                        ),
                    )
                    .iloc[0]
                )

                promotion_id = int(
                    promotion[
                        "PromotionID"
                    ]
                )

                discount_rate = float(
                    promotion[
                        "DiscountValue"
                    ]
                )

            else:

                discount_rate = (
                    rng.choices(
                        population=[
                            0.00,
                            0.05,
                            0.10,
                            0.15,
                            0.20,
                            0.25,
                            0.30,
                        ],
                        weights=[
                            0.52,
                            0.14,
                            0.13,
                            0.09,
                            0.06,
                            0.04,
                            0.02,
                        ],
                        k=1,
                    )[0]
                )

            discount_rate = min(
                max(
                    float(
                        discount_rate
                    ),
                    0.0,
                ),
                0.40,
            )

            # SQL column:
            # DECIMAL(9,4)
            discount_rate = float(
                Decimal(
                    str(
                        discount_rate
                    )
                ).quantize(
                    Decimal(
                        "0.0001"
                    ),
                    rounding=ROUND_HALF_UP,
                )
            )

            # =================================================
            # HISTORICAL UNIT COST
            # =================================================

            base_cost = float(
                product[
                    "StandardUnitCost"
                ]
            )

            cost_factor = (
                np_rng.normal(
                    loc=1.0,
                    scale=0.025,
                )
            )

            unit_cost = (
                base_cost
                * cost_factor
            )

            unit_cost = max(
                0,
                unit_cost,
            )

            unit_cost = money(
                unit_cost
            )

            # =================================================
            # FINANCIAL CALCULATIONS
            # =================================================

            quantity_decimal = (
                Decimal(
                    str(quantity)
                )
            )

            price_decimal = (
                Decimal(
                    str(
                        unit_list_price
                    )
                )
            )

            discount_decimal = (
                Decimal(
                    str(
                        discount_rate
                    )
                )
            )

            cost_decimal = (
                Decimal(
                    str(
                        unit_cost
                    )
                )
            )

            gross_sales = money(
                quantity_decimal
                * price_decimal
            )

            discount_amount = money(
                Decimal(
                    str(
                        gross_sales
                    )
                )
                * discount_decimal
            )

            net_sales = money(
                Decimal(
                    str(
                        gross_sales
                    )
                )
                -
                Decimal(
                    str(
                        discount_amount
                    )
                )
            )

            unit_selling_price = (
                money(
                    Decimal(
                        str(
                            net_sales
                        )
                    )
                    /
                    quantity_decimal
                )
            )

            cogs = money(
                quantity_decimal
                * cost_decimal
            )

            gross_profit = money(
                Decimal(
                    str(
                        net_sales
                    )
                )
                -
                Decimal(
                    str(
                        cogs
                    )
                )
            )

            # =================================================
            # ROW
            # =================================================

            rows.append(
                {
                    "OrderItemID":
                        order_item_id,

                    "OrderID":
                        int(
                            order.OrderID
                        ),

                    "ProductID":
                        product_id,

                    "PromotionID":
                        promotion_id,

                    "Quantity":
                        int(
                            quantity
                        ),

                    "UnitListPrice":
                        unit_list_price,

                    "DiscountRate":
                        discount_rate,

                    "DiscountAmount":
                        discount_amount,

                    "UnitSellingPrice":
                        unit_selling_price,

                    "UnitCost":
                        unit_cost,

                    "GrossSalesAmount":
                        gross_sales,

                    "NetSalesAmount":
                        net_sales,

                    "COGSAmount":
                        cogs,

                    "GrossProfitAmount":
                        gross_profit,
                }
            )

            order_item_id += 1

    # =========================================================
    # DATAFRAME
    # =========================================================

    order_items = pd.DataFrame(
        rows
    )

    if order_items.empty:

        raise RuntimeError(
            "OrderItems generation "
            "produced no records."
        )

    # =========================================================
    # BASIC GENERATOR VALIDATION
    # =========================================================

    if not order_items[
        "OrderItemID"
    ].is_unique:

        raise ValueError(
            "Duplicate OrderItemID."
        )

    if (
        order_items[
            "Quantity"
        ] <= 0
    ).any():

        raise ValueError(
            "Invalid quantity detected."
        )

    invalid_discount = (
        (
            order_items[
                "DiscountRate"
            ] < 0
        )
        |
        (
            order_items[
                "DiscountRate"
            ] > 1
        )
    )

    if invalid_discount.any():

        raise ValueError(
            "Invalid DiscountRate detected."
        )

    return order_items