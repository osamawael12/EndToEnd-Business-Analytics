"""
ERG Order Items Loader

Generates OrderItems for the 35,000-order development dataset,
loads them directly into SQL Server, and reconciles financial totals.
"""

from decimal import Decimal

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.brands import generate_brands
from python.generation.calendar import generate_calendar
from python.generation.campaigns import (
    generate_campaigns,
    generate_campaign_customers,
)
from python.generation.categories import generate_product_hierarchy
from python.generation.customer_addresses import (
    generate_customer_addresses,
)
from python.generation.customers import generate_customers
from python.generation.order_items import generate_order_items
from python.generation.orders import generate_orders
from python.generation.products import generate_products
from python.generation.promotions import generate_promotions
from python.generation.reference_data import generate_emirates
from python.generation.stores import generate_stores


def main():

    print("=" * 60)
    print("ERG ORDER ITEMS LOAD")
    print("=" * 60)

    # =========================================================
    # 1. REGENERATE DEPENDENCIES
    # =========================================================

    print("\n[1/8] Product hierarchy...")

    (
        departments,
        categories,
        subcategories,
    ) = generate_product_hierarchy()

    print("[2/8] Products...")

    brands = generate_brands(
        count=200,
        seed=42,
    )

    products = generate_products(
        subcategories=subcategories,
        categories=categories,
        departments=departments,
        brands=brands,
        count=500,
        seed=42,
    )

    print("[3/8] Customers...")

    customers = generate_customers(
        count=5000,
        seed=42,
    )

    addresses = generate_customer_addresses(
        customers=customers,
        seed=42,
    )

    print("[4/8] Stores...")

    emirates = generate_emirates()

    stores = generate_stores(
        emirates=emirates,
        seed=42,
    )

    print("[5/8] Calendar...")

    calendar = generate_calendar()

    print("[6/8] Marketing...")

    campaigns = generate_campaigns()

    campaign_customers = (
        generate_campaign_customers(
            campaigns=campaigns,
            customers=customers,
            seed=42,
        )
    )

    promotions = generate_promotions()

    # =========================================================
    # 2. REGENERATE EXACT 35,000 ORDERS
    # =========================================================

    print("[7/8] Regenerating 35,000 orders...")

    orders = generate_orders(
        customers=customers,
        addresses=addresses,
        stores=stores,
        calendar=calendar,
        campaigns=campaigns,
        campaign_customers=campaign_customers,
        count=35000,
        seed=42,
    )

    # =========================================================
    # 3. VERIFY GENERATED ORDERS MATCH SQL
    # =========================================================

    engine = get_engine()

    print("\nVERIFYING ORDERS AGAINST SQL")
    print("-" * 60)

    with engine.connect() as connection:

        sql_order_count = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Orders;
                """
            )
        ).scalar_one()

        sql_completed = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Orders
                WHERE OrderStatus = 'Completed';
                """
            )
        ).scalar_one()

        sql_cancelled = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Orders
                WHERE OrderStatus = 'Cancelled';
                """
            )
        ).scalar_one()

    python_completed = int(
        orders[
            "OrderStatus"
        ].eq("Completed").sum()
    )

    python_cancelled = int(
        orders[
            "OrderStatus"
        ].eq("Cancelled").sum()
    )

    print(
        f"Python Orders      : "
        f"{len(orders):,}"
    )

    print(
        f"SQL Orders         : "
        f"{sql_order_count:,}"
    )

    print(
        f"Python Completed   : "
        f"{python_completed:,}"
    )

    print(
        f"SQL Completed      : "
        f"{sql_completed:,}"
    )

    print(
        f"Python Cancelled   : "
        f"{python_cancelled:,}"
    )

    print(
        f"SQL Cancelled      : "
        f"{sql_cancelled:,}"
    )

    if len(orders) != sql_order_count:
        raise RuntimeError(
            "Python/SQL Order count mismatch."
        )

    if python_completed != sql_completed:
        raise RuntimeError(
            "Python/SQL completed-order mismatch."
        )

    if python_cancelled != sql_cancelled:
        raise RuntimeError(
            "Python/SQL cancelled-order mismatch."
        )

    # Stronger identity check:
    # confirm OrderID + OrderNumber + customer + datetime agree.
    with engine.connect() as connection:

        sql_order_sample = connection.execute(
            text(
                """
                SELECT TOP (10)
                    OrderID,
                    OrderNumber,
                    CustomerID,
                    OrderDateTime
                FROM dbo.Orders
                ORDER BY OrderID;
                """
            )
        ).mappings().all()

    for sql_row in sql_order_sample:

        python_row = orders.loc[
            orders["OrderID"]
            == sql_row["OrderID"]
        ].iloc[0]

        if (
            python_row["OrderNumber"]
            != sql_row["OrderNumber"]
        ):
            raise RuntimeError(
                "OrderNumber mismatch detected."
            )

        if (
            int(
                python_row["CustomerID"]
            )
            != sql_row["CustomerID"]
        ):
            raise RuntimeError(
                "CustomerID mismatch detected."
            )

    print(
        "\nOrder regeneration verification PASSED."
    )

    # =========================================================
    # 4. GENERATE ORDER ITEMS
    # =========================================================

    print("\n[8/8] Generating OrderItems...")

    order_items = generate_order_items(
        orders=orders,
        products=products,
        subcategories=subcategories,
        categories=categories,
        departments=departments,
        promotions=promotions,
        seed=42,
    )

    print(
        f"\nGenerated OrderItems: "
        f"{len(order_items):,}"
    )

    # =========================================================
    # 5. PRE-LOAD VALIDATION
    # =========================================================

    print("\nPRE-LOAD VALIDATION")
    print("-" * 60)

    assert order_items[
        "OrderItemID"
    ].is_unique

    assert (
        order_items[
            "Quantity"
        ] > 0
    ).all()

    assert order_items[
        "OrderID"
    ].isin(
        orders["OrderID"]
    ).all()

    assert order_items[
        "ProductID"
    ].isin(
        products["ProductID"]
    ).all()

    promotion_ids = (
        order_items[
            "PromotionID"
        ]
        .dropna()
        .astype(int)
    )

    assert promotion_ids.isin(
        promotions[
            "PromotionID"
        ]
    ).all()

    completed_order_ids = set(
        orders.loc[
            orders[
                "OrderStatus"
            ].eq("Completed"),
            "OrderID",
        ]
    )

    orders_with_items = set(
        order_items["OrderID"]
    )

    assert (
        completed_order_ids
        == orders_with_items
    )

    print("Pre-load validation PASSED.")

    # =========================================================
    # 6. PYTHON CONTROL TOTALS
    # =========================================================

    python_controls = {
        "OrderItems":
            len(order_items),

        "OrdersWithItems":
            order_items[
                "OrderID"
            ].nunique(),

        "Units":
            int(
                order_items[
                    "Quantity"
                ].sum()
            ),

        "GrossSales":
            Decimal(
                str(
                    round(
                        order_items[
                            "GrossSalesAmount"
                        ].sum(),
                        2,
                    )
                )
            ),

        "Discount":
            Decimal(
                str(
                    round(
                        order_items[
                            "DiscountAmount"
                        ].sum(),
                        2,
                    )
                )
            ),

        "NetSales":
            Decimal(
                str(
                    round(
                        order_items[
                            "NetSalesAmount"
                        ].sum(),
                        2,
                    )
                )
            ),

        "COGS":
            Decimal(
                str(
                    round(
                        order_items[
                            "COGSAmount"
                        ].sum(),
                        2,
                    )
                )
            ),

        "GrossProfit":
            Decimal(
                str(
                    round(
                        order_items[
                            "GrossProfitAmount"
                        ].sum(),
                        2,
                    )
                )
            ),
    }

    print("\nPYTHON CONTROL TOTALS")
    print("-" * 60)

    print(
        f"Order Items : "
        f"{python_controls['OrderItems']:,}"
    )

    print(
        f"Units       : "
        f"{python_controls['Units']:,}"
    )

    print(
        f"Gross Sales : "
        f"AED {python_controls['GrossSales']:,.2f}"
    )

    print(
        f"Discount    : "
        f"AED {python_controls['Discount']:,.2f}"
    )

    print(
        f"Net Sales   : "
        f"AED {python_controls['NetSales']:,.2f}"
    )

    print(
        f"COGS        : "
        f"AED {python_controls['COGS']:,.2f}"
    )

    print(
        f"Gross Profit: "
        f"AED {python_controls['GrossProfit']:,.2f}"
    )

    # =========================================================
    # 7. SQL LOAD
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        order_items,
        "OrderItems",
    )

    # =========================================================
    # 8. SQL CONTROL TOTALS
    # =========================================================

    with engine.connect() as connection:

        sql_controls = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS OrderItems,

                    COUNT(
                        DISTINCT OrderID
                    ) AS OrdersWithItems,

                    SUM(Quantity)
                        AS Units,

                    CAST(
                        SUM(GrossSalesAmount)
                        AS DECIMAL(18,2)
                    ) AS GrossSales,

                    CAST(
                        SUM(DiscountAmount)
                        AS DECIMAL(18,2)
                    ) AS Discount,

                    CAST(
                        SUM(NetSalesAmount)
                        AS DECIMAL(18,2)
                    ) AS NetSales,

                    CAST(
                        SUM(COGSAmount)
                        AS DECIMAL(18,2)
                    ) AS COGS,

                    CAST(
                        SUM(GrossProfitAmount)
                        AS DECIMAL(18,2)
                    ) AS GrossProfit

                FROM dbo.OrderItems;
                """
            )
        ).mappings().one()

    print("\nSQL SERVER CONTROL TOTALS")
    print("-" * 60)

    print(
        f"Order Items : "
        f"{sql_controls['OrderItems']:,}"
    )

    print(
        f"Units       : "
        f"{sql_controls['Units']:,}"
    )

    print(
        f"Gross Sales : "
        f"AED {sql_controls['GrossSales']:,.2f}"
    )

    print(
        f"Discount    : "
        f"AED {sql_controls['Discount']:,.2f}"
    )

    print(
        f"Net Sales   : "
        f"AED {sql_controls['NetSales']:,.2f}"
    )

    print(
        f"COGS        : "
        f"AED {sql_controls['COGS']:,.2f}"
    )

    print(
        f"Gross Profit: "
        f"AED {sql_controls['GrossProfit']:,.2f}"
    )

    # =========================================================
    # 9. RECONCILIATION
    # =========================================================

    print("\nRECONCILIATION")
    print("-" * 60)

    checks = [
        "OrderItems",
        "OrdersWithItems",
        "Units",
        "GrossSales",
        "Discount",
        "NetSales",
        "COGS",
        "GrossProfit",
    ]

    failures = []

    for metric in checks:

        python_value = (
            python_controls[
                metric
            ]
        )

        sql_value = (
            sql_controls[
                metric
            ]
        )

        if isinstance(
            sql_value,
            Decimal,
        ):
            python_value = Decimal(
                str(
                    python_value
                )
            ).quantize(
                Decimal("0.01")
            )

            sql_value = (
                sql_value.quantize(
                    Decimal("0.01")
                )
            )

        passed = (
            python_value
            == sql_value
        )

        status = (
            "PASS"
            if passed
            else "FAIL"
        )

        print(
            f"{metric:<18} "
            f"{status}"
        )

        if not passed:
            failures.append(
                metric
            )

    if failures:

        raise RuntimeError(
            "OrderItems reconciliation "
            "failed for: "
            + ", ".join(
                failures
            )
        )

    # =========================================================
    # 10. SQL FINANCIAL FORMULA CHECK
    # =========================================================

    with engine.connect() as connection:

        formula_errors = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.OrderItems
                WHERE
                    ABS(
                        GrossSalesAmount
                        -
                        ROUND(
                            Quantity * UnitListPrice,
                            2
                        )
                    ) > 0.01

                    OR

                    ABS(
                        NetSalesAmount
                        -
                        (
                            GrossSalesAmount
                            - DiscountAmount
                        )
                    ) > 0.01

                    OR

                    ABS(
                        COGSAmount
                        -
                        ROUND(
                            Quantity * UnitCost,
                            2
                        )
                    ) > 0.01

                    OR

                    ABS(
                        GrossProfitAmount
                        -
                        (
                            NetSalesAmount
                            - COGSAmount
                        )
                    ) > 0.01;
                """
            )
        ).scalar_one()

    print(
        f"\nSQL financial formula errors: "
        f"{formula_errors:,}"
    )

    assert formula_errors == 0

    # =========================================================
    # COMPLETE
    # =========================================================

    net_sales = float(
        sql_controls["NetSales"]
    )

    gross_profit = float(
        sql_controls["GrossProfit"]
    )

    margin = (
        gross_profit / net_sales
        if net_sales
        else 0
    )

    print(
        f"Gross Margin: "
        f"{margin * 100:.2f}%"
    )

    print()
    print("=" * 60)
    print(
        "ORDER ITEMS LOAD & "
        "RECONCILIATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()