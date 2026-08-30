"""
ERG Stores & Warehouses Loader
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.reference_data import generate_emirates
from python.generation.stores import generate_stores
from python.generation.warehouses import generate_warehouses


def main():

    print("=" * 60)
    print("ERG LOCATIONS LOAD")
    print("=" * 60)

    emirates = generate_emirates()

    stores = generate_stores(
        emirates=emirates,
        seed=42,
    )

    warehouses = generate_warehouses()

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    assert len(stores) == 70
    assert stores["StoreID"].is_unique
    assert warehouses["WarehouseID"].is_unique

    assert stores["EmirateID"].isin(
        emirates["EmirateID"]
    ).all()

    assert warehouses["EmirateID"].isin(
        emirates["EmirateID"]
    ).all()

    assert (
        stores["StoreSizeSqM"] > 0
    ).all()

    print("Pre-load validation PASSED.")

    # ---------------------------------------------------------
    # SQL Load
    # ---------------------------------------------------------

    load_dataframe(
        stores,
        "Stores",
    )

    load_dataframe(
        warehouses,
        "Warehouses",
    )

    # ---------------------------------------------------------
    # SQL Verification
    # ---------------------------------------------------------

    engine = get_engine()

    with engine.connect() as connection:

        stores_count = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Stores;
                """
            )
        ).scalar_one()

        warehouses_count = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Warehouses;
                """
            )
        ).scalar_one()

        invalid_store_fk = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Stores AS s
                LEFT JOIN dbo.Emirates AS e
                    ON s.EmirateID = e.EmirateID
                WHERE e.EmirateID IS NULL;
                """
            )
        ).scalar_one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(f"Stores              : {stores_count}")
    print(f"Warehouses          : {warehouses_count}")
    print(f"Invalid Store FK    : {invalid_store_fk}")

    assert stores_count == 70
    assert warehouses_count == 5
    assert invalid_store_fk == 0

    print("\nLocations load PASSED.")


if __name__ == "__main__":
    main()