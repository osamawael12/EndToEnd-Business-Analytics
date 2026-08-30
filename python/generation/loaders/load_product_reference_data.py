"""
ERG Product Reference Data Loader

Generates and loads:
- Departments
- Categories
- Subcategories
- Brands
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.categories import generate_product_hierarchy
from python.generation.brands import generate_brands


def verify_counts():
    engine = get_engine()

    expected = {
        "Departments": 7,
        "Categories": 21,
        "Subcategories": 75,
        "Brands": 200,
    }

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    with engine.connect() as connection:

        for table_name, expected_count in expected.items():

            actual_count = connection.execute(
                text(
                    f"""
                    SELECT COUNT(*)
                    FROM dbo.[{table_name}]
                    """
                )
            ).scalar_one()

            status = (
                "PASS"
                if actual_count == expected_count
                else "FAIL"
            )

            print(
                f"{table_name:<15} "
                f"{actual_count:>8,} "
                f"{status}"
            )

            if actual_count != expected_count:
                raise RuntimeError(
                    f"{table_name}: "
                    f"expected {expected_count:,}, "
                    f"found {actual_count:,}"
                )


def main():

    print("=" * 60)
    print("ERG PRODUCT REFERENCE DATA LOAD")
    print("=" * 60)

    # ---------------------------------------------------------
    # Generate
    # ---------------------------------------------------------

    departments, categories, subcategories = (
        generate_product_hierarchy()
    )

    brands = generate_brands(
        count=200,
        seed=42,
    )

    print("\nGENERATED DATA")
    print("-" * 60)

    print(f"Departments    : {len(departments):,}")
    print(f"Categories     : {len(categories):,}")
    print(f"Subcategories  : {len(subcategories):,}")
    print(f"Brands         : {len(brands):,}")

    # ---------------------------------------------------------
    # Basic validation before SQL
    # ---------------------------------------------------------

    assert departments["DepartmentID"].is_unique
    assert categories["CategoryID"].is_unique
    assert subcategories["SubcategoryID"].is_unique
    assert brands["BrandID"].is_unique

    assert categories["DepartmentID"].isin(
        departments["DepartmentID"]
    ).all()

    assert subcategories["CategoryID"].isin(
        categories["CategoryID"]
    ).all()

    assert brands["BrandTier"].isin(
        [
            "Value",
            "Mid-Market",
            "Premium",
        ]
    ).all()

    print("\nPre-load validation PASSED.")

    # ---------------------------------------------------------
    # Load SQL in FK-safe order
    # ---------------------------------------------------------

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        departments,
        "Departments",
    )

    load_dataframe(
        categories,
        "Categories",
    )

    load_dataframe(
        subcategories,
        "Subcategories",
    )

    load_dataframe(
        brands,
        "Brands",
    )

    # ---------------------------------------------------------
    # Verify SQL
    # ---------------------------------------------------------

    verify_counts()

    print(
        "\nProduct reference data load PASSED."
    )


if __name__ == "__main__":
    main()