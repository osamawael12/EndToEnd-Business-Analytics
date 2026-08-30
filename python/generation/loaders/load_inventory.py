"""
ERG Inventory Snapshots Loader
"""

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.inventory import (
    generate_inventory_snapshots,
)


def main():

    print("=" * 60)
    print("ERG INVENTORY LOAD")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ DEPENDENCIES
    # =========================================================

    print("\n[1/5] Reading Products...")

    products = pd.read_sql(
        "SELECT * FROM dbo.Products;",
        engine,
    )

    print("[2/5] Reading Stores...")

    stores = pd.read_sql(
        "SELECT * FROM dbo.Stores;",
        engine,
    )

    print("[3/5] Reading Warehouses...")

    warehouses = pd.read_sql(
        "SELECT * FROM dbo.Warehouses;",
        engine,
    )

    print("[4/5] Reading Sales...")

    orders = pd.read_sql(
        """
        SELECT
            OrderID,
            OrderDateTime,
            ChannelID,
            StoreID
        FROM dbo.Orders
        WHERE OrderStatus = 'Completed';
        """,
        engine,
    )

    order_items = pd.read_sql(
        """
        SELECT
            OrderID,
            ProductID,
            Quantity
        FROM dbo.OrderItems;
        """,
        engine,
    )

    # =========================================================
    # GENERATE
    # =========================================================

    print(
        "[5/5] Generating InventorySnapshots..."
    )

    inventory = generate_inventory_snapshots(
        products=products,
        stores=stores,
        warehouses=warehouses,
        orders=orders,
        order_items=order_items,
        seed=42,
    )

    print(
        f"\nGenerated Inventory Rows: "
        f"{len(inventory):,}"
    )

    # Remove test-only helper if present
    if "LocationKey" in inventory.columns:
        inventory = inventory.drop(
            columns=["LocationKey"]
        )

    # =========================================================
    # PRE-LOAD VALIDATION
    # =========================================================

    print("\nPRE-LOAD VALIDATION")
    print("-" * 60)

    assert inventory[
        "InventorySnapshotID"
    ].is_unique

    assert (
        inventory[
            "OnHandQuantity"
        ] >= 0
    ).all()

    assert (
        inventory[
            "ReservedQuantity"
        ] >= 0
    ).all()

    assert (
        inventory[
            "AvailableQuantity"
        ] >= 0
    ).all()

    assert (
        inventory[
            "AvailableQuantity"
        ]
        ==
        (
            inventory[
                "OnHandQuantity"
            ]
            -
            inventory[
                "ReservedQuantity"
            ]
        )
    ).all()

    valid_location = (
        (
            inventory[
                "StoreID"
            ].notna()
            &
            inventory[
                "WarehouseID"
            ].isna()
        )
        |
        (
            inventory[
                "StoreID"
            ].isna()
            &
            inventory[
                "WarehouseID"
            ].notna()
        )
    )

    assert valid_location.all()

    assert inventory[
        "ProductID"
    ].isin(
        products["ProductID"]
    ).all()

    print("Pre-load validation PASSED.")

    # =========================================================
    # PYTHON CONTROLS
    # =========================================================

    python_rows = len(
        inventory
    )

    python_products = (
        inventory[
            "ProductID"
        ].nunique()
    )

    python_dates = (
        inventory[
            "SnapshotDate"
        ].nunique()
    )

    python_stockouts = int(
        (
            inventory[
                "AvailableQuantity"
            ] == 0
        ).sum()
    )

    python_inventory_value = float(
        (
            inventory[
                "OnHandQuantity"
            ]
            *
            inventory[
                "UnitCost"
            ]
        ).sum()
    )

    print("\nPYTHON CONTROLS")
    print("-" * 60)

    print(
        f"Rows            : "
        f"{python_rows:,}"
    )

    print(
        f"Products        : "
        f"{python_products:,}"
    )

    print(
        f"Snapshot Dates  : "
        f"{python_dates:,}"
    )

    print(
        f"Stockout Rows   : "
        f"{python_stockouts:,}"
    )

    print(
        f"Inventory Value : "
        f"AED {python_inventory_value:,.2f}"
    )

    # =========================================================
    # SQL LOAD
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        inventory,
        "InventorySnapshots",
    )

    # =========================================================
    # SQL VALIDATION
    # =========================================================

    with engine.connect() as connection:

        controls = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS InventoryRows,

                    COUNT(
                        DISTINCT ProductID
                    ) AS Products,

                    COUNT(
                        DISTINCT SnapshotDate
                    ) AS SnapshotDates,

                    SUM(
                        CASE
                            WHEN AvailableQuantity = 0
                            THEN 1
                            ELSE 0
                        END
                    ) AS StockoutRows,

                    CAST(
                        SUM(
                            OnHandQuantity
                            * UnitCost
                        )
                        AS DECIMAL(18,2)
                    ) AS InventoryValue

                FROM dbo.InventorySnapshots;
                """
            )
        ).mappings().one()

        invalid_location = (
            connection.execute(
                text(
                    """
                    SELECT COUNT(*)

                    FROM dbo.InventorySnapshots

                    WHERE NOT
                    (
                        (
                            StoreID IS NOT NULL
                            AND
                            WarehouseID IS NULL
                        )
                        OR
                        (
                            StoreID IS NULL
                            AND
                            WarehouseID IS NOT NULL
                        )
                    );
                    """
                )
            ).scalar_one()
        )

        quantity_errors = (
            connection.execute(
                text(
                    """
                    SELECT COUNT(*)

                    FROM dbo.InventorySnapshots

                    WHERE
                        AvailableQuantity
                        <>
                        (
                            OnHandQuantity
                            - ReservedQuantity
                        );
                    """
                )
            ).scalar_one()
        )

        grain_duplicates = (
            connection.execute(
                text(
                    """
                    SELECT COUNT(*)
                    FROM
                    (
                        SELECT
                            SnapshotDate,
                            ProductID,
                            StoreID,
                            WarehouseID,
                            COUNT(*) AS RecordCount

                        FROM dbo.InventorySnapshots

                        GROUP BY
                            SnapshotDate,
                            ProductID,
                            StoreID,
                            WarehouseID

                        HAVING
                            COUNT(*) > 1
                    ) AS x;
                    """
                )
            ).scalar_one()
        )

    # =========================================================
    # OUTPUT
    # =========================================================

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Rows             : "
        f"{controls['InventoryRows']:,}"
    )

    print(
        f"Products         : "
        f"{controls['Products']:,}"
    )

    print(
        f"Snapshot Dates   : "
        f"{controls['SnapshotDates']:,}"
    )

    print(
        f"Stockout Rows    : "
        f"{controls['StockoutRows']:,}"
    )

    print(
        f"Inventory Value  : "
        f"AED {controls['InventoryValue']:,.2f}"
    )

    print(
        f"Invalid Locations: "
        f"{invalid_location:,}"
    )

    print(
        f"Quantity Errors  : "
        f"{quantity_errors:,}"
    )

    print(
        f"Grain Duplicates : "
        f"{grain_duplicates:,}"
    )

    # =========================================================
    # RECONCILIATION
    # =========================================================

    assert (
        controls[
            "InventoryRows"
        ]
        == python_rows
    )

    assert (
        controls[
            "Products"
        ]
        == python_products
    )

    assert (
        controls[
            "SnapshotDates"
        ]
        == python_dates
    )

    assert (
        controls[
            "StockoutRows"
        ]
        == python_stockouts
    )

    assert invalid_location == 0
    assert quantity_errors == 0
    assert grain_duplicates == 0

    print()
    print("=" * 60)
    print(
        "INVENTORY LOAD & VALIDATION PASSED"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()