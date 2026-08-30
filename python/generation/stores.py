"""
ERG Synthetic Stores Generator
"""

import random
from datetime import date, timedelta

import pandas as pd


STORE_COUNTS = {
    1: 18,  # Abu Dhabi
    2: 22,  # Dubai
    3: 12,  # Sharjah
    4: 7,   # Ajman
    5: 5,   # Ras Al Khaimah
    6: 4,   # Fujairah
    7: 2,   # Umm Al Quwain
}


STORE_TYPE_WEIGHTS = {
    "Mall": 0.55,
    "High Street": 0.20,
    "Community": 0.25,
}


STORE_SIZE_RANGES = {
    "Mall": (900, 4500),
    "High Street": (500, 2500),
    "Community": (300, 1500),
}


def _random_date(
    rng: random.Random,
    start: date,
    end: date,
) -> date:

    days = (end - start).days

    return start + timedelta(
        days=rng.randint(0, days)
    )


def generate_stores(
    emirates: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)

    emirate_lookup = (
        emirates
        .set_index("EmirateID")["EmirateName"]
        .to_dict()
    )

    rows = []
    store_id = 1

    types = list(STORE_TYPE_WEIGHTS.keys())
    weights = list(STORE_TYPE_WEIGHTS.values())

    for emirate_id, store_count in STORE_COUNTS.items():

        if emirate_id not in emirate_lookup:
            raise ValueError(
                f"EmirateID {emirate_id} is missing."
            )

        emirate_name = emirate_lookup[emirate_id]

        for local_number in range(
            1,
            store_count + 1,
        ):

            store_type = rng.choices(
                types,
                weights=weights,
                k=1,
            )[0]

            min_size, max_size = (
                STORE_SIZE_RANGES[store_type]
            )

            size = round(
                rng.uniform(min_size, max_size),
                2,
            )

            opening_date = _random_date(
                rng,
                date(2010, 1, 1),
                date(2025, 6, 30),
            )

            store_name = (
                f"ERG {emirate_name} "
                f"Store {local_number:02d}"
            )

            rows.append({
                "StoreID": store_id,
                "StoreName": store_name,
                "EmirateID": emirate_id,
                "StoreType": store_type,
                "OpeningDate": opening_date,
                "StoreSizeSqM": size,
                "IsActive": True,
            })

            store_id += 1

    return pd.DataFrame(rows)