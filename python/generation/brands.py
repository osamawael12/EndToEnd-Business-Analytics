"""
ERG Synthetic Brand Generator
"""

import random

import pandas as pd


BRAND_PREFIXES = [
    "Nova",
    "Vertex",
    "Prime",
    "Urban",
    "Apex",
    "Royal",
    "Vista",
    "Luma",
    "Nexa",
    "Orion",
    "Viva",
    "Elite",
    "Ever",
    "Metro",
    "Zen",
    "Aura",
    "Core",
    "Pulse",
    "Bright",
    "Sky",
    "Golden",
    "Pure",
    "Max",
    "Neo",
    "Eco",
]

BRAND_SUFFIXES = [
    "Living",
    "Tech",
    "Style",
    "Home",
    "Care",
    "Fit",
    "Works",
    "Life",
    "Plus",
    "Pro",
    "One",
    "Lab",
]


def generate_brands(
    count: int = 200,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)

    possible_names = [
        f"{prefix} {suffix}"
        for prefix in BRAND_PREFIXES
        for suffix in BRAND_SUFFIXES
    ]

    if count > len(possible_names):
        raise ValueError(
            f"Requested {count} brands but only "
            f"{len(possible_names)} unique names are available."
        )

    selected_names = rng.sample(
        possible_names,
        count,
    )

    # Brand tiers are deliberately not equally distributed.
    tiers = rng.choices(
        population=[
            "Value",
            "Mid-Market",
            "Premium",
        ],
        weights=[
            0.30,
            0.50,
            0.20,
        ],
        k=count,
    )

    rows = []

    for brand_id, (brand_name, tier) in enumerate(
        zip(selected_names, tiers),
        start=1,
    ):

        rows.append({
            "BrandID": brand_id,
            "BrandName": brand_name,
            "BrandTier": tier,
            "IsActive": True,
        })

    return pd.DataFrame(rows)