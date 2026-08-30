"""
ERG Synthetic Shipments Generator
"""

import random
from datetime import timedelta

import pandas as pd


# =============================================================
# SYNTHETIC CARRIER PERFORMANCE
# =============================================================

CARRIER_CONFIG = {
    1: {
        "weight": 0.22,
        "base_days": 1,
        "delay_probability": 0.06,
    },
    2: {
        "weight": 0.20,
        "base_days": 2,
        "delay_probability": 0.09,
    },
    3: {
        "weight": 0.18,
        "base_days": 1,
        "delay_probability": 0.05,
    },
    4: {
        "weight": 0.14,
        "base_days": 2,
        "delay_probability": 0.16,
    },
    5: {
        "weight": 0.15,
        "base_days": 2,
        "delay_probability": 0.11,
    },
    6: {
        "weight": 0.11,
        "base_days": 3,
        "delay_probability": 0.18,
    },
}


# =============================================================
# DESTINATION EFFECT
# =============================================================

EMIRATE_EXTRA_DAYS = {
    1: 0,  # Abu Dhabi
    2: 0,  # Dubai
    3: 0,  # Sharjah
    4: 1,  # Ajman
    5: 1,  # Ras Al Khaimah
    6: 1,  # Fujairah
    7: 1,  # Umm Al Quwain
}


def generate_shipments(
    orders: pd.DataFrame,
    carriers: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)

    # =========================================================
    # VALIDATE CARRIERS
    # =========================================================

    valid_carriers = set(
        carriers["CarrierID"]
    )

    configured_carriers = set(
        CARRIER_CONFIG.keys()
    )

    if not configured_carriers.issubset(
        valid_carriers
    ):
        raise ValueError(
            "Carrier configuration references "
            "missing CarrierID values."
        )

    carrier_ids = list(
        CARRIER_CONFIG.keys()
    )

    carrier_weights = [
        CARRIER_CONFIG[
            carrier_id
        ]["weight"]
        for carrier_id
        in carrier_ids
    ]

    # =========================================================
    # ELIGIBLE ORDERS
    # =========================================================

    ecommerce_orders = (
        orders[
            (
                orders[
                    "ChannelID"
                ] == 2
            )
            &
            (
                orders[
                    "OrderStatus"
                ] == "Completed"
            )
        ]
    )

    rows = []

    shipment_id = 1

    # =========================================================
    # GENERATE
    # =========================================================

    for order in ecommerce_orders.itertuples(
        index=False
    ):

        # -----------------------------------------------------
        # SPLIT SHIPMENTS
        # -----------------------------------------------------

        shipment_count = (
            2
            if rng.random() < 0.04
            else 1
        )

        for shipment_number in range(
            shipment_count
        ):

            # =================================================
            # CARRIER
            # =================================================

            carrier_id = rng.choices(
                population=carrier_ids,
                weights=carrier_weights,
                k=1,
            )[0]

            config = (
                CARRIER_CONFIG[
                    carrier_id
                ]
            )

            # =================================================
            # SHIPMENT DATE
            # =================================================

            dispatch_days = (
                rng.choices(
                    population=[
                        0,
                        1,
                        2,
                    ],
                    weights=[
                        0.25,
                        0.60,
                        0.15,
                    ],
                    k=1,
                )[0]
            )

            # Second part of split shipment
            # can leave later.
            if shipment_number == 1:

                dispatch_days += (
                    rng.choice(
                        [0, 1]
                    )
                )

            shipped_datetime = (
                order.OrderDateTime
                +
                timedelta(
                    days=dispatch_days,
                    hours=rng.randint(
                        1,
                        8,
                    ),
                    minutes=rng.randint(
                        0,
                        59,
                    ),
                )
            )

            # =================================================
            # PROMISED DATE
            # =================================================

            destination_extra_days = (
                EMIRATE_EXTRA_DAYS.get(
                    int(
                        order.BillingEmirateID
                    ),
                    1,
                )
            )

            promised_days = (
                config[
                    "base_days"
                ]
                +
                destination_extra_days
            )

            # Some shipments receive
            # one-day operational buffer.
            if rng.random() < 0.25:

                promised_days += 1

            promised_delivery_date = (
                shipped_datetime.date()
                +
                timedelta(
                    days=promised_days
                )
            )

            # =================================================
            # DELAY GENERATION
            # =================================================

            intentionally_delayed = (
                rng.random()
                <
                config[
                    "delay_probability"
                ]
            )

            if intentionally_delayed:

                delay_days = (
                    rng.choices(
                        population=[
                            1,
                            2,
                            3,
                            4,
                            5,
                        ],
                        weights=[
                            0.45,
                            0.28,
                            0.15,
                            0.08,
                            0.04,
                        ],
                        k=1,
                    )[0]
                )

                target_delivery_date = (
                    promised_delivery_date
                    +
                    timedelta(
                        days=delay_days
                    )
                )

                delivery_attempts = (
                    rng.choices(
                        population=[
                            1,
                            2,
                            3,
                        ],
                        weights=[
                            0.65,
                            0.28,
                            0.07,
                        ],
                        k=1,
                    )[0]
                )

            else:

                early_days = (
                    rng.choices(
                        population=[
                            0,
                            1,
                        ],
                        weights=[
                            0.78,
                            0.22,
                        ],
                        k=1,
                    )[0]
                )

                target_delivery_date = (
                    promised_delivery_date
                    -
                    timedelta(
                        days=early_days
                    )
                )

                # Calendar date cannot be before
                # shipment calendar date.
                if (
                    target_delivery_date
                    <
                    shipped_datetime.date()
                ):
                    target_delivery_date = (
                        shipped_datetime.date()
                    )

                delivery_attempts = 1

            # =================================================
            # DELIVERY TIME
            # =================================================

            delivered_datetime = (
                pd.Timestamp(
                    target_delivery_date
                )
                +
                pd.Timedelta(
                    hours=rng.randint(
                        9,
                        21,
                    ),
                    minutes=rng.randint(
                        0,
                        59,
                    ),
                    seconds=rng.randint(
                        0,
                        59,
                    ),
                )
            ).to_pydatetime()

            # -------------------------------------------------
            # CRITICAL TEMPORAL RULE
            # -------------------------------------------------
            # Delivery must always happen after shipment.
            # This matters when shipment and delivery
            # occur on the same calendar date.
            # -------------------------------------------------

            if (
                delivered_datetime
                <= shipped_datetime
            ):

                delivered_datetime = (
                    shipped_datetime
                    +
                    timedelta(
                        hours=rng.randint(
                            2,
                            8,
                        ),
                        minutes=rng.randint(
                            0,
                            59,
                        ),
                    )
                )

            # =================================================
            # FINAL STATUS
            # =================================================

            # Status is derived AFTER final datetime correction.

            if (
                delivered_datetime.date()
                >
                promised_delivery_date
            ):
                shipment_status = (
                    "Delayed"
                )

            else:
                shipment_status = (
                    "Delivered"
                )

            # Delayed delivery usually carries
            # greater attempt count.
            if (
                shipment_status
                == "Delayed"
            ):

                if delivery_attempts < 1:
                    delivery_attempts = 1

            else:

                delivery_attempts = max(
                    1,
                    delivery_attempts,
                )

            # =================================================
            # SHIPPING FEE
            # =================================================

            shipping_fee = (
                rng.choices(
                    population=[
                        0.00,
                        10.00,
                        15.00,
                        20.00,
                        25.00,
                    ],
                    weights=[
                        0.58,
                        0.10,
                        0.14,
                        0.11,
                        0.07,
                    ],
                    k=1,
                )[0]
            )

            # =================================================
            # OUTPUT
            # =================================================

            rows.append(
                {
                    "ShipmentID":
                        shipment_id,

                    "OrderID":
                        int(
                            order.OrderID
                        ),

                    "CarrierID":
                        int(
                            carrier_id
                        ),

                    "ShippedDateTime":
                        shipped_datetime,

                    "PromisedDeliveryDate":
                        promised_delivery_date,

                    "DeliveredDateTime":
                        delivered_datetime,

                    "ShippingFee":
                        float(
                            shipping_fee
                        ),

                    "ShipmentStatus":
                        shipment_status,

                    "DeliveryAttemptCount":
                        int(
                            delivery_attempts
                        ),
                }
            )

            shipment_id += 1

    shipments = pd.DataFrame(
        rows
    )

    # =========================================================
    # GENERATOR VALIDATION
    # =========================================================

    if shipments.empty:

        raise RuntimeError(
            "No Shipments were generated."
        )

    if not shipments[
        "ShipmentID"
    ].is_unique:

        raise ValueError(
            "Duplicate ShipmentID detected."
        )

    if (
        shipments[
            "ShippingFee"
        ] < 0
    ).any():

        raise ValueError(
            "Negative ShippingFee detected."
        )

    if (
        shipments[
            "DeliveryAttemptCount"
        ] < 0
    ).any():

        raise ValueError(
            "Invalid DeliveryAttemptCount."
        )

    if (
        shipments[
            "DeliveredDateTime"
        ]
        <
        shipments[
            "ShippedDateTime"
        ]
    ).any():

        raise ValueError(
            "Delivery before shipment detected."
        )

    return shipments