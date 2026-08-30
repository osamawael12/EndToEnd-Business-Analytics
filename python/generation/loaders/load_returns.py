"""
ERG Returns Loader
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.returns import generate_returns


def main():

    print("=" * 60)
    print("ERG RETURNS LOAD")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ SQL DEPENDENCIES
    # =========================================================

    print("\n[1/6] Orders...")

    orders = pd.read_sql(
        "SELECT * FROM dbo.Orders;",
        engine,
    )

    print("[2/6] OrderItems...")

    order_items = pd.read_sql(
        "SELECT * FROM dbo.OrderItems;",
        engine,
    )

    print("[3/6] Products...")

    products = pd.read_sql(
        "SELECT * FROM dbo.Products;",
        engine,
    )

    print("[4/6] Product hierarchy...")

    subcategories = pd.read_sql(
        "SELECT * FROM dbo.Subcategories;",
        engine,
    )

    categories = pd.read_sql(
        "SELECT * FROM dbo.Categories;",
        engine,
    )

    departments = pd.read_sql(
        "SELECT * FROM dbo.Departments;",
        engine,
    )

    print("[5/6] Shipments...")

    shipments = pd.read_sql(
        "SELECT * FROM dbo.Shipments;",
        engine,
    )

    # =========================================================
    # GENERATE
    # =========================================================

    print("[6/6] Generating Returns...")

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

    print(
        f"\nGenerated Returns: "
        f"{len(returns):,}"
    )

    # =========================================================
    # PRE-LOAD VALIDATION
    # =========================================================

    assert returns[
        "ReturnID"
    ].is_unique

    assert returns[
        "OrderItemID"
    ].isin(
        order_items[
            "OrderItemID"
        ]
    ).all()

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

    print(
        "Pre-load validation PASSED."
    )

    # =========================================================
    # LOAD
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        returns,
        "Returns",
    )

    # =========================================================
    # SQL QUALITY CHECKS
    # =========================================================

    with engine.connect() as connection:

        quality = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS ReturnCount,
                    SUM(ReturnQuantity) AS ReturnedUnits,
                    CAST(
                        SUM(RefundAmount)
                        AS DECIMAL(18,2)
                    ) AS RefundValue
                FROM dbo.Returns;
                """
            )
        ).mappings().one()

        excessive_returns = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM
                (
                    SELECT
                        r.OrderItemID,
                        SUM(
                            r.ReturnQuantity
                        ) AS ReturnedQuantity,
                        MAX(
                            oi.Quantity
                        ) AS SoldQuantity

                    FROM dbo.Returns AS r

                    INNER JOIN dbo.OrderItems AS oi
                        ON r.OrderItemID
                         = oi.OrderItemID

                    GROUP BY
                        r.OrderItemID

                    HAVING
                        SUM(
                            r.ReturnQuantity
                        )
                        >
                        MAX(
                            oi.Quantity
                        )
                ) AS x;
                """
            )
        ).scalar_one()

        invalid_dates = connection.execute(
            text(
                """
                SELECT COUNT(*)

                FROM dbo.Returns AS r

                INNER JOIN dbo.OrderItems AS oi
                    ON r.OrderItemID
                     = oi.OrderItemID

                INNER JOIN dbo.Orders AS o
                    ON oi.OrderID
                     = o.OrderID

                WHERE
                    r.ReturnDate
                    <
                    CAST(
                        o.OrderDateTime
                        AS DATE
                    );
                """
            )
        ).scalar_one()

    # =========================================================
    # POST-RETURN COMMERCIAL METRICS
    # =========================================================

    with engine.connect() as connection:

        commercial = connection.execute(
            text(
                """
                WITH ReturnSummary AS
                (
                    SELECT
                        r.OrderItemID,

                        SUM(
                            r.ReturnQuantity
                        ) AS ReturnedQuantity,

                        SUM(
                            r.RefundAmount
                        ) AS ReturnedSalesValue,

                        SUM(
                            r.ReturnQuantity
                            * oi.UnitCost
                        ) AS ReturnedCost

                    FROM dbo.Returns AS r

                    INNER JOIN dbo.OrderItems AS oi
                        ON r.OrderItemID
                         = oi.OrderItemID

                    GROUP BY
                        r.OrderItemID
                )
                SELECT

                    CAST(
                        SUM(
                            oi.NetSalesAmount
                        )
                        AS DECIMAL(18,2)
                    ) AS RevenueBeforeReturns,

                    CAST(
                        SUM(
                            COALESCE(
                                rs.ReturnedSalesValue,
                                0
                            )
                        )
                        AS DECIMAL(18,2)
                    ) AS ReturnedSalesValue,

                    CAST(
                        SUM(
                            oi.NetSalesAmount
                            -
                            COALESCE(
                                rs.ReturnedSalesValue,
                                0
                            )
                        )
                        AS DECIMAL(18,2)
                    ) AS RevenueAfterReturns,

                    CAST(
                        SUM(
                            oi.COGSAmount
                        )
                        AS DECIMAL(18,2)
                    ) AS COGSBeforeReturns,

                    CAST(
                        SUM(
                            COALESCE(
                                rs.ReturnedCost,
                                0
                            )
                        )
                        AS DECIMAL(18,2)
                    ) AS ReturnedCost,

                    CAST(
                        SUM(
                            oi.COGSAmount
                            -
                            COALESCE(
                                rs.ReturnedCost,
                                0
                            )
                        )
                        AS DECIMAL(18,2)
                    ) AS COGSAfterReturns,

                    CAST(
                        SUM(
                            oi.GrossProfitAmount
                        )
                        AS DECIMAL(18,2)
                    ) AS ProfitBeforeReturns,

                    CAST(
                        SUM(
                            (
                                oi.NetSalesAmount
                                -
                                COALESCE(
                                    rs.ReturnedSalesValue,
                                    0
                                )
                            )
                            -
                            (
                                oi.COGSAmount
                                -
                                COALESCE(
                                    rs.ReturnedCost,
                                    0
                                )
                            )
                        )
                        AS DECIMAL(18,2)
                    ) AS ProfitAfterReturns

                FROM dbo.OrderItems AS oi

                LEFT JOIN ReturnSummary AS rs
                    ON oi.OrderItemID
                     = rs.OrderItemID;
                """
            )
        ).mappings().one()

    # =========================================================
    # OUTPUT
    # =========================================================

    print("\nSQL RETURN VALIDATION")
    print("-" * 60)

    print(
        f"Return Records       : "
        f"{quality['ReturnCount']:,}"
    )

    print(
        f"Returned Units       : "
        f"{quality['ReturnedUnits']:,}"
    )

    print(
        f"Refund Value         : "
        f"AED {quality['RefundValue']:,.2f}"
    )

    print(
        f"Excessive Returns    : "
        f"{excessive_returns:,}"
    )

    print(
        f"Invalid Return Dates : "
        f"{invalid_dates:,}"
    )

    print("\nPOST-RETURN COMMERCIAL METRICS")
    print("-" * 60)

    print(
        f"Revenue Before Returns : "
        f"AED {commercial['RevenueBeforeReturns']:,.2f}"
    )

    print(
        f"Returned Sales Value   : "
        f"AED {commercial['ReturnedSalesValue']:,.2f}"
    )

    print(
        f"Revenue After Returns  : "
        f"AED {commercial['RevenueAfterReturns']:,.2f}"
    )

    print(
        f"Profit Before Returns  : "
        f"AED {commercial['ProfitBeforeReturns']:,.2f}"
    )

    print(
        f"Profit After Returns   : "
        f"AED {commercial['ProfitAfterReturns']:,.2f}"
    )

    returned_units = int(
        quality[
            "ReturnedUnits"
        ]
    )

    total_units = int(
        order_items[
            "Quantity"
        ].sum()
    )

    return_rate = (
        returned_units
        / total_units
    )

    revenue_after = float(
        commercial[
            "RevenueAfterReturns"
        ]
    )

    profit_after = float(
        commercial[
            "ProfitAfterReturns"
        ]
    )

    margin_after = (
        profit_after
        / revenue_after
        if revenue_after
        else 0
    )

    print(
        f"Return Rate             : "
        f"{return_rate * 100:.2f}%"
    )

    print(
        f"Post-Return Margin      : "
        f"{margin_after * 100:.2f}%"
    )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert (
        quality[
            "ReturnCount"
        ]
        == len(returns)
    )

    assert excessive_returns == 0
    assert invalid_dates == 0

    print()
    print("=" * 60)
    print(
        "RETURNS LOAD & VALIDATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()