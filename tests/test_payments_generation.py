"""
ERG Payments Generation Test
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.generation.payments import (
    generate_payments,
)


def main():

    print("=" * 60)
    print("ERG PAYMENTS GENERATION TEST")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ VALIDATED SQL DATA
    # =========================================================

    print(
        "\n[1/3] Reading Orders from SQL..."
    )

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
        "[2/3] Reading OrderItems from SQL..."
    )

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
        "[3/3] Generating Payments..."
    )

    payments = generate_payments(
        orders=orders,
        order_items=order_items,
        seed=42,
    )

    # =========================================================
    # BASIC VALIDATION
    # =========================================================

    print("\nBASIC VALIDATION")
    print("-" * 60)

    print(
        f"Payments           : "
        f"{len(payments):,}"
    )

    print(
        f"Unique Payment IDs : "
        f"{payments['PaymentID'].is_unique}"
    )

    print(
        f"Unique References  : "
        f"{payments['TransactionReference'].is_unique}"
    )

    print()
    print("PAYMENT STATUS")

    print(
        payments[
            "PaymentStatus"
        ].value_counts()
    )

    print()
    print("PAYMENT METHOD")

    print(
        payments[
            "PaymentMethod"
        ].value_counts()
    )

    # =========================================================
    # FK
    # =========================================================

    invalid_order_fk = (
        ~payments[
            "OrderID"
        ].isin(
            orders[
                "OrderID"
            ]
        )
    ).sum()

    print(
        f"\nInvalid Order FK: "
        f"{invalid_order_fk}"
    )

    # =========================================================
    # COMPLETED ORDERS
    # =========================================================

    completed = set(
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
        successful[
            "OrderID"
        ]
    )

    completed_without_success = (
        completed
        - successful_orders
    )

    print(
        f"Completed without successful payment: "
        f"{len(completed_without_success)}"
    )

    # Exactly one successful payment per
    # completed order in the current model.
    success_counts = (
        successful
        .groupby("OrderID")
        .size()
    )

    invalid_success_counts = (
        success_counts != 1
    ).sum()

    print(
        f"Invalid successful-payment counts: "
        f"{invalid_success_counts}"
    )

    # =========================================================
    # AMOUNT RECONCILIATION
    # =========================================================

    order_totals = (
        order_items
        .groupby("OrderID")[
            "NetSalesAmount"
        ]
        .sum()
        .round(2)
    )

    payment_totals = (
        successful
        .groupby("OrderID")[
            "Amount"
        ]
        .sum()
        .round(2)
    )

    comparison = (
        order_totals
        .to_frame(
            "OrderValue"
        )
        .join(
            payment_totals.to_frame(
                "SuccessfulPayment"
            ),
            how="left",
        )
        .fillna(0)
    )

    comparison = comparison.loc[
        comparison.index.isin(
            completed
        )
    ]

    amount_errors = (
        comparison[
            "OrderValue"
        ]
        !=
        comparison[
            "SuccessfulPayment"
        ]
    ).sum()

    print(
        f"Payment amount mismatches: "
        f"{amount_errors}"
    )

    # =========================================================
    # CHANNEL RULE
    # =========================================================

    payment_orders = payments.merge(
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
            payment_orders[
                "ChannelID"
            ] == 2
        )
        &
        (
            payment_orders[
                "PaymentMethod"
            ] == "Cash"
        )
    ).sum()

    print(
        f"E-commerce Cash Payments: "
        f"{online_cash}"
    )

    # =========================================================
    # DATE RULE
    # =========================================================

    payment_dates = payments.merge(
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

    invalid_dates = (
        payment_dates[
            "PaymentDateTime"
        ]
        <
        payment_dates[
            "OrderDateTime"
        ]
    ).sum()

    print(
        f"Payments before Orders: "
        f"{invalid_dates}"
    )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert payments[
        "PaymentID"
    ].is_unique

    assert payments[
        "TransactionReference"
    ].is_unique

    assert invalid_order_fk == 0

    assert (
        len(
            completed_without_success
        )
        == 0
    )

    assert (
        invalid_success_counts
        == 0
    )

    assert amount_errors == 0

    assert online_cash == 0

    assert invalid_dates == 0

    assert (
        payments[
            "Amount"
        ] >= 0
    ).all()

    print()
    print("=" * 60)
    print("PAYMENTS TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()