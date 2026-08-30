"""
ERG Synthetic Orders Generator
"""

import random
from datetime import date, datetime, time, timedelta

import numpy as np
import pandas as pd


YEAR_WEIGHTS = {
    2022: 0.20,
    2023: 0.23,
    2024: 0.26,
    2025: 0.31,
}

MONTH_WEIGHTS = {
    1: 0.075,
    2: 0.070,
    3: 0.080,
    4: 0.090,
    5: 0.075,
    6: 0.070,
    7: 0.070,
    8: 0.085,
    9: 0.080,
    10: 0.080,
    11: 0.120,
    12: 0.105,
}

ECOM_SHARE_BY_YEAR = {
    2022: 0.27,
    2023: 0.32,
    2024: 0.37,
    2025: 0.43,
}


def _build_date_pool(calendar: pd.DataFrame):
    """Build weighted eligible transaction dates."""

    cal = calendar.copy()

    cal["Date"] = pd.to_datetime(cal["Date"])

    weights = []

    for row in cal.itertuples(index=False):

        weight = (
            YEAR_WEIGHTS[row.Year]
            * MONTH_WEIGHTS[row.MonthNumber]
        )

        # Retail-season demand effects
        if row.RetailSeason == "Ramadan":
            weight *= 1.15

        elif row.RetailSeason == "Eid Al Fitr":
            weight *= 1.35

        elif row.RetailSeason == "Eid Al Adha":
            weight *= 1.25

        elif row.RetailSeason == "Back to School":
            weight *= 1.15

        elif row.RetailSeason == "November Promotions":
            weight *= 1.45

        elif row.RetailSeason == "UAE National Day":
            weight *= 1.20

        elif row.RetailSeason == "Year End":
            weight *= 1.25

        if row.IsWeekend:
            weight *= 1.08

        weights.append(weight)

    weights = np.array(weights, dtype=float)
    weights /= weights.sum()

    return cal["Date"].tolist(), weights


def generate_orders(
    customers: pd.DataFrame,
    addresses: pd.DataFrame,
    stores: pd.DataFrame,
    calendar: pd.DataFrame,
    campaigns: pd.DataFrame,
    campaign_customers: pd.DataFrame,
    count: int = 35000,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    # ---------------------------------------------------------
    # Lookups
    # ---------------------------------------------------------

    customer_lookup = customers.set_index(
        "CustomerID"
    )

    customer_ids = customers[
        "CustomerID"
    ].tolist()

    addresses_by_customer = (
        addresses
        .groupby("CustomerID")["AddressID"]
        .apply(list)
        .to_dict()
    )

    address_emirate = (
        addresses
        .set_index("AddressID")["EmirateID"]
        .to_dict()
    )

    stores_by_emirate = (
        stores
        .groupby("EmirateID")["StoreID"]
        .apply(list)
        .to_dict()
    )

    all_store_ids = stores[
        "StoreID"
    ].tolist()

    store_emirate = (
        stores
        .set_index("StoreID")["EmirateID"]
        .to_dict()
    )

    campaign_lookup = campaigns.set_index(
        "CampaignID"
    )

    assigned_campaigns = (
        campaign_customers
        .groupby("CustomerID")["CampaignID"]
        .apply(list)
        .to_dict()
    )

    date_pool, date_weights = _build_date_pool(
        calendar
    )

    # ---------------------------------------------------------
    # Customer propensity
    # ---------------------------------------------------------

    # Gamma creates many low-frequency customers and
    # a smaller number of frequent purchasers.
    customer_propensity = np_rng.gamma(
        shape=1.3,
        scale=1.0,
        size=len(customer_ids),
    )

    loyalty = customers[
        "IsLoyaltyMember"
    ].astype(bool).to_numpy()

    customer_propensity *= np.where(
        loyalty,
        1.35,
        1.0,
    )

    customer_propensity /= (
        customer_propensity.sum()
    )

    # ---------------------------------------------------------
    # Generate orders
    # ---------------------------------------------------------

    rows = []

    attempts = 0
    max_attempts = count * 20

    while (
        len(rows) < count
        and attempts < max_attempts
    ):

        attempts += 1

        customer_id = int(
            np_rng.choice(
                customer_ids,
                p=customer_propensity,
            )
        )

        customer = customer_lookup.loc[
            customer_id
        ]

        order_date = pd.Timestamp(
            np_rng.choice(
                date_pool,
                p=date_weights,
            )
        ).date()

        # Customer cannot order before joining.
        if order_date < customer["JoinDate"]:
            continue

        # -----------------------------------------------------
        # Channel
        # -----------------------------------------------------

        ecommerce_probability = (
            ECOM_SHARE_BY_YEAR[
                order_date.year
            ]
        )

        # Digitally acquired customers are slightly
        # more likely to purchase online.
        if customer[
            "AcquisitionChannel"
        ] in [
            "Organic Search",
            "Paid Search",
            "Social Media",
            "Affiliate",
            "Email",
        ]:
            ecommerce_probability += 0.08

        ecommerce_probability = min(
            ecommerce_probability,
            0.70,
        )

        is_ecommerce = (
            rng.random()
            < ecommerce_probability
        )

        channel_id = (
            2 if is_ecommerce else 1
        )

        # -----------------------------------------------------
        # Geography / Address / Store
        # -----------------------------------------------------

        customer_addresses = (
            addresses_by_customer.get(
                customer_id,
                [],
            )
        )

        shipping_address_id = None

        if is_ecommerce:

            # Online checkout requires an address.
            if not customer_addresses:
                continue

            shipping_address_id = rng.choice(
                customer_addresses
            )

            billing_emirate_id = int(
                address_emirate[
                    shipping_address_id
                ]
            )

            store_id = None

        else:

            # Prefer customer's address emirate when known.
            if customer_addresses:

                selected_address = rng.choice(
                    customer_addresses
                )

                preferred_emirate = int(
                    address_emirate[
                        selected_address
                    ]
                )

            else:
                preferred_emirate = rng.choice(
                    list(
                        stores_by_emirate.keys()
                    )
                )

            available_stores = (
                stores_by_emirate.get(
                    preferred_emirate,
                    all_store_ids,
                )
            )

            store_id = rng.choice(
                available_stores
            )

            billing_emirate_id = int(
                store_emirate[
                    store_id
                ]
            )

        # -----------------------------------------------------
        # Order time
        # -----------------------------------------------------

        hour = int(
            np.clip(
                np_rng.normal(
                    loc=17,
                    scale=4,
                ),
                8,
                23,
            )
        )

        minute = rng.randint(0, 59)
        second = rng.randint(0, 59)

        order_datetime = datetime.combine(
            order_date,
            time(
                hour=hour,
                minute=minute,
                second=second,
            ),
        )

        # -----------------------------------------------------
        # Campaign Attribution
        # -----------------------------------------------------

        campaign_id = None

        possible_campaigns = (
            assigned_campaigns.get(
                customer_id,
                [],
            )
        )

        active_campaigns = []

        for possible_campaign_id in (
            possible_campaigns
        ):

            campaign = campaign_lookup.loc[
                possible_campaign_id
            ]

            if (
                campaign["StartDate"]
                <= order_date
                <= campaign["EndDate"]
            ):
                active_campaigns.append(
                    possible_campaign_id
                )

        if (
            active_campaigns
            and rng.random() < 0.25
        ):
            campaign_id = rng.choice(
                active_campaigns
            )

        # -----------------------------------------------------
        # Status
        # -----------------------------------------------------

        # Small cancellation rate.
        order_status = (
            "Cancelled"
            if rng.random() < 0.025
            else "Completed"
        )

        order_id = len(rows) + 1

        rows.append({
            "OrderID": order_id,
            "OrderNumber":
                f"ORD-{order_id:09d}",
            "CustomerID":
                customer_id,
            "OrderDateTime":
                order_datetime,
            "ChannelID":
                channel_id,
            "StoreID":
                store_id,
            "BillingEmirateID":
                billing_emirate_id,
            "ShippingAddressID":
                shipping_address_id,
            "CampaignID":
                campaign_id,
            "OrderStatus":
                order_status,
        })

    if len(rows) != count:
        raise RuntimeError(
            f"Could only generate "
            f"{len(rows):,} of {count:,} orders."
        )

    return pd.DataFrame(rows)