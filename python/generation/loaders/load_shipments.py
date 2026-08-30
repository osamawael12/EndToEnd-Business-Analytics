"""
ERG Shipments Loader
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.carriers import generate_carriers
from python.generation.shipments import generate_shipments


def main():

    print("=" * 60)
    print("ERG SHIPMENTS LOAD")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ ORDERS
    # =========================================================

    print("\n[1/3] Reading Orders...")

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

    # =========================================================
    # CARRIERS
    # =========================================================

    print("[2/3] Preparing Carriers...")

    carriers = generate_carriers()

    with engine.connect() as connection:

        sql_carriers = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Carriers;
                """
            )
        ).scalar_one()

    if sql_carriers != 6:
        raise RuntimeError(
            f"Expected 6 carriers in SQL, "
            f"found {sql_carriers}."
        )

    # =========================================================
    # GENERATE
    # =========================================================

    print("[3/3] Generating Shipments...")

    shipments = generate_shipments(
        orders=orders,
        carriers=carriers,
        seed=42,
    )

    print(
        f"\nGenerated Shipments: "
        f"{len(shipments):,}"
    )

    # =========================================================
    # VALIDATION
    # =========================================================

    assert shipments[
        "ShipmentID"
    ].is_unique

    assert shipments[
        "OrderID"
    ].isin(
        orders["OrderID"]
    ).all()

    assert shipments[
        "CarrierID"
    ].isin(
        carriers["CarrierID"]
    ).all()

    assert (
        shipments["DeliveredDateTime"]
        >
        shipments["ShippedDateTime"]
    ).all()

    eligible_orders = set(
        orders.loc[
            (
                orders["ChannelID"] == 2
            )
            &
            (
                orders["OrderStatus"]
                == "Completed"
            ),
            "OrderID",
        ]
    )

    shipped_orders = set(
        shipments["OrderID"]
    )

    assert eligible_orders == shipped_orders

    print(
        "Pre-load validation PASSED."
    )

    # =========================================================
    # LOAD
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        shipments,
        "Shipments",
    )

    # =========================================================
    # SQL VALIDATION
    # =========================================================

    with engine.connect() as connection:

        controls = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS Shipments,

                    COUNT(
                        DISTINCT OrderID
                    ) AS OrdersShipped,

                    SUM(
                        CASE
                            WHEN ShipmentStatus = 'Delayed'
                            THEN 1
                            ELSE 0
                        END
                    ) AS Delayed,

                    SUM(
                        CASE
                            WHEN ShipmentStatus = 'Delivered'
                            THEN 1
                            ELSE 0
                        END
                    ) AS Delivered

                FROM dbo.Shipments;
                """
            )
        ).mappings().one()

        missing_orders = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Orders AS o

                WHERE
                    o.ChannelID = 2
                    AND
                    o.OrderStatus = 'Completed'

                    AND NOT EXISTS
                    (
                        SELECT 1
                        FROM dbo.Shipments AS s
                        WHERE
                            s.OrderID = o.OrderID
                    );
                """
            )
        ).scalar_one()

        invalid_dates = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Shipments
                WHERE
                    DeliveredDateTime
                    <= ShippedDateTime;
                """
            )
        ).scalar_one()

        status_mismatch = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Shipments
                WHERE
                    (
                        CAST(
                            DeliveredDateTime
                            AS DATE
                        )
                        > PromisedDeliveryDate

                        AND ShipmentStatus <> 'Delayed'
                    )
                    OR
                    (
                        CAST(
                            DeliveredDateTime
                            AS DATE
                        )
                        <= PromisedDeliveryDate

                        AND ShipmentStatus <> 'Delivered'
                    );
                """
            )
        ).scalar_one()

        carrier_performance = (
            connection.execute(
                text(
                    """
                    SELECT
                        c.CarrierName,

                        COUNT(*) AS Shipments,

                        SUM(
                            CASE
                                WHEN s.ShipmentStatus = 'Delayed'
                                THEN 1
                                ELSE 0
                            END
                        ) AS Delayed,

                        CAST(
                            100.0
                            *
                            SUM(
                                CASE
                                    WHEN s.ShipmentStatus = 'Delayed'
                                    THEN 1
                                    ELSE 0
                                END
                            )
                            /
                            COUNT(*)
                            AS DECIMAL(6,2)
                        ) AS DelayRatePct

                    FROM dbo.Shipments AS s

                    INNER JOIN dbo.Carriers AS c
                        ON s.CarrierID
                         = c.CarrierID

                    GROUP BY
                        c.CarrierID,
                        c.CarrierName

                    ORDER BY
                        DelayRatePct;
                    """
                )
            ).mappings().all()
        )

    # =========================================================
    # OUTPUT
    # =========================================================

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Shipments       : "
        f"{controls['Shipments']:,}"
    )

    print(
        f"Orders Shipped  : "
        f"{controls['OrdersShipped']:,}"
    )

    print(
        f"Delivered       : "
        f"{controls['Delivered']:,}"
    )

    print(
        f"Delayed         : "
        f"{controls['Delayed']:,}"
    )

    print(
        f"Missing Orders  : "
        f"{missing_orders:,}"
    )

    print(
        f"Invalid Dates   : "
        f"{invalid_dates:,}"
    )

    print(
        f"Status Mismatch : "
        f"{status_mismatch:,}"
    )

    print(
        "\nCARRIER PERFORMANCE"
    )
    print("-" * 60)

    for row in carrier_performance:

        print(
            f"{row['CarrierName']:<28}"
            f" "
            f"{row['Shipments']:>5,}"
            f" shipments | "
            f"{row['DelayRatePct']:>6}% delayed"
        )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert (
        controls["Shipments"]
        == len(shipments)
    )

    assert (
        controls["OrdersShipped"]
        == len(eligible_orders)
    )

    assert missing_orders == 0
    assert invalid_dates == 0
    assert status_mismatch == 0

    print()
    print("=" * 60)
    print(
        "SHIPMENTS LOAD & VALIDATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()