"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : streamlit/sql_dashboard/queries/common.py
Purpose : Shared parameterized SQL query utilities
===============================================================================
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text


PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from python.database.connection import (
    get_database_engine,
)


def run_query(
    query: str,
    params: dict | None = None,
) -> pd.DataFrame:
    """Execute safe parameterized analytical query."""

    engine = get_database_engine()

    try:

        with engine.connect() as connection:

            return pd.read_sql_query(
                text(query),
                connection,
                params=params or {},
            )

    finally:

        engine.dispose()


def get_sales_date_range():

    result = run_query(
        """
        SELECT
            MIN(OrderDate) AS MinimumDate,
            MAX(OrderDate) AS MaximumDate
        FROM dbo.vw_SalesDetail;
        """
    )

    if result.empty:
        raise RuntimeError(
            "SalesDetail contains no data."
        )

    return (
        pd.to_datetime(
            result.loc[0, "MinimumDate"]
        ).date(),

        pd.to_datetime(
            result.loc[0, "MaximumDate"]
        ).date(),
    )


def get_emirates():

    return run_query(
        """
        SELECT
            EmirateID,
            EmirateName
        FROM dbo.Emirates
        ORDER BY EmirateName;
        """
    )


def get_channels():

    return run_query(
        """
        SELECT
            ChannelID,
            ChannelName
        FROM dbo.SalesChannels
        ORDER BY ChannelName;
        """
    )


def get_stores():

    return run_query(
        """
        SELECT
            StoreID,
            StoreName,
            EmirateID
        FROM dbo.Stores
        WHERE IsActive = 1
        ORDER BY StoreName;
        """
    )


def get_departments():

    return run_query(
        """
        SELECT
            DepartmentID,
            DepartmentName
        FROM dbo.Departments
        WHERE IsActive = 1
        ORDER BY DepartmentName;
        """
    )


def get_categories(
    department_id=None,
):

    return run_query(
        """
        SELECT
            CategoryID,
            CategoryName,
            DepartmentID

        FROM dbo.Categories

        WHERE
            IsActive = 1

            AND
            (
                :department_id IS NULL
                OR DepartmentID = :department_id
            )

        ORDER BY CategoryName;
        """,
        {
            "department_id": department_id,
        },
    )


def get_brands():

    return run_query(
        """
        SELECT
            BrandID,
            BrandName

        FROM dbo.Brands

        WHERE IsActive = 1

        ORDER BY BrandName;
        """
    )