"""
ERG Products Loader
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.brands import generate_brands
from python.generation.categories import generate_product_hierarchy
from python.generation.products import generate_products


def main():

    print("=" * 60)
    print("ERG PRODUCTS LOAD")
    print("=" * 60)

    # Generate the same reference data used in SQL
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

    print(f"\nGenerated Products: {len(products):,}")

    # ---------------------------------------------------------
    # Pre-load validation
    # ---------------------------------------------------------

    assert products["ProductID"].is_unique
    assert products["SKU"].is_unique

    assert products["ProductID"].notna().all()
    assert products["SubcategoryID"].notna().all()
    assert products["BrandID"].notna().all()

    assert (
        products["StandardUnitCost"] >= 0
    ).all()

    assert (
        products["ListPrice"] >= 0
    ).all()

    assert (
        products["StandardUnitCost"]
        <= products["ListPrice"]
    ).all()

    assert products["SubcategoryID"].isin(
        subcategories["SubcategoryID"]
    ).all()

    assert products["BrandID"].isin(
        brands["BrandID"]
    ).all()

    valid_discontinued = products[
        products["DiscontinuedDate"].notna()
    ]

    if not valid_discontinued.empty:

        assert (
            valid_discontinued["DiscontinuedDate"]
            >= valid_discontinued["LaunchDate"]
        ).all()

    print("Pre-load validation PASSED.")

    # ---------------------------------------------------------
    # Load
    # ---------------------------------------------------------

    load_dataframe(
        products,
        "Products",
    )

    # ---------------------------------------------------------
    # SQL Verification
    # ---------------------------------------------------------

    engine = get_engine()

    with engine.connect() as connection:

        result = connection.execute(
            text(
                """
                SELECT
                    COUNT(*) AS ProductCount,
                    COUNT(DISTINCT SKU) AS UniqueSKUs,
                    MIN(ListPrice) AS MinPrice,
                    MAX(ListPrice) AS MaxPrice,
                    SUM(
                        CASE
                            WHEN StandardUnitCost > ListPrice
                            THEN 1
                            ELSE 0
                        END
                    ) AS InvalidCostPrice
                FROM dbo.Products;
                """
            )
        ).mappings().one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Products             : "
        f"{result['ProductCount']:,}"
    )

    print(
        f"Unique SKUs          : "
        f"{result['UniqueSKUs']:,}"
    )

    print(
        f"Minimum Price        : "
        f"{result['MinPrice']}"
    )

    print(
        f"Maximum Price        : "
        f"{result['MaxPrice']}"
    )

    print(
        f"Cost > Price Errors  : "
        f"{result['InvalidCostPrice']}"
    )

    assert result["ProductCount"] == 500
    assert result["UniqueSKUs"] == 500
    assert result["InvalidCostPrice"] == 0

    print("\nProducts load PASSED.")


if __name__ == "__main__":
    main()