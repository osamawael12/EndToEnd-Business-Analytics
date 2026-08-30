"""
ERG Order Items Generation Test
"""

from decimal import Decimal, ROUND_HALF_UP

from python.generation.brands import generate_brands
from python.generation.calendar import generate_calendar
from python.generation.campaigns import (
    generate_campaigns,
    generate_campaign_customers,
)
from python.generation.categories import (
    generate_product_hierarchy,
)
from python.generation.customer_addresses import (
    generate_customer_addresses,
)
from python.generation.customers import (
    generate_customers,
)
from python.generation.order_items import (
    generate_order_items,
)
from python.generation.orders import (
    generate_orders,
)
from python.generation.products import (
    generate_products,
)
from python.generation.promotions import (
    generate_promotions,
)
from python.generation.reference_data import (
    generate_emirates,
)
from python.generation.stores import (
    generate_stores,
)


def money(value) -> float:

    return float(
        Decimal(
            str(value)
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )


def main():

    print("=" * 60)
    print(
        "ERG ORDER ITEMS GENERATION TEST"
    )
    print("=" * 60)

    # =========================================================
    # GENERATION
    # =========================================================

    print(
        "\n[1/8] Generating product hierarchy..."
    )

    (
        departments,
        categories,
        subcategories,
    ) = generate_product_hierarchy()

    print(
        "[2/8] Generating products..."
    )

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

    print(
        "[3/8] Generating customers..."
    )

    customers = generate_customers(
        count=5000,
        seed=42,
    )

    addresses = (
        generate_customer_addresses(
            customers=customers,
            seed=42,
        )
    )

    print(
        "[4/8] Generating stores..."
    )

    emirates = generate_emirates()

    stores = generate_stores(
        emirates=emirates,
        seed=42,
    )

    print(
        "[5/8] Generating calendar..."
    )

    calendar = generate_calendar()

    print(
        "[6/8] Generating marketing data..."
    )

    campaigns = generate_campaigns()

    campaign_customers = (
        generate_campaign_customers(
            campaigns=campaigns,
            customers=customers,
            seed=42,
        )
    )

    promotions = (
        generate_promotions()
    )

    print(
        "[7/8] Generating 2,000 test orders..."
    )

    orders = generate_orders(
        customers=customers,
        addresses=addresses,
        stores=stores,
        calendar=calendar,
        campaigns=campaigns,
        campaign_customers=(
            campaign_customers
        ),
        count=2000,
        seed=42,
    )

    print(
        "[8/8] Generating order items..."
    )

    order_items = generate_order_items(
        orders=orders,
        products=products,
        subcategories=subcategories,
        categories=categories,
        departments=departments,
        promotions=promotions,
        seed=42,
    )

    # =========================================================
    # BASIC VALIDATION
    # =========================================================

    completed_orders_count = (
        orders[
            "OrderStatus"
        ]
        .eq("Completed")
        .sum()
    )

    invalid_quantity = (
        order_items[
            "Quantity"
        ]
        .le(0)
        .sum()
    )

    invalid_discount = (
        (
            order_items[
                "DiscountRate"
            ] < 0
        )
        |
        (
            order_items[
                "DiscountRate"
            ] > 1
        )
    ).sum()

    negative_profit = (
        order_items[
            "GrossProfitAmount"
        ]
        .lt(0)
        .sum()
    )

    print("\nBASIC VALIDATION")
    print("-" * 60)

    print(
        f"Orders generated      : "
        f"{len(orders):,}"
    )

    print(
        f"Completed orders       : "
        f"{completed_orders_count:,}"
    )

    print(
        f"Order Items            : "
        f"{len(order_items):,}"
    )

    print(
        f"Orders with items      : "
        f"{order_items['OrderID'].nunique():,}"
    )

    print(
        f"Unique OrderItem IDs   : "
        f"{order_items['OrderItemID'].is_unique}"
    )

    print(
        f"Invalid quantities     : "
        f"{invalid_quantity:,}"
    )

    print(
        f"Invalid discounts      : "
        f"{invalid_discount:,}"
    )

    print(
        f"Negative profit lines  : "
        f"{negative_profit:,}"
    )

    # =========================================================
    # FOREIGN KEYS
    # =========================================================

    invalid_order_fk = (
        ~order_items[
            "OrderID"
        ].isin(
            orders[
                "OrderID"
            ]
        )
    ).sum()

    invalid_product_fk = (
        ~order_items[
            "ProductID"
        ].isin(
            products[
                "ProductID"
            ]
        )
    ).sum()

    promotion_ids = (
        order_items[
            "PromotionID"
        ]
        .dropna()
        .astype(int)
    )

    invalid_promotion_fk = (
        ~promotion_ids.isin(
            promotions[
                "PromotionID"
            ]
        )
    ).sum()

    print(
        "\nFOREIGN KEY VALIDATION"
    )

    print("-" * 60)

    print(
        f"Invalid Order FK       : "
        f"{invalid_order_fk:,}"
    )

    print(
        f"Invalid Product FK     : "
        f"{invalid_product_fk:,}"
    )

    print(
        f"Invalid Promotion FK   : "
        f"{invalid_promotion_fk:,}"
    )

    # =========================================================
    # EXPECTED FINANCIAL VALUES
    # =========================================================

    expected_gross = (
        order_items.apply(
            lambda row: money(
                Decimal(
                    str(
                        row[
                            "Quantity"
                        ]
                    )
                )
                *
                Decimal(
                    str(
                        row[
                            "UnitListPrice"
                        ]
                    )
                )
            ),
            axis=1,
        )
    )

    expected_discount = (
        order_items.apply(
            lambda row: money(
                Decimal(
                    str(
                        row[
                            "GrossSalesAmount"
                        ]
                    )
                )
                *
                Decimal(
                    str(
                        row[
                            "DiscountRate"
                        ]
                    )
                )
            ),
            axis=1,
        )
    )

    expected_net = (
        order_items.apply(
            lambda row: money(
                Decimal(
                    str(
                        row[
                            "GrossSalesAmount"
                        ]
                    )
                )
                -
                Decimal(
                    str(
                        row[
                            "DiscountAmount"
                        ]
                    )
                )
            ),
            axis=1,
        )
    )

    expected_cogs = (
        order_items.apply(
            lambda row: money(
                Decimal(
                    str(
                        row[
                            "Quantity"
                        ]
                    )
                )
                *
                Decimal(
                    str(
                        row[
                            "UnitCost"
                        ]
                    )
                )
            ),
            axis=1,
        )
    )

    expected_profit = (
        order_items.apply(
            lambda row: money(
                Decimal(
                    str(
                        row[
                            "NetSalesAmount"
                        ]
                    )
                )
                -
                Decimal(
                    str(
                        row[
                            "COGSAmount"
                        ]
                    )
                )
            ),
            axis=1,
        )
    )

    # =========================================================
    # FINANCIAL COMPARISON
    # =========================================================

    gross_error_mask = (
        order_items[
            "GrossSalesAmount"
        ]
        != expected_gross
    )

    discount_error_mask = (
        order_items[
            "DiscountAmount"
        ]
        != expected_discount
    )

    net_error_mask = (
        order_items[
            "NetSalesAmount"
        ]
        != expected_net
    )

    cogs_error_mask = (
        order_items[
            "COGSAmount"
        ]
        != expected_cogs
    )

    profit_error_mask = (
        order_items[
            "GrossProfitAmount"
        ]
        != expected_profit
    )

    gross_errors = int(
        gross_error_mask.sum()
    )

    discount_errors = int(
        discount_error_mask.sum()
    )

    net_errors = int(
        net_error_mask.sum()
    )

    cogs_errors = int(
        cogs_error_mask.sum()
    )

    profit_errors = int(
        profit_error_mask.sum()
    )

    print(
        "\nFINANCIAL VALIDATION"
    )

    print("-" * 60)

    print(
        f"Gross mismatches       : "
        f"{gross_errors:,}"
    )

    print(
        f"Discount mismatches    : "
        f"{discount_errors:,}"
    )

    print(
        f"Net mismatches         : "
        f"{net_errors:,}"
    )

    print(
        f"COGS mismatches        : "
        f"{cogs_errors:,}"
    )

    print(
        f"Profit mismatches      : "
        f"{profit_errors:,}"
    )

    # =========================================================
    # DEBUG
    # =========================================================

    if discount_errors > 0:

        debug = (
            order_items.loc[
                discount_error_mask,
                [
                    "OrderItemID",
                    "GrossSalesAmount",
                    "DiscountRate",
                    "DiscountAmount",
                ],
            ]
            .copy()
        )

        debug[
            "ExpectedDiscount"
        ] = expected_discount.loc[
            debug.index
        ]

        debug[
            "Difference"
        ] = (
            debug[
                "DiscountAmount"
            ]
            -
            debug[
                "ExpectedDiscount"
            ]
        )

        print(
            "\nDISCOUNT MISMATCH SAMPLE"
        )

        print("-" * 60)

        print(
            debug
            .head(20)
            .to_string(
                index=False
            )
        )

    # =========================================================
    # ORDER COVERAGE
    # =========================================================

    completed_order_ids = set(
        orders.loc[
            orders[
                "OrderStatus"
            ].eq(
                "Completed"
            ),
            "OrderID",
        ]
    )

    cancelled_order_ids = set(
        orders.loc[
            orders[
                "OrderStatus"
            ].eq(
                "Cancelled"
            ),
            "OrderID",
        ]
    )

    orders_with_items = set(
        order_items[
            "OrderID"
        ]
    )

    missing_completed = (
        completed_order_ids
        - orders_with_items
    )

    cancelled_with_items = (
        cancelled_order_ids
        & orders_with_items
    )

    print("\nORDER COVERAGE")
    print("-" * 60)

    print(
        f"Completed without items: "
        f"{len(missing_completed):,}"
    )

    print(
        f"Cancelled with items   : "
        f"{len(cancelled_with_items):,}"
    )

    # =========================================================
    # TEMPORAL VALIDATION
    # =========================================================

    temporal = (
        order_items[
            [
                "OrderItemID",
                "OrderID",
                "ProductID",
            ]
        ]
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
        .merge(
            products[
                [
                    "ProductID",
                    "LaunchDate",
                    "DiscontinuedDate",
                ]
            ],
            on="ProductID",
            how="left",
            validate="many_to_one",
        )
    )

    temporal[
        "OrderDate"
    ] = pd_to_date(
        temporal[
            "OrderDateTime"
        ]
    )

    temporal[
        "LaunchDateCheck"
    ] = pd_to_date(
        temporal[
            "LaunchDate"
        ]
    )

    invalid_launch = (
        temporal[
            "OrderDate"
        ]
        <
        temporal[
            "LaunchDateCheck"
        ]
    ).sum()

    discontinued = temporal[
        temporal[
            "DiscontinuedDate"
        ].notna()
    ].copy()

    if discontinued.empty:

        invalid_discontinued = 0

    else:

        discontinued[
            "DiscontinuedDateCheck"
        ] = pd_to_date(
            discontinued[
                "DiscontinuedDate"
            ]
        )

        invalid_discontinued = (
            discontinued[
                "OrderDate"
            ]
            >
            discontinued[
                "DiscontinuedDateCheck"
            ]
        ).sum()

    print(
        "\nTEMPORAL VALIDATION"
    )

    print("-" * 60)

    print(
        f"Sales before launch    : "
        f"{invalid_launch:,}"
    )

    print(
        f"Sales after discontinue: "
        f"{invalid_discontinued:,}"
    )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert len(
        order_items
    ) > 0

    assert order_items[
        "OrderItemID"
    ].is_unique

    assert invalid_quantity == 0
    assert invalid_discount == 0

    assert invalid_order_fk == 0
    assert invalid_product_fk == 0
    assert invalid_promotion_fk == 0

    assert gross_errors == 0
    assert discount_errors == 0
    assert net_errors == 0
    assert cogs_errors == 0
    assert profit_errors == 0

    assert len(
        missing_completed
    ) == 0

    assert len(
        cancelled_with_items
    ) == 0

    assert invalid_launch == 0

    assert (
        invalid_discontinued
        == 0
    )

    # =========================================================
    # TOTALS
    # =========================================================

    gross_sales_total = (
        order_items[
            "GrossSalesAmount"
        ].sum()
    )

    discount_total = (
        order_items[
            "DiscountAmount"
        ].sum()
    )

    net_sales_total = (
        order_items[
            "NetSalesAmount"
        ].sum()
    )

    cogs_total = (
        order_items[
            "COGSAmount"
        ].sum()
    )

    gross_profit_total = (
        order_items[
            "GrossProfitAmount"
        ].sum()
    )

    margin = (
        gross_profit_total
        / net_sales_total
        if net_sales_total
        else 0
    )

    print(
        "\nTEST DATA FINANCIAL TOTALS"
    )

    print("-" * 60)

    print(
        f"Gross Sales : "
        f"AED {gross_sales_total:,.2f}"
    )

    print(
        f"Discount    : "
        f"AED {discount_total:,.2f}"
    )

    print(
        f"Net Sales   : "
        f"AED {net_sales_total:,.2f}"
    )

    print(
        f"COGS        : "
        f"AED {cogs_total:,.2f}"
    )

    print(
        f"Gross Profit: "
        f"AED {gross_profit_total:,.2f}"
    )

    print(
        f"Gross Margin: "
        f"{margin * 100:.2f}%"
    )

    print()

    print("=" * 60)
    print(
        "ORDER ITEMS TEST PASSED"
    )
    print("=" * 60)


def pd_to_date(series):
    """
    Convert a pandas Series to Python date values.
    Import stays local so the test remains explicit.
    """
    import pandas as pd

    return pd.to_datetime(
        series
    ).dt.date


if __name__ == "__main__":
    main()