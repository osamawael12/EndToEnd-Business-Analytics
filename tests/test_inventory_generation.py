"""
ERG Inventory Snapshot Generation Test
"""

import pandas as pd

from python.database.connection import get_engine
from python.generation.inventory import (
    generate_inventory_snapshots,
)


def main():

    print("=" * 60)
    print("ERG INVENTORY GENERATION TEST")
    print("=" * 60)

    engine = get_engine()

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

    print("[5/5] Generating Inventory...")

    inventory = (
        generate_inventory_snapshots(
            products=products,
            stores=stores,
            warehouses=warehouses,
            orders=orders,
            order_items=order_items,
            seed=42,
        )
    )

    print("\nBASIC VALIDATION")
    print("-" * 60)

    print(
        f"Inventory Rows : "
        f"{len(inventory):,}"
    )

    print(
        f"Products       : "
        f"{inventory['ProductID'].nunique():,}"
    )

    print(
        f"Snapshot Dates : "
        f"{inventory['SnapshotDate'].nunique():,}"
    )

    print(
        f"First Snapshot : "
        f"{inventory['SnapshotDate'].min()}"
    )

    print(
        f"Last Snapshot  : "
        f"{inventory['SnapshotDate'].max()}"
    )

    # =========================================================
    # PK
    # =========================================================

    assert inventory[
        "InventorySnapshotID"
    ].is_unique

    # =========================================================
    # LOCATION
    # =========================================================

    both_locations = (
        inventory[
            "StoreID"
        ].notna()
        &
        inventory[
            "WarehouseID"
        ].notna()
    ).sum()

    no_location = (
        inventory[
            "StoreID"
        ].isna()
        &
        inventory[
            "WarehouseID"
        ].isna()
    ).sum()

    print(
        f"Both Locations : "
        f"{both_locations}"
    )

    print(
        f"No Location    : "
        f"{no_location}"
    )

    # =========================================================
    # QUANTITIES
    # =========================================================

    negative_on_hand = (
        inventory[
            "OnHandQuantity"
        ] < 0
    ).sum()

    negative_reserved = (
        inventory[
            "ReservedQuantity"
        ] < 0
    ).sum()

    negative_available = (
        inventory[
            "AvailableQuantity"
        ] < 0
    ).sum()

    quantity_mismatch = (
        inventory[
            "AvailableQuantity"
        ]
        !=
        (
            inventory[
                "OnHandQuantity"
            ]
            -
            inventory[
                "ReservedQuantity"
            ]
        )
    ).sum()

    print(
        f"Negative OnHand  : "
        f"{negative_on_hand}"
    )

    print(
        f"Negative Reserved: "
        f"{negative_reserved}"
    )

    print(
        f"Negative Available: "
        f"{negative_available}"
    )

    print(
        f"Quantity Mismatch: "
        f"{quantity_mismatch}"
    )

    # =========================================================
    # GRAIN DUPLICATES
    # =========================================================

    inventory[
        "LocationKey"
    ] = (
        inventory[
            "StoreID"
        ]
        .fillna(-1)
        .astype(int)
        .astype(str)
        +
        "|"
        +
        inventory[
            "WarehouseID"
        ]
        .fillna(-1)
        .astype(int)
        .astype(str)
    )

    grain_duplicates = (
        inventory.duplicated(
            [
                "SnapshotDate",
                "ProductID",
                "LocationKey",
            ]
        )
    ).sum()

    print(
        f"Grain Duplicates: "
        f"{grain_duplicates}"
    )

    # =========================================================
    # INVENTORY ANALYTICS SIGNAL
    # =========================================================

    stockouts = (
        inventory[
            "AvailableQuantity"
        ] == 0
    ).sum()

    low_stock = (
        inventory[
            "AvailableQuantity"
        ]
        <=
        inventory[
            "ReorderPoint"
        ]
    ).sum()

    print(
        f"Stockout Rows    : "
        f"{stockouts:,}"
    )

    print(
        f"Low Stock Rows   : "
        f"{low_stock:,}"
    )

    # =========================================================
    # FK
    # =========================================================

    invalid_products = (
        ~inventory[
            "ProductID"
        ].isin(
            products[
                "ProductID"
            ]
        )
    ).sum()

    store_values = (
        inventory[
            "StoreID"
        ]
        .dropna()
        .astype(int)
    )

    warehouse_values = (
        inventory[
            "WarehouseID"
        ]
        .dropna()
        .astype(int)
    )

    invalid_stores = (
        ~store_values.isin(
            stores[
                "StoreID"
            ]
        )
    ).sum()

    invalid_warehouses = (
        ~warehouse_values.isin(
            warehouses[
                "WarehouseID"
            ]
        )
    ).sum()

    print(
        f"Invalid Products  : "
        f"{invalid_products}"
    )

    print(
        f"Invalid Stores    : "
        f"{invalid_stores}"
    )

    print(
        f"Invalid Warehouses: "
        f"{invalid_warehouses}"
    )

    # =========================================================
    # ASSERTIONS
    # =========================================================

    assert both_locations == 0
    assert no_location == 0

    assert negative_on_hand == 0
    assert negative_reserved == 0
    assert negative_available == 0
    assert quantity_mismatch == 0

    assert grain_duplicates == 0

    assert invalid_products == 0
    assert invalid_stores == 0
    assert invalid_warehouses == 0

    assert stockouts > 0
    assert low_stock > 0

    print()
    print("=" * 60)
    print("INVENTORY TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()