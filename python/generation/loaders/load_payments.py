"""
ERG Payments Loader

Reads validated Orders and OrderItems from SQL Server,
generates payment events, loads them into dbo.Payments,
then reconciles successful payments with completed orders.
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.payments import generate_payments


def main():

    print("=" * 60)
    print("ERG PAYMENTS LOAD")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # 1. READ SQL DATA
    # =========================================================

    print("\n[1/4] Reading Orders...")

    orders = pd.read_sql(
        """
        SELECT
            OrderID,
            OrderDateTime,
            ChannelID,
            OrderStatus
        FROM dbo.Orders
        ORDER BY OrderID;
        """,
        engine,
    )

    print(
        f"Orders: {len(orders):,}"
    )

    print("[2/4] Reading OrderItems...")

    order_items = pd.read_sql(
        """
        SELECT
            OrderItemID,
            OrderID,
            NetSalesAmount
        FROM dbo.OrderItems
        ORDER BY OrderItemID;
        """,
        engine,
    )

    print(
        f"OrderItems: {len(order_items):,}"
    )

    # =========================================================
    # 2. GENERATE PAYMENTS
    # =========================================================

    print("[3/4] Generating Payments...")

    payments = generate_payments(
        orders=orders,
        order_items=order_items,
        seed=42,
    )

    print(
        f"Payments generated: "
        f"{len(payments):,}"
    )

    # =========================================================
    # 3. PRE-LOAD VALIDATION
    # =========================================================

    print("\nPRE-LOAD VALIDATION")
    print("-" * 60)

    assert payments[
        "PaymentID"
    ].is_unique

    assert payments[
        "TransactionReference"
    ].is_unique

    assert payments[
        "OrderID"
    ].isin(
        orders["OrderID"]
    ).all()

    assert (
        payments["Amount"] >= 0
    ).all()

    assert payments[
        "PaymentStatus"
    ].isin(
        [
            "Successful",
            "Failed",
            "Refunded",
            "Partially Refunded",
        ]
    ).all()

    assert payments[
        "PaymentMethod"
    ].isin(
        [
            "Credit Card",
            "Debit Card",
            "Digital Wallet",
            "Cash",
            "Buy Now Pay Later",
        ]
    ).all()

    # ---------------------------------------------------------
    # Completed order coverage
    # ---------------------------------------------------------

    completed_orders = set(
        orders.loc[
            orders[
                "OrderStatus"
            ] == "Completed",
            "OrderID",
        ]
    )

    successful = payments[
        payments[
            "PaymentStatus"
        ] == "Successful"
    ]

    successful_orders = set(
        successful["OrderID"]
    )

    assert (
        completed_orders
        == successful_orders
    )

    # Exactly one successful payment
    success_count = (
        successful
        .groupby("OrderID")
        .size()
    )

    assert (
        success_count == 1
    ).all()

    # ---------------------------------------------------------
    # E-commerce cannot use cash
    # ---------------------------------------------------------

    payment_channel = payments.merge(
        orders[
            [
                "OrderID",
                "ChannelID",
            ]
        ],
        on="OrderID",
        how="left",
        validate="many_to_one",
    )

    online_cash = (
        (
            payment_channel[
                "ChannelID"
            ] == 2
        )
        &
        (
            payment_channel[
                "PaymentMethod"
            ] == "Cash"
        )
    ).sum()

    assert online_cash == 0

    print("Pre-load validation PASSED.")

    # =========================================================
    # 4. PYTHON CONTROL TOTALS
    # =========================================================

    python_success_count = len(
        successful
    )

    python_failed_count = (
        payments[
            "PaymentStatus"
        ]
        .eq("Failed")
        .sum()
    )

    python_success_value = round(
        successful["Amount"].sum(),
        2,
    )

    print("\nPYTHON PAYMENT CONTROLS")
    print("-" * 60)

    print(
        f"Successful Payments : "
        f"{python_success_count:,}"
    )

    print(
        f"Failed Attempts     : "
        f"{python_failed_count:,}"
    )

    print(
        f"Successful Value    : "
        f"AED {python_success_value:,.2f}"
    )

    # =========================================================
    # LOAD SQL
    # =========================================================

    print("\n[4/4] Loading Payments...")

    load_dataframe(
        payments,
        "Payments",
    )

    # =========================================================
    # SQL VALIDATION
    # =========================================================

    with engine.connect() as connection:

        controls = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS PaymentCount,

                    SUM(
                        CASE
                            WHEN PaymentStatus = 'Successful'
                            THEN 1
                            ELSE 0
                        END
                    ) AS SuccessfulCount,

                    SUM(
                        CASE
                            WHEN PaymentStatus = 'Failed'
                            THEN 1
                            ELSE 0
                        END
                    ) AS FailedCount,

                    CAST(
                        SUM(
                            CASE
                                WHEN PaymentStatus = 'Successful'
                                THEN Amount
                                ELSE 0
                            END
                        )
                        AS DECIMAL(18,2)
                    ) AS SuccessfulValue

                FROM dbo.Payments;
                """
            )
        ).mappings().one()

        # -----------------------------------------------------
        # Completed order vs successful payment amount
        # -----------------------------------------------------

        amount_errors = connection.execute(
            text(
                """
                WITH OrderValues AS
                (
                    SELECT
                        oi.OrderID,
                        SUM(
                            oi.NetSalesAmount
                        ) AS OrderValue
                    FROM dbo.OrderItems AS oi
                    GROUP BY
                        oi.OrderID
                ),
                PaymentValues AS
                (
                    SELECT
                        p.OrderID,
                        SUM(
                            CASE
                                WHEN p.PaymentStatus = 'Successful'
                                THEN p.Amount
                                ELSE 0
                            END
                        ) AS PaymentValue
                    FROM dbo.Payments AS p
                    GROUP BY
                        p.OrderID
                )
                SELECT
                    COUNT(*)
                FROM dbo.Orders AS o

                INNER JOIN OrderValues AS ov
                    ON o.OrderID = ov.OrderID

                LEFT JOIN PaymentValues AS pv
                    ON o.OrderID = pv.OrderID

                WHERE
                    o.OrderStatus = 'Completed'

                    AND ABS(
                        ov.OrderValue
                        - COALESCE(
                            pv.PaymentValue,
                            0
                        )
                    ) > 0.01;
                """
            )
        ).scalar_one()

        # -----------------------------------------------------
        # Completed orders without successful payment
        # -----------------------------------------------------

        missing_success = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Orders AS o
                WHERE
                    o.OrderStatus = 'Completed'

                    AND NOT EXISTS
                    (
                        SELECT 1
                        FROM dbo.Payments AS p
                        WHERE
                            p.OrderID = o.OrderID
                            AND
                            p.PaymentStatus = 'Successful'
                    );
                """
            )
        ).scalar_one()

        # -----------------------------------------------------
        # E-commerce cash
        # -----------------------------------------------------

        ecommerce_cash = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Payments AS p

                INNER JOIN dbo.Orders AS o
                    ON p.OrderID = o.OrderID

                WHERE
                    o.ChannelID = 2
                    AND
                    p.PaymentMethod = 'Cash';
                """
            )
        ).scalar_one()

        # -----------------------------------------------------
        # Payments before order
        # -----------------------------------------------------

        invalid_dates = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Payments AS p

                INNER JOIN dbo.Orders AS o
                    ON p.OrderID = o.OrderID

                WHERE
                    p.PaymentDateTime
                    < o.OrderDateTime;
                """
            )
        ).scalar_one()

    # =========================================================
    # OUTPUT
    # =========================================================

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Payments            : "
        f"{controls['PaymentCount']:,}"
    )

    print(
        f"Successful          : "
        f"{controls['SuccessfulCount']:,}"
    )

    print(
        f"Failed              : "
        f"{controls['FailedCount']:,}"
    )

    print(
        f"Successful Value    : "
        f"AED {controls['SuccessfulValue']:,.2f}"
    )

    print(
        f"Amount Mismatches   : "
        f"{amount_errors:,}"
    )

    print(
        f"Missing Success     : "
        f"{missing_success:,}"
    )

    print(
        f"E-commerce Cash     : "
        f"{ecommerce_cash:,}"
    )

    print(
        f"Invalid Dates       : "
        f"{invalid_dates:,}"
    )

    # =========================================================
    # RECONCILIATION
    # =========================================================

    assert (
        controls[
            "PaymentCount"
        ]
        == len(payments)
    )

    assert (
        controls[
            "SuccessfulCount"
        ]
        == python_success_count
    )

    assert (
        controls[
            "FailedCount"
        ]
        == python_failed_count
    )

    assert (
        round(
            float(
                controls[
                    "SuccessfulValue"
                ]
            ),
            2,
        )
        ==
        python_success_value
    )

    assert amount_errors == 0
    assert missing_success == 0
    assert ecommerce_cash == 0
    assert invalid_dates == 0

    print()
    print("=" * 60)
    print(
        "PAYMENTS LOAD & RECONCILIATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()