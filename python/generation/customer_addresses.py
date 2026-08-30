"""
ERG Synthetic Customer Addresses Generator
"""

import random

import pandas as pd


AREAS_BY_EMIRATE = {
    1: [
        "Al Reem Island",
        "Khalifa City",
        "Al Khalidiyah",
        "Mohammed Bin Zayed City",
        "Al Mushrif",
        "Yas Island",
    ],

    2: [
        "Dubai Marina",
        "Jumeirah",
        "Business Bay",
        "Downtown Dubai",
        "Deira",
        "Al Barsha",
        "Dubai Silicon Oasis",
        "JVC",
    ],

    3: [
        "Al Nahda",
        "Al Majaz",
        "Al Khan",
        "Muwaileh",
        "Al Taawun",
    ],

    4: [
        "Al Nuaimiya",
        "Al Rashidiya",
        "Al Jurf",
        "Al Mowaihat",
    ],

    5: [
        "Al Nakheel",
        "Al Hamra",
        "Mina Al Arab",
        "Khuzam",
    ],

    6: [
        "Fujairah City",
        "Al Faseel",
        "Sakamkam",
        "Madhab",
    ],

    7: [
        "Al Salamah",
        "Al Rass",
        "Al Rawda",
        "Al Dar Al Baida",
    ],
}


def generate_customer_addresses(
    customers: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    if "_HomeEmirateID" not in customers.columns:
        raise ValueError(
            "Customers DataFrame must contain "
            "_HomeEmirateID."
        )

    rng = random.Random(seed)

    rows = []

    address_id = 1

    valid_emirates = list(
        AREAS_BY_EMIRATE.keys()
    )

    for _, customer in customers.iterrows():

        customer_id = int(
            customer["CustomerID"]
        )

        home_emirate = int(
            customer["_HomeEmirateID"]
        )

        if home_emirate not in valid_emirates:
            raise ValueError(
                f"Invalid EmirateID: "
                f"{home_emirate}"
            )

        # 5% no saved address
        # 80% one address
        # 15% two addresses
        address_count = rng.choices(
            population=[
                0,
                1,
                2,
            ],
            weights=[
                0.05,
                0.80,
                0.15,
            ],
            k=1,
        )[0]

        if address_count == 0:
            continue

        for position in range(
            address_count
        ):

            # Main address is always in
            # customer's home emirate.
            if position == 0:

                emirate_id = (
                    home_emirate
                )

                address_type = "Home"

                is_default = True

            else:

                # Second address usually remains
                # in the home emirate.
                if rng.random() < 0.85:

                    emirate_id = (
                        home_emirate
                    )

                else:

                    alternative_emirates = [
                        emirate
                        for emirate
                        in valid_emirates
                        if emirate
                        != home_emirate
                    ]

                    emirate_id = rng.choice(
                        alternative_emirates
                    )

                address_type = rng.choice(
                    [
                        "Home",
                        "Work",
                    ]
                )

                is_default = False

            city_area = rng.choice(
                AREAS_BY_EMIRATE[
                    emirate_id
                ]
            )

            rows.append(
                {
                    "AddressID":
                        address_id,

                    "CustomerID":
                        customer_id,

                    "EmirateID":
                        emirate_id,

                    "CityArea":
                        city_area,

                    "AddressType":
                        address_type,

                    "IsDefault":
                        is_default,
                }
            )

            address_id += 1

    addresses = pd.DataFrame(
        rows
    )

    return addresses