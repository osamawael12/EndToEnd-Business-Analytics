"""
ERG Returns Generation Test
"""

import pandas as pd

from python.database.connection import get_engine
from python.generation.returns import generate_returns


def main():

    print("=" * 60)
    print("ERG RETURNS GENERATION TEST")
    print("=" * 60)

    engine = get_engine()

    print("\n[1/7] Reading Orders...")

    orders = pd.read_sql(
        """
        SELECT *
        FROM dbo.Orders;
        """,
        engine,
    )

    print("[2/7] Reading OrderItems...")

    order_items = pd.read_sql(
        """
        SELECT *
        FROM dbo.OrderItems;
        """,
        engine,
    )

    print("[3/7] Reading Products...")

    products = pd.read_sql(
        """
        SELECT *
        FROM dbo.Products;
        """,
        engine,
    )

    print("[4/7] Reading hierarchy...")

    subcategories = pd.read_sql(
        """
        SELECT *
        FROM dbo.Subcategories;
        """,
        engine,
    )

    categories = pd.read_sql(
        """
        SELECT *
        FROM dbo.Categories;
        """,
        engine,
    )

    departments = pd.read_sql(
        """
        SELECT *
        FROM dbo.Departments;
        """,
        engine,
    )

    print("[5/7] Reading Shipments...")

    shipments = pd.read_sql(
        """
        SELECT *
        FROM dbo.Shipments;
        """,
        engine,
    )

    print("[6/7] Generating Returns...")

    returns = generate_returns(
        orders=orders,
        order_items=order_items,
        products=products,
        subcategories=subcategories,
        categories=categories,
        departments=departments,
        shipments=shipments,
        seed=42,
    )

    print("[7/7] Validating...")

    # =========================================================
    # BASIC
    # =========================================================

    print("\nBASIC VALIDATION")
    print("-" * 60)

    print(
        f"Returns          : "
        f"{len(returns):,}"
    )

    print(
        f"OrderItems returned: "
        f"{returns['OrderItemID'].nunique():,}"
    )

    print(
        f"Returned Units   : "
        f"{returns['ReturnQuantity'].sum():,}"
    )

    print(
        f"Refund Value     : "
        f"AED {returns['RefundAmount'].sum():,.2f}"
    )

    print()

    print("RETURN REASONS")

    print(
        returns[
            "ReturnReason"
        ].value_counts()
    )

    # =========================================================
    # PK / FK
    # =========================================================

    invalid_fk = (
        ~returns[
            "OrderItemID"
        ].isin(
            order_items[
                "OrderItemID"
            ]
        )
    ).sum()

    print(
        f"\nInvalid OrderItem FK: "
        f"{invalid_fk}"
    )

    # =========================================================
    # QUANTITY
    # =========================================================

    sold_quantity = (
        order_items
        .set_index(
            "OrderItemID"
        )[
            "Quantity"
        ]
    )

    returned_quantity = (
        returns
        .groupby(
            "OrderItemID"
        )[
            "ReturnQuantity"
        ]
        .sum()
    )

    quantity_check = (
        returned_quantity
        .to_frame(
            "Returned"
        )
        .join(
            sold_quantity.to_frame(
                "Sold"
            ),
            how="left",
        )
    )

    excessive_returns = (
        quantity_check[
            "Returned"
        ]
        >
        quantity_check[
            "Sold"
        ]
    ).sum()

    print(
        f"Returns > sold quantity: "
        f"{excessive_returns}"
    )

    # =========================================================
    # DATE
    # =========================================================

    return_context = (
        returns
        .merge(
            order_items[
                [
                    "OrderItemID",
                    "OrderID",
                ]
            ],
            on="OrderItemID",
            how="left",
            validate="many_to_one",
        )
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

    invalid_dates = (
        return_context[
            "ReturnDate"
        ]
        <
        return_context[
            "OrderDateTime"
        ].dt.date
    ).sum()

    print(
        f"Return before Order: "
        f"{invalid_dates}"
    )

    # =========================================================
    # REFUND
    # =========================================================

    return_values = returns.merge(
        order_items[
            [
                "OrderItemID",
                "UnitSellingPrice",
            ]
        ],
        on="OrderItemID",
        how="left",
        validate="many_to_one",
    )

    expected_refund = (
        return_values[
            "ReturnQuantity"
        ]
        *
        return_values[
            "UnitSellingPrice"
        ]
    ).round(2)

    refund_errors = (
        return_values[
            "RefundAmount"
        ].round(2)
        != expected_refund
    ).sum()

    print(
        f"Refund mismatches: "
        f"{refund_errors}"
    )

    # =========================================================
    # RETURN RATE
    # =========================================================

    return_rate = (
        returns[
            "ReturnQuantity"
        ].sum()
        /
        order_items[
            "Quantity"
        ].sum()
    )

    print(
        f"Overall Return Rate: "
        f"{return_rate * 100:.2f}%"
    )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert returns[
        "ReturnID"
    ].is_unique

    assert (
        returns[
            "ReturnQuantity"
        ] > 0
    ).all()

    assert (
        returns[
            "RefundAmount"
        ] >= 0
    ).all()

    assert invalid_fk == 0
    assert excessive_returns == 0
    assert invalid_dates == 0
    assert refund_errors == 0

    print()

    print("=" * 60)
    print("RETURNS TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()