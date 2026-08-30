"""
ERG Synthetic Suppliers & Product-Supplier Relationships
"""

import random

import numpy as np
import pandas as pd


COUNTRIES = [
    "UAE",
    "China",
    "India",
    "Turkey",
    "Germany",
    "Italy",
    "United Kingdom",
    "United States",
    "South Korea",
    "Japan",
]

SUPPLIER_PREFIXES = [
    "Gulf",
    "Emirates",
    "Atlas",
    "Global",
    "Prime",
    "Nexus",
    "Vertex",
    "Falcon",
    "Horizon",
    "Summit",
    "Royal",
    "Metro",
    "Eastern",
    "Pacific",
    "United",
]

SUPPLIER_SUFFIXES = [
    "Trading",
    "Distribution",
    "Supply",
    "Wholesale",
    "Commercial",
    "Imports",
]


def generate_suppliers(
    count: int = 40,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)

    names = [
        f"{prefix} {suffix}"
        for prefix in SUPPLIER_PREFIXES
        for suffix in SUPPLIER_SUFFIXES
    ]

    if count > len(names):
        raise ValueError(
            "Requested supplier count exceeds unique names."
        )

    selected_names = rng.sample(names, count)

    # Controlled tier distribution
    strategic_count = round(count * 0.20)
    preferred_count = round(count * 0.35)
    standard_count = (
        count
        - strategic_count
        - preferred_count
    )

    tiers = (
        ["Strategic"] * strategic_count
        + ["Preferred"] * preferred_count
        + ["Standard"] * standard_count
    )

    rng.shuffle(tiers)

    rows = []

    for supplier_id in range(1, count + 1):

        tier = tiers[supplier_id - 1]

        # Better-tier suppliers generally have lower lead times.
        if tier == "Strategic":
            lead_time = rng.randint(3, 10)

        elif tier == "Preferred":
            lead_time = rng.randint(7, 18)

        else:
            lead_time = rng.randint(12, 35)

        country = rng.choices(
            population=COUNTRIES,
            weights=[
                18,  # UAE
                20,  # China
                15,  # India
                9,
                7,
                6,
                6,
                6,
                7,
                6,
            ],
            k=1,
        )[0]

        rows.append({
            "SupplierID": supplier_id,
            "SupplierName": selected_names[
                supplier_id - 1
            ],
            "SupplierCountry": country,
            "SupplierTier": tier,
            "StandardLeadTimeDays": lead_time,
            "IsActive": True,
        })

    return pd.DataFrame(rows)


def generate_product_suppliers(
    products: pd.DataFrame,
    suppliers: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    supplier_ids = suppliers[
        "SupplierID"
    ].tolist()

    supplier_tiers = (
        suppliers
        .set_index("SupplierID")["SupplierTier"]
        .to_dict()
    )

    rows = []

    product_supplier_id = 1

    for product in products.itertuples(
        index=False
    ):

        # Most products have one supplier.
        # Some have two or three.
        supplier_count = rng.choices(
            population=[1, 2, 3],
            weights=[0.55, 0.35, 0.10],
            k=1,
        )[0]

        selected_suppliers = rng.sample(
            supplier_ids,
            supplier_count,
        )

        # Prefer stronger suppliers as primary where available.
        tier_priority = {
            "Strategic": 1,
            "Preferred": 2,
            "Standard": 3,
        }

        primary_supplier = min(
            selected_suppliers,
            key=lambda supplier_id: (
                tier_priority[
                    supplier_tiers[supplier_id]
                ],
                rng.random(),
            ),
        )

        for supplier_id in selected_suppliers:

            is_primary = (
                supplier_id == primary_supplier
            )

            # Supplier-level cost variation around
            # product standard cost.
            cost_factor = np_rng.normal(
                loc=1.0,
                scale=0.06,
            )

            # Primary suppliers normally receive
            # slightly better commercial pricing.
            if is_primary:
                cost_factor *= 0.97

            current_unit_cost = (
                product.StandardUnitCost
                * cost_factor
            )

            current_unit_cost = max(
                current_unit_cost,
                product.StandardUnitCost * 0.75,
            )

            current_unit_cost = min(
                current_unit_cost,
                product.ListPrice * 0.98,
            )

            current_unit_cost = round(
                current_unit_cost,
                2,
            )

            # MOQ partially depends on product value.
            if product.ListPrice >= 5000:
                moq = rng.choice(
                    [2, 5, 10]
                )

            elif product.ListPrice >= 1000:
                moq = rng.choice(
                    [5, 10, 20]
                )

            elif product.ListPrice >= 200:
                moq = rng.choice(
                    [10, 20, 50]
                )

            else:
                moq = rng.choice(
                    [20, 50, 100, 200]
                )

            rows.append({
                "ProductSupplierID":
                    product_supplier_id,

                "ProductID":
                    product.ProductID,

                "SupplierID":
                    supplier_id,

                "SupplierProductCode":
                    (
                        f"SUP{supplier_id:03d}"
                        f"-P{product.ProductID:06d}"
                    ),

                "CurrentUnitCost":
                    current_unit_cost,

                "IsPrimarySupplier":
                    is_primary,

                "MinimumOrderQuantity":
                    moq,
            })

            product_supplier_id += 1

    return pd.DataFrame(rows)