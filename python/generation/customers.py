"""
ERG Synthetic Customer Generator
"""

import random
from datetime import date, timedelta

import numpy as np
import pandas as pd
from faker import Faker


EMIRATE_WEIGHTS = {
    1: 0.27,  # Abu Dhabi
    2: 0.38,  # Dubai
    3: 0.16,  # Sharjah
    4: 0.07,  # Ajman
    5: 0.05,  # Ras Al Khaimah
    6: 0.04,  # Fujairah
    7: 0.03,  # Umm Al Quwain
}


ACQUISITION_CHANNELS = [
    "Organic Search",
    "Paid Search",
    "Social Media",
    "Referral",
    "In-Store",
    "Email",
    "Affiliate",
]


ACQUISITION_WEIGHTS = [
    0.22,
    0.18,
    0.18,
    0.14,
    0.17,
    0.06,
    0.05,
]


NATIONALITY_GROUPS = [
    "UAE",
    "GCC",
    "Arab Expat",
    "South Asian",
    "Southeast Asian",
    "Western",
    "Other",
]


NATIONALITY_WEIGHTS = [
    0.18,
    0.08,
    0.17,
    0.32,
    0.08,
    0.10,
    0.07,
]


def _random_date(
    rng: random.Random,
    start: date,
    end: date,
) -> date:

    days = (end - start).days

    return start + timedelta(
        days=rng.randint(0, days)
    )


def generate_customers(
    count: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:

    if count <= 0:
        raise ValueError(
            "Customer count must be greater than zero."
        )

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    faker = Faker("en_US")
    Faker.seed(seed)

    emirate_ids = list(
        EMIRATE_WEIGHTS.keys()
    )

    emirate_weights = list(
        EMIRATE_WEIGHTS.values()
    )

    rows = []

    for customer_id in range(
        1,
        count + 1,
    ):

        # -----------------------------------------------------
        # Gender
        # -----------------------------------------------------

        gender = rng.choices(
            population=[
                "Male",
                "Female",
                None,
            ],
            weights=[
                0.49,
                0.49,
                0.02,
            ],
            k=1,
        )[0]

        if gender == "Male":
            first_name = faker.first_name_male()

        elif gender == "Female":
            first_name = faker.first_name_female()

        else:
            first_name = faker.first_name()

        last_name = faker.last_name()

        # -----------------------------------------------------
        # Age
        # -----------------------------------------------------

        # Right around working-age retail population,
        # while keeping a wider adult range.
        age = int(
            np.clip(
                np_rng.normal(
                    loc=35,
                    scale=11,
                ),
                18,
                75,
            )
        )

        birth_reference = date(
            2025,
            12,
            31,
        )

        date_of_birth = (
            birth_reference
            - timedelta(
                days=age * 365
                + rng.randint(0, 364)
            )
        )

        # Small controlled missingness
        if rng.random() < 0.03:
            date_of_birth = None

        # -----------------------------------------------------
        # Geography
        # -----------------------------------------------------

        home_emirate_id = rng.choices(
            population=emirate_ids,
            weights=emirate_weights,
            k=1,
        )[0]

        # -----------------------------------------------------
        # Join Date
        # -----------------------------------------------------

        # Allow customers to exist before transaction history.
        join_date = _random_date(
            rng,
            date(2019, 1, 1),
            date(2025, 9, 30),
        )

        # -----------------------------------------------------
        # Acquisition
        # -----------------------------------------------------

        acquisition_channel = rng.choices(
            population=ACQUISITION_CHANNELS,
            weights=ACQUISITION_WEIGHTS,
            k=1,
        )[0]

        # -----------------------------------------------------
        # Nationality Group
        # -----------------------------------------------------

        nationality_group = rng.choices(
            population=NATIONALITY_GROUPS,
            weights=NATIONALITY_WEIGHTS,
            k=1,
        )[0]

        # Small controlled missingness
        if rng.random() < 0.015:
            nationality_group = None

        # -----------------------------------------------------
        # Preferred Language
        # -----------------------------------------------------

        if nationality_group in [
            "UAE",
            "GCC",
            "Arab Expat",
        ]:

            preferred_language = rng.choices(
                ["Arabic", "English"],
                weights=[0.62, 0.38],
                k=1,
            )[0]

        else:

            preferred_language = rng.choices(
                ["English", "Arabic"],
                weights=[0.93, 0.07],
                k=1,
            )[0]

        # -----------------------------------------------------
        # Loyalty Membership
        # -----------------------------------------------------

        loyalty_probability = 0.42

        # In-store acquisition customers are somewhat
        # more likely to join the loyalty program.
        if acquisition_channel == "In-Store":
            loyalty_probability += 0.08

        is_loyalty_member = (
            rng.random()
            < loyalty_probability
        )

        loyalty_join_date = None

        if is_loyalty_member:

            loyalty_join_date = _random_date(
                rng,
                join_date,
                date(2025, 12, 31),
            )

        # -----------------------------------------------------
        # Customer active master status
        # -----------------------------------------------------

        # Master-data status is NOT the ML churn target.
        # Most customers remain active records.
        is_active = (
            rng.random() >= 0.02
        )

        customer_number = (
            f"CUST-{customer_id:07d}"
        )

        rows.append({
            "CustomerID":
                customer_id,

            "CustomerNumber":
                customer_number,

            "FirstName":
                first_name,

            "LastName":
                last_name,

            "Gender":
                gender,

            "DateOfBirth":
                date_of_birth,

            "NationalityGroup":
                nationality_group,

            "JoinDate":
                join_date,

            "AcquisitionChannel":
                acquisition_channel,

            "PreferredLanguage":
                preferred_language,

            "IsLoyaltyMember":
                is_loyalty_member,

            "LoyaltyJoinDate":
                loyalty_join_date,

            "IsActive":
                is_active,

            # Temporary generation-only attribute.
            # DO NOT load this column into dbo.Customers.
            "_HomeEmirateID":
                home_emirate_id,
        })

    return pd.DataFrame(rows)