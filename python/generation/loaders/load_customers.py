from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.customers import generate_customers
from python.generation.customer_addresses import (
    generate_customer_addresses,
)


def main():

    print("=" * 60)
    print("ERG CUSTOMERS LOAD")
    print("=" * 60)

    # Generate customers
    customers = generate_customers(
        count=5000,
        seed=42,
    )

    # Generate addresses BEFORE removing helper column
    addresses = generate_customer_addresses(
        customers=customers,
        seed=42,
    )

    # _HomeEmirateID is generation-only
    customers_sql = customers.drop(
        columns=["_HomeEmirateID"]
    )

    print("\nGENERATED DATA")
    print("-" * 60)

    print(
        f"Customers  : {len(customers_sql):,}"
    )

    print(
        f"Addresses  : {len(addresses):,}"
    )

    # =========================================================
    # VALIDATION
    # =========================================================

    assert customers_sql[
        "CustomerID"
    ].is_unique

    assert customers_sql[
        "CustomerNumber"
    ].is_unique

    assert addresses[
        "AddressID"
    ].is_unique

    assert addresses[
        "CustomerID"
    ].isin(
        customers_sql["CustomerID"]
    ).all()

    assert addresses[
        "EmirateID"
    ].isin(
        range(1, 8)
    ).all()

    loyalty = customers_sql[
        customers_sql[
            "LoyaltyJoinDate"
        ].notna()
    ]

    assert (
        loyalty["LoyaltyJoinDate"]
        >= loyalty["JoinDate"]
    ).all()

    non_members = customers_sql[
        ~customers_sql[
            "IsLoyaltyMember"
        ]
    ]

    assert non_members[
        "LoyaltyJoinDate"
    ].isna().all()

    default_counts = (
        addresses
        .groupby("CustomerID")[
            "IsDefault"
        ]
        .sum()
    )

    assert (
        default_counts == 1
    ).all()

    print(
        "\nPre-load validation PASSED."
    )

    # =========================================================
    # LOAD SQL
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    # Parent
    load_dataframe(
        customers_sql,
        "Customers",
    )

    # Child
    load_dataframe(
        addresses,
        "CustomerAddresses",
    )

    # =========================================================
    # SQL VERIFICATION
    # =========================================================

    engine = get_engine()

    with engine.connect() as connection:

        result = connection.execute(
            text(
                """
                SELECT
                    (
                        SELECT COUNT(*)
                        FROM dbo.Customers
                    ) AS CustomerCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CustomerAddresses
                    ) AS AddressCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.Customers
                        WHERE IsLoyaltyMember = 1
                    ) AS LoyaltyCount;
                """
            )
        ).mappings().one()

        invalid_fk = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.CustomerAddresses AS a

                LEFT JOIN dbo.Customers AS c
                    ON a.CustomerID
                     = c.CustomerID

                WHERE c.CustomerID IS NULL;
                """
            )
        ).scalar_one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Customers          : "
        f"{result['CustomerCount']:,}"
    )

    print(
        f"Addresses          : "
        f"{result['AddressCount']:,}"
    )

    print(
        f"Loyalty Customers  : "
        f"{result['LoyaltyCount']:,}"
    )

    print(
        f"Invalid Address FK : "
        f"{invalid_fk:,}"
    )

    assert (
        result["CustomerCount"]
        == 5000
    )

    assert (
        result["AddressCount"]
        == len(addresses)
    )

    assert invalid_fk == 0

    print(
        "\nCustomers load PASSED."
    )


if __name__ == "__main__":
    main()