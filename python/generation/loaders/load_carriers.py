"""
ERG Carriers Loader
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.carriers import generate_carriers


def main():

    print("=" * 60)
    print("ERG CARRIERS LOAD")
    print("=" * 60)

    carriers = generate_carriers()

    print(
        f"\nGenerated Carriers: "
        f"{len(carriers):,}"
    )

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    assert carriers[
        "CarrierID"
    ].is_unique

    assert carriers[
        "CarrierName"
    ].notna().all()

    assert (
        carriers["CarrierID"] > 0
    ).all()

    print(
        "Pre-load validation PASSED."
    )

    # ---------------------------------------------------------
    # SQL Load
    # ---------------------------------------------------------

    load_dataframe(
        carriers,
        "Carriers",
    )

    # ---------------------------------------------------------
    # SQL Verification
    # ---------------------------------------------------------

    engine = get_engine()

    with engine.connect() as connection:

        count = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM dbo.Carriers;
                """
            )
        ).scalar_one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Carriers : {count:,}"
    )

    assert count == 6

    print(
        "\nCarriers load PASSED."
    )


if __name__ == "__main__":
    main()