"""
ERG Shipments Generation Test
"""

import pandas as pd

from python.database.connection import get_engine
from python.generation.carriers import generate_carriers
from python.generation.shipments import generate_shipments


def main():

    print("=" * 60)
    print(
        "ERG SHIPMENTS GENERATION TEST"
    )
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # SQL DATA
    # =========================================================

    print(
        "\n[1/3] Reading Orders..."
    )

    orders = pd.read_sql(
        """
        SELECT
            OrderID,
            OrderDateTime,
            ChannelID,
            BillingEmirateID,
            OrderStatus
        FROM dbo.Orders
        ORDER BY OrderID;
        """,
        engine,
    )

    print(
        "[2/3] Generating Carriers..."
    )

    carriers = (
        generate_carriers()
    )

    print(
        "[3/3] Generating Shipments..."
    )

    shipments = generate_shipments(
        orders=orders,
        carriers=carriers,
        seed=42,
    )

    # =========================================================
    # BASIC VALIDATION
    # =========================================================

    print(
        "\nBASIC VALIDATION"
    )

    print("-" * 60)

    print(
        f"Shipments          : "
        f"{len(shipments):,}"
    )

    print(
        f"Orders Shipped     : "
        f"{shipments['OrderID'].nunique():,}"
    )

    print(
        f"Unique Shipment IDs: "
        f"{shipments['ShipmentID'].is_unique}"
    )

    print()

    print("STATUS")

    print(
        shipments[
            "ShipmentStatus"
        ].value_counts()
    )

    # =========================================================
    # ELIGIBLE ORDERS
    # =========================================================

    eligible_orders = set(
        orders.loc[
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
            ),
            "OrderID",
        ]
    )

    shipped_orders = set(
        shipments[
            "OrderID"
        ]
    )

    missing_shipments = (
        eligible_orders
        - shipped_orders
    )

    invalid_shipped_orders = (
        shipped_orders
        - eligible_orders
    )

    print(
        f"\nEligible online orders : "
        f"{len(eligible_orders):,}"
    )

    print(
        f"Missing shipments      : "
        f"{len(missing_shipments):,}"
    )

    print(
        f"Invalid shipped orders : "
        f"{len(invalid_shipped_orders):,}"
    )

    # =========================================================
    # SPLIT SHIPMENTS
    # =========================================================

    shipments_per_order = (
        shipments
        .groupby(
            "OrderID"
        )
        .size()
    )

    split_orders = int(
        (
            shipments_per_order
            > 1
        ).sum()
    )

    maximum_shipments = int(
        shipments_per_order.max()
    )

    print(
        f"Split shipment orders  : "
        f"{split_orders:,}"
    )

    print(
        f"Max shipments/order    : "
        f"{maximum_shipments:,}"
    )

    # =========================================================
    # FOREIGN KEYS
    # =========================================================

    invalid_carrier_fk = (
        ~shipments[
            "CarrierID"
        ].isin(
            carriers[
                "CarrierID"
            ]
        )
    ).sum()

    invalid_order_fk = (
        ~shipments[
            "OrderID"
        ].isin(
            orders[
                "OrderID"
            ]
        )
    ).sum()

    print(
        f"Invalid Carrier FK     : "
        f"{invalid_carrier_fk:,}"
    )

    print(
        f"Invalid Order FK       : "
        f"{invalid_order_fk:,}"
    )

    # =========================================================
    # TEMPORAL VALIDATION
    # =========================================================

    shipment_orders = (
        shipments
        .merge(
            orders[
                [
                    "OrderID",
                    "OrderDateTime",
                ]
            ],
            on="OrderID",
            how="left",
            validate="many_to_one",
        )
    )

    ship_before_order = (
        shipment_orders[
            "ShippedDateTime"
        ]
        <
        shipment_orders[
            "OrderDateTime"
        ]
    ).sum()

    delivery_before_ship = (
        shipments[
            "DeliveredDateTime"
        ]
        <
        shipments[
            "ShippedDateTime"
        ]
    ).sum()

    equal_delivery_ship = (
        shipments[
            "DeliveredDateTime"
        ]
        ==
        shipments[
            "ShippedDateTime"
        ]
    ).sum()

    print(
        f"Ship before Order      : "
        f"{ship_before_order:,}"
    )

    print(
        f"Delivery before Ship   : "
        f"{delivery_before_ship:,}"
    )

    print(
        f"Delivery equals Ship   : "
        f"{equal_delivery_ship:,}"
    )

    # =========================================================
    # DELAY LOGIC
    # =========================================================

    delivered_dates = (
        pd.to_datetime(
            shipments[
                "DeliveredDateTime"
            ]
        ).dt.date
    )

    actual_delayed = (
        delivered_dates
        >
        shipments[
            "PromisedDeliveryDate"
        ]
    )

    status_delayed = (
        shipments[
            "ShipmentStatus"
        ]
        == "Delayed"
    )

    delay_status_mismatch = (
        actual_delayed
        != status_delayed
    ).sum()

    delayed_count = int(
        actual_delayed.sum()
    )

    delay_rate = (
        delayed_count
        / len(shipments)
        if len(shipments)
        else 0
    )

    print(
        f"Delayed shipments      : "
        f"{delayed_count:,}"
    )

    print(
        f"Delay rate             : "
        f"{delay_rate * 100:.2f}%"
    )

    print(
        f"Delay status mismatch  : "
        f"{delay_status_mismatch:,}"
    )

    # =========================================================
    # CARRIER PERFORMANCE
    # =========================================================

    carrier_analysis = (
        shipments
        .assign(
            IsDelayed=(
                actual_delayed
                .astype(int)
            )
        )
        .groupby(
            "CarrierID"
        )
        .agg(
            Shipments=(
                "ShipmentID",
                "count",
            ),
            Delayed=(
                "IsDelayed",
                "sum",
            ),
        )
    )

    carrier_analysis[
        "DelayRatePct"
    ] = (
        carrier_analysis[
            "Delayed"
        ]
        /
        carrier_analysis[
            "Shipments"
        ]
        * 100
    ).round(2)

    print(
        "\nCARRIER PERFORMANCE"
    )

    print("-" * 60)

    print(
        carrier_analysis
        .to_string()
    )

    # =========================================================
    # SHIPPING FEE
    # =========================================================

    invalid_shipping_fee = (
        shipments[
            "ShippingFee"
        ] < 0
    ).sum()

    invalid_attempts = (
        shipments[
            "DeliveryAttemptCount"
        ] < 0
    ).sum()

    print(
        f"\nInvalid Shipping Fee   : "
        f"{invalid_shipping_fee:,}"
    )

    print(
        f"Invalid Attempts       : "
        f"{invalid_attempts:,}"
    )

    # =========================================================
    # FINAL ASSERTIONS
    # =========================================================

    assert shipments[
        "ShipmentID"
    ].is_unique

    assert (
        len(
            missing_shipments
        )
        == 0
    )

    assert (
        len(
            invalid_shipped_orders
        )
        == 0
    )

    assert invalid_carrier_fk == 0
    assert invalid_order_fk == 0

    assert ship_before_order == 0
    assert delivery_before_ship == 0
    assert equal_delivery_ship == 0

    assert (
        delay_status_mismatch
        == 0
    )

    assert invalid_shipping_fee == 0
    assert invalid_attempts == 0

    assert (
        maximum_shipments
        <= 2
    )

    print()

    print("=" * 60)
    print(
        "SHIPMENTS TEST PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()