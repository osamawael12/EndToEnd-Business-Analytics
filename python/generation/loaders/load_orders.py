"""
ERG Orders Loader
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe

from python.generation.calendar import generate_calendar
from python.generation.campaigns import (
    generate_campaigns,
    generate_campaign_customers,
)
from python.generation.customer_addresses import (
    generate_customer_addresses,
)
from python.generation.customers import generate_customers
from python.generation.orders import generate_orders
from python.generation.reference_data import generate_emirates
from python.generation.stores import generate_stores


def main():

    print("=" * 60)
    print("ERG ORDERS LOAD")
    print("=" * 60)

    # =========================================================
    # REPRODUCE DEPENDENCIES
    # =========================================================

    customers = generate_customers(
        count=5000,
        seed=42,
    )

    addresses = generate_customer_addresses(
        customers=customers,
        seed=42,
    )

    emirates = generate_emirates()

    stores = generate_stores(
        emirates=emirates,
        seed=42,
    )

    calendar = generate_calendar()

    campaigns = generate_campaigns()

    campaign_customers = (
        generate_campaign_customers(
            campaigns=campaigns,
            customers=customers,
            seed=42,
        )
    )

    # =========================================================
    # GENERATE ORDERS
    # =========================================================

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

    print("\nGENERATED DATA")
    print("-" * 60)

    print(
        f"Orders: {len(orders):,}"
    )

    # =========================================================
    # PRE-LOAD VALIDATION
    # =========================================================

    assert len(orders) == 35000

    assert orders[
        "OrderID"
    ].is_unique

    assert orders[
        "OrderNumber"
    ].is_unique

    assert orders[
        "CustomerID"
    ].isin(
        customers["CustomerID"]
    ).all()

    assert orders[
        "ChannelID"
    ].isin(
        [1, 2]
    ).all()

    assert orders[
        "BillingEmirateID"
    ].isin(
        range(1, 8)
    ).all()

    # ---------------------------------------------------------
    # Customer temporal validation
    # ---------------------------------------------------------

    customer_dates = orders.merge(
        customers[
            [
                "CustomerID",
                "JoinDate",
            ]
        ],
        on="CustomerID",
        how="left",
        validate="many_to_one",
    )

    invalid_customer_dates = (
        customer_dates[
            "OrderDateTime"
        ].dt.date
        <
        customer_dates[
            "JoinDate"
        ]
    ).sum()

    assert invalid_customer_dates == 0

    # ---------------------------------------------------------
    # Channel rules
    # ---------------------------------------------------------

    ecommerce = orders[
        orders["ChannelID"] == 2
    ]

    store_orders = orders[
        orders["ChannelID"] == 1
    ]

    assert ecommerce[
        "StoreID"
    ].isna().all()

    assert ecommerce[
        "ShippingAddressID"
    ].notna().all()

    assert store_orders[
        "StoreID"
    ].notna().all()

    assert store_orders[
        "ShippingAddressID"
    ].isna().all()

    # ---------------------------------------------------------
    # Optional FK validation
    # ---------------------------------------------------------

    store_ids = set(
        stores["StoreID"]
    )

    assert store_orders[
        "StoreID"
    ].isin(
        store_ids
    ).all()

    address_ids = set(
        addresses["AddressID"]
    )

    assert ecommerce[
        "ShippingAddressID"
    ].isin(
        address_ids
    ).all()

    attributed = orders[
        "CampaignID"
    ].dropna()

    if not attributed.empty:

        assert attributed.astype(
            int
        ).isin(
            campaigns[
                "CampaignID"
            ]
        ).all()

    print(
        "Pre-load validation PASSED."
    )

    # =========================================================
    # CHECK SQL DEPENDENCIES
    # =========================================================

    engine = get_engine()

    with engine.connect() as connection:

        sql_counts = connection.execute(
            text(
                """
                SELECT
                    (
                        SELECT COUNT(*)
                        FROM dbo.Customers
                    ) AS Customers,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CustomerAddresses
                    ) AS Addresses,

                    (
                        SELECT COUNT(*)
                        FROM dbo.Stores
                    ) AS Stores,

                    (
                        SELECT COUNT(*)
                        FROM dbo.SalesChannels
                    ) AS Channels,

                    (
                        SELECT COUNT(*)
                        FROM dbo.MarketingCampaigns
                    ) AS Campaigns;
                """
            )
        ).mappings().one()

    print("\nSQL DEPENDENCIES")
    print("-" * 60)

    for key, value in sql_counts.items():
        print(
            f"{key:<15}: {value:,}"
        )

    if sql_counts["Customers"] != 5000:
        raise RuntimeError(
            "Expected 5,000 SQL customers."
        )

    if sql_counts["Stores"] != 70:
        raise RuntimeError(
            "Expected 70 SQL stores."
        )

    if sql_counts["Channels"] != 2:
        raise RuntimeError(
            "Expected 2 SQL sales channels."
        )

    if sql_counts["Campaigns"] != 13:
        raise RuntimeError(
            "Expected 13 SQL campaigns."
        )

    # =========================================================
    # LOAD SQL SERVER
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        orders,
        "Orders",
    )

    # =========================================================
    # SQL VERIFICATION
    # =========================================================

    with engine.connect() as connection:

        result = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS OrderCount,

                    COUNT(
                        DISTINCT OrderNumber
                    ) AS UniqueOrderNumbers,

                    SUM(
                        CASE
                            WHEN ChannelID = 1
                            THEN 1
                            ELSE 0
                        END
                    ) AS StoreOrders,

                    SUM(
                        CASE
                            WHEN ChannelID = 2
                            THEN 1
                            ELSE 0
                        END
                    ) AS EcommerceOrders,

                    SUM(
                        CASE
                            WHEN OrderStatus = 'Completed'
                            THEN 1
                            ELSE 0
                        END
                    ) AS CompletedOrders,

                    SUM(
                        CASE
                            WHEN OrderStatus = 'Cancelled'
                            THEN 1
                            ELSE 0
                        END
                    ) AS CancelledOrders,

                    MIN(OrderDateTime)
                        AS FirstOrder,

                    MAX(OrderDateTime)
                        AS LastOrder

                FROM dbo.Orders;
                """
            )
        ).mappings().one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Orders           : "
        f"{result['OrderCount']:,}"
    )

    print(
        f"Unique Numbers   : "
        f"{result['UniqueOrderNumbers']:,}"
    )

    print(
        f"Store Orders     : "
        f"{result['StoreOrders']:,}"
    )

    print(
        f"E-commerce Orders: "
        f"{result['EcommerceOrders']:,}"
    )

    print(
        f"Completed        : "
        f"{result['CompletedOrders']:,}"
    )

    print(
        f"Cancelled        : "
        f"{result['CancelledOrders']:,}"
    )

    print(
        f"First Order      : "
        f"{result['FirstOrder']}"
    )

    print(
        f"Last Order       : "
        f"{result['LastOrder']}"
    )

    assert (
        result["OrderCount"]
        == 35000
    )

    assert (
        result["UniqueOrderNumbers"]
        == 35000
    )

    assert (
        result["StoreOrders"]
        + result["EcommerceOrders"]
        == 35000
    )

    assert (
        result["CompletedOrders"]
        + result["CancelledOrders"]
        == 35000
    )

    print(
        "\nOrders load PASSED."
    )


if __name__ == "__main__":
    main()