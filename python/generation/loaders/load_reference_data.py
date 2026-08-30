from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.calendar import generate_calendar
from python.generation.reference_data import (
    generate_emirates,
    generate_sales_channels,
)


def main():

    print("=" * 60)
    print("ERG REFERENCE DATA LOAD")
    print("=" * 60)

    # Generate
    calendar = generate_calendar()
    emirates = generate_emirates()
    channels = generate_sales_channels()

    # Load
    load_dataframe(calendar, "Calendar")
    load_dataframe(emirates, "Emirates")
    load_dataframe(channels, "SalesChannels")

    # Verify
    engine = get_engine()

    with engine.connect() as connection:

        calendar_count = connection.execute(
            text("SELECT COUNT(*) FROM dbo.Calendar")
        ).scalar_one()

        emirates_count = connection.execute(
            text("SELECT COUNT(*) FROM dbo.Emirates")
        ).scalar_one()

        channels_count = connection.execute(
            text("SELECT COUNT(*) FROM dbo.SalesChannels")
        ).scalar_one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(f"Calendar      : {calendar_count:,}")
    print(f"Emirates      : {emirates_count:,}")
    print(f"SalesChannels : {channels_count:,}")

    assert calendar_count == 1461
    assert emirates_count == 7
    assert channels_count == 2

    print("\nReference data load PASSED.")


if __name__ == "__main__":
    main()