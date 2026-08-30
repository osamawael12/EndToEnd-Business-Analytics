"""
ERG Synthetic Payments Generator
"""

import random
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd


def money(value) -> float:
    return float(
        Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )


def generate_payments(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:

    rng = random.Random(seed)

    # =========================================================
    # ORDER TOTALS
    # =========================================================

    order_totals = (
        order_items
        .groupby(
            "OrderID",
            as_index=False,
        )["NetSalesAmount"]
        .sum()
    )

    order_totals[
        "NetSalesAmount"
    ] = order_totals[
        "NetSalesAmount"
    ].apply(money)

    order_total_map = dict(
        zip(
            order_totals["OrderID"],
            order_totals["NetSalesAmount"],
        )
    )

    rows = []
    payment_id = 1

    # =========================================================
    # ORDERS
    # =========================================================

    for order in orders.itertuples(
        index=False
    ):

        # -----------------------------------------------------
        # Cancelled Orders
        # -----------------------------------------------------

        # Most cancelled orders have no completed payment.
        # Some may contain a failed payment attempt.
        if order.OrderStatus == "Cancelled":

            if rng.random() < 0.30:

                if order.ChannelID == 1:

                    payment_method = rng.choices(
                        [
                            "Credit Card",
                            "Debit Card",
                            "Digital Wallet",
                        ],
                        weights=[
                            0.45,
                            0.40,
                            0.15,
                        ],
                        k=1,
                    )[0]

                else:

                    payment_method = rng.choices(
                        [
                            "Credit Card",
                            "Debit Card",
                            "Digital Wallet",
                            "Buy Now Pay Later",
                        ],
                        weights=[
                            0.46,
                            0.22,
                            0.22,
                            0.10,
                        ],
                        k=1,
                    )[0]

                payment_datetime = (
                    order.OrderDateTime
                    + timedelta(
                        minutes=rng.randint(
                            0,
                            15,
                        )
                    )
                )

                rows.append({
                    "PaymentID":
                        payment_id,

                    "OrderID":
                        order.OrderID,

                    "PaymentDateTime":
                        payment_datetime,

                    "PaymentMethod":
                        payment_method,

                    "PaymentStatus":
                        "Failed",

                    "Amount":
                        0.00,

                    "TransactionReference":
                        f"PAY-{payment_id:010d}",
                })

                payment_id += 1

            continue

        # -----------------------------------------------------
        # Completed Orders
        # -----------------------------------------------------

        order_amount = order_total_map.get(
            order.OrderID
        )

        if order_amount is None:
            raise ValueError(
                f"Completed OrderID "
                f"{order.OrderID} has no "
                f"OrderItems."
            )

        # =====================================================
        # PAYMENT METHOD
        # =====================================================

        if order.ChannelID == 1:

            # Physical store
            payment_method = rng.choices(
                [
                    "Credit Card",
                    "Debit Card",
                    "Digital Wallet",
                    "Cash",
                    "Buy Now Pay Later",
                ],
                weights=[
                    0.34,
                    0.29,
                    0.13,
                    0.20,
                    0.04,
                ],
                k=1,
            )[0]

        else:

            # E-commerce
            payment_method = rng.choices(
                [
                    "Credit Card",
                    "Debit Card",
                    "Digital Wallet",
                    "Buy Now Pay Later",
                ],
                weights=[
                    0.46,
                    0.22,
                    0.22,
                    0.10,
                ],
                k=1,
            )[0]

        # High-value transactions are somewhat
        # more likely to use BNPL.
        if (
            order_amount >= 5000
            and order.ChannelID == 2
            and rng.random() < 0.18
        ):
            payment_method = (
                "Buy Now Pay Later"
            )

        # =====================================================
        # FAILED ATTEMPT
        # =====================================================

        # Cash is not modeled as a technical
        # payment authorization failure.
        failure_probability = (
            0.035
            if payment_method != "Cash"
            else 0.0
        )

        has_failed_attempt = (
            rng.random()
            < failure_probability
        )

        if has_failed_attempt:

            failed_datetime = (
                order.OrderDateTime
                + timedelta(
                    minutes=rng.randint(
                        0,
                        5,
                    )
                )
            )

            rows.append({
                "PaymentID":
                    payment_id,

                "OrderID":
                    order.OrderID,

                "PaymentDateTime":
                    failed_datetime,

                "PaymentMethod":
                    payment_method,

                "PaymentStatus":
                    "Failed",

                # Failed authorization does not
                # create settled monetary value.
                "Amount":
                    0.00,

                "TransactionReference":
                    f"PAY-{payment_id:010d}",
            })

            payment_id += 1

        # =====================================================
        # SUCCESSFUL PAYMENT
        # =====================================================

        success_datetime = (
            order.OrderDateTime
            + timedelta(
                minutes=rng.randint(
                    1 if has_failed_attempt else 0,
                    20,
                )
            )
        )

        rows.append({
            "PaymentID":
                payment_id,

            "OrderID":
                order.OrderID,

            "PaymentDateTime":
                success_datetime,

            "PaymentMethod":
                payment_method,

            "PaymentStatus":
                "Successful",

            "Amount":
                money(order_amount),

            "TransactionReference":
                f"PAY-{payment_id:010d}",
        })

        payment_id += 1

    payments = pd.DataFrame(rows)

    if payments.empty:
        raise RuntimeError(
            "Payments generation produced "
            "no records."
        )

    return payments