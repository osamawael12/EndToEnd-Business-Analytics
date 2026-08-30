import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine


def load_dataframe(
    df: pd.DataFrame,
    table_name: str,
) -> None:

    engine = get_engine()

    with engine.begin() as connection:

        connection.execute(
            text(f"DELETE FROM dbo.[{table_name}]")
        )

        df.to_sql(
            name=table_name,
            con=connection,
            schema="dbo",
            if_exists="append",
            index=False,
            chunksize=1000,
        )

    print(
        f"Loaded dbo.{table_name}: "
        f"{len(df):,} rows"
    )