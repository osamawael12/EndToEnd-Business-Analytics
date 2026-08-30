"""
ERG Synthetic Product Generator
"""

import random
from datetime import date, timedelta

import numpy as np
import pandas as pd


# Price ranges by department.
# These are synthetic project assumptions, not UAE market statistics.
DEPARTMENT_PRICE_RANGES = {
    "Electronics": (50, 15000),
    "Fashion": (30, 2500),
    "Beauty & Personal Care": (15, 1000),
    "Home & Kitchen": (20, 8000),
    "Sports & Fitness": (30, 4000),
    "Toys & Kids": (15, 2000),
    "Grocery & Essentials": (5, 200),
}


# Target gross-margin ranges.
DEPARTMENT_MARGIN_RANGES = {
    "Electronics": (0.10, 0.28),
    "Fashion": (0.35, 0.60),
    "Beauty & Personal Care": (0.35, 0.65),
    "Home & Kitchen": (0.25, 0.50),
    "Sports & Fitness": (0.25, 0.50),
    "Toys & Kids": (0.25, 0.50),
    "Grocery & Essentials": (0.08, 0.25),
}


BRAND_PRICE_MULTIPLIER = {
    "Value": 0.75,
    "Mid-Market": 1.00,
    "Premium": 1.40,
}


PRODUCT_ADJECTIVES = [
    "Essential",
    "Classic",
    "Smart",
    "Modern",
    "Advanced",
    "Everyday",
    "Select",
    "Signature",
    "Compact",
    "Premium",
    "Active",
    "Urban",
]


def _random_date(
    rng: random.Random,
    start: date,
    end: date,
) -> date:

    number_of_days = (end - start).days

    return start + timedelta(
        days=rng.randint(0, number_of_days)
    )


def _generate_price(
    np_rng: np.random.Generator,
    minimum: float,
    maximum: float,
    multiplier: float,
) -> float:
    """
    Generate right-skewed price inside a department range.
    """

    # Beta distribution creates more products toward lower/mid prices
    # while still allowing expensive products.
    position = np_rng.beta(1.6, 4.0)

    base_price = minimum + position * (maximum - minimum)

    price = base_price * multiplier

    # Keep price inside sensible extended bounds
    price = max(minimum, price)
    price = min(maximum * 1.15, price)

    return round(price, 2)


def generate_products(
    subcategories: pd.DataFrame,
    categories: pd.DataFrame,
    departments: pd.DataFrame,
    brands: pd.DataFrame,
    count: int = 500,
    seed: int = 42,
) -> pd.DataFrame:

    if count <= 0:
        raise ValueError("Product count must be greater than zero.")

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    # ---------------------------------------------------------
    # Build hierarchy lookup
    # ---------------------------------------------------------

    hierarchy = (
        subcategories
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

    if hierarchy["DepartmentName"].isna().any():
        raise ValueError(
            "Product hierarchy contains unresolved departments."
        )

    brand_lookup = brands.set_index("BrandID")

    # ---------------------------------------------------------
    # Generation
    # ---------------------------------------------------------

    rows = []

    subcategory_ids = hierarchy["SubcategoryID"].tolist()

    brand_ids = brands["BrandID"].tolist()

    launch_start = date(2018, 1, 1)
    launch_end = date(2025, 9, 30)

    for product_id in range(1, count + 1):

        subcategory_id = rng.choice(subcategory_ids)

        hierarchy_row = hierarchy.loc[
            hierarchy["SubcategoryID"] == subcategory_id
        ].iloc[0]

        department_name = hierarchy_row["DepartmentName"]
        subcategory_name = hierarchy_row["SubcategoryName"]

        brand_id = rng.choice(brand_ids)

        brand_name = brand_lookup.loc[
            brand_id,
            "BrandName",
        ]

        brand_tier = brand_lookup.loc[
            brand_id,
            "BrandTier",
        ]

        # -----------------------------------------------------
        # Price
        # -----------------------------------------------------

        price_min, price_max = (
            DEPARTMENT_PRICE_RANGES[department_name]
        )

        list_price = _generate_price(
            np_rng=np_rng,
            minimum=price_min,
            maximum=price_max,
            multiplier=BRAND_PRICE_MULTIPLIER[brand_tier],
        )

        # -----------------------------------------------------
        # Cost derived from margin profile
        # -----------------------------------------------------

        margin_min, margin_max = (
            DEPARTMENT_MARGIN_RANGES[department_name]
        )

        margin = np_rng.uniform(
            margin_min,
            margin_max,
        )

        # Small tier effect:
        # premium products can support slightly better margin.
        if brand_tier == "Premium":
            margin += 0.025

        elif brand_tier == "Value":
            margin -= 0.015

        margin = float(
            np.clip(
                margin,
                0.05,
                0.75,
            )
        )

        standard_cost = list_price * (1 - margin)

        standard_cost = round(
            min(standard_cost, list_price),
            2,
        )

        # -----------------------------------------------------
        # Launch / lifecycle
        # -----------------------------------------------------

        launch_date = _random_date(
            rng,
            launch_start,
            launch_end,
        )

        # Around 6% of sufficiently old products are discontinued.
        discontinued_date = None
        is_active = True

        if (
            launch_date < date(2024, 1, 1)
            and rng.random() < 0.06
        ):
            earliest_discontinue = (
                launch_date + timedelta(days=180)
            )

            latest_discontinue = date(2025, 12, 31)

            if earliest_discontinue <= latest_discontinue:

                discontinued_date = _random_date(
                    rng,
                    earliest_discontinue,
                    latest_discontinue,
                )

                is_active = False

        # -----------------------------------------------------
        # Weight
        # -----------------------------------------------------

        weight_ranges = {
            "Electronics": (0.05, 20.0),
            "Fashion": (0.05, 3.0),
            "Beauty & Personal Care": (0.03, 2.5),
            "Home & Kitchen": (0.1, 40.0),
            "Sports & Fitness": (0.1, 30.0),
            "Toys & Kids": (0.05, 10.0),
            "Grocery & Essentials": (0.05, 8.0),
        }

        weight_min, weight_max = weight_ranges[
            department_name
        ]

        weight_kg = round(
            float(
                np_rng.uniform(
                    weight_min,
                    weight_max,
                )
            ),
            3,
        )

        # -----------------------------------------------------
        # Product identity
        # -----------------------------------------------------

        sku = f"ERG-{product_id:06d}"

        adjective = rng.choice(
            PRODUCT_ADJECTIVES
        )

        product_name = (
            f"{brand_name} "
            f"{adjective} "
            f"{subcategory_name} "
            f"{product_id:04d}"
        )

        rows.append(
            {
                "ProductID": product_id,
                "SKU": sku,
                "ProductName": product_name,
                "SubcategoryID": subcategory_id,
                "BrandID": brand_id,
                "StandardUnitCost": standard_cost,
                "ListPrice": list_price,
                "LaunchDate": launch_date,
                "DiscontinuedDate": discontinued_date,
                "WeightKg": weight_kg,
                "IsActive": is_active,
            }
        )

    products = pd.DataFrame(rows)

    return products