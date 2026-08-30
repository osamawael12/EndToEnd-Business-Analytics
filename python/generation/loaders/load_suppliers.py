"""
ERG Suppliers Loader
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.brands import generate_brands
from python.generation.categories import generate_product_hierarchy
from python.generation.products import generate_products
from python.generation.suppliers import (
    generate_suppliers,
    generate_product_suppliers,
)


def main():

    print("=" * 60)
    print("ERG SUPPLIERS LOAD")
    print("=" * 60)

    # Reproduce product reference data
    departments, categories, subcategories = (
        generate_product_hierarchy()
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

    # Generate suppliers
    suppliers = generate_suppliers(
        count=40,
        seed=42,
    )

    product_suppliers = generate_product_suppliers(
        products=products,
        suppliers=suppliers,
        seed=42,
    )

    print("\nGENERATED DATA")
    print("-" * 60)
    print(f"Suppliers         : {len(suppliers):,}")
    print(
        f"ProductSuppliers  : "
        f"{len(product_suppliers):,}"
    )

    # ---------------------------------------------------------
    # Pre-load validation
    # ---------------------------------------------------------

    assert suppliers["SupplierID"].is_unique

    assert product_suppliers[
        "ProductSupplierID"
    ].is_unique

    assert not product_suppliers.duplicated(
        ["ProductID", "SupplierID"]
    ).any()

    assert product_suppliers["ProductID"].isin(
        products["ProductID"]
    ).all()

    assert product_suppliers["SupplierID"].isin(
        suppliers["SupplierID"]
    ).all()

    primary_counts = (
        product_suppliers
        .groupby("ProductID")["IsPrimarySupplier"]
        .sum()
    )

    assert (primary_counts == 1).all()

    assert (
        product_suppliers["CurrentUnitCost"] >= 0
    ).all()

    assert (
        product_suppliers["MinimumOrderQuantity"] > 0
    ).all()

    print("Pre-load validation PASSED.")

    # ---------------------------------------------------------
    # Load SQL
    # ---------------------------------------------------------

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    load_dataframe(
        suppliers,
        "Suppliers",
    )

    load_dataframe(
        product_suppliers,
        "ProductSuppliers",
    )

    # ---------------------------------------------------------
    # SQL verification
    # ---------------------------------------------------------

    engine = get_engine()

    with engine.connect() as connection:

        result = connection.execute(
            text(
                """
                SELECT
                    (SELECT COUNT(*)
                     FROM dbo.Suppliers)
                        AS SupplierCount,

                    (SELECT COUNT(*)
                     FROM dbo.ProductSuppliers)
                        AS RelationshipCount,

                    (SELECT COUNT(DISTINCT ProductID)
                     FROM dbo.ProductSuppliers)
                        AS ProductsCovered,

                    (SELECT COUNT(*)
                     FROM dbo.ProductSuppliers
                     WHERE IsPrimarySupplier = 1)
                        AS PrimarySupplierCount;
                """
            )
        ).mappings().one()

        invalid_primary = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM
                (
                    SELECT
                        ProductID
                    FROM dbo.ProductSuppliers
                    GROUP BY ProductID
                    HAVING SUM(
                        CASE
                            WHEN IsPrimarySupplier = 1
                            THEN 1
                            ELSE 0
                        END
                    ) <> 1
                ) AS x;
                """
            )
        ).scalar_one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Suppliers              : "
        f"{result['SupplierCount']:,}"
    )

    print(
        f"Product relationships  : "
        f"{result['RelationshipCount']:,}"
    )

    print(
        f"Products covered       : "
        f"{result['ProductsCovered']:,}"
    )

    print(
        f"Primary suppliers      : "
        f"{result['PrimarySupplierCount']:,}"
    )

    print(
        f"Invalid primary setup  : "
        f"{invalid_primary:,}"
    )

    assert result["SupplierCount"] == 40
    assert result["ProductsCovered"] == 500
    assert result["PrimarySupplierCount"] == 500
    assert invalid_primary == 0

    print("\nSuppliers load PASSED.")


if __name__ == "__main__":
    main()