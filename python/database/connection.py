"""
===============================================================================
Project  : Emirates Retail Group (ERG)
File     : python/database/connection.py
Purpose  : Shared SQL Server connection layer
Database : BusinessAnalyticsDB
===============================================================================
"""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


# =============================================================================
# Project Environment
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(
    dotenv_path=ENV_PATH,
    override=True,
)


# =============================================================================
# Database Engine
# =============================================================================

def get_database_engine() -> Engine:
    """
    Create SQLAlchemy engine for BusinessAnalyticsDB.

    Database configuration is loaded from .env.
    """

    server = os.getenv(
        "DB_SERVER",
        "localhost",
    )

    database = os.getenv(
        "DB_NAME",
        "BusinessAnalyticsDB",
    )

    driver = os.getenv(
        "DB_DRIVER",
        "ODBC Driver 17 for SQL Server",
    )

    trusted_connection = (
        os.getenv(
            "DB_TRUSTED_CONNECTION",
            "yes",
        )
        .strip()
        .lower()
        in {
            "yes",
            "true",
            "1",
        }
    )


    if trusted_connection:

        odbc_connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )

    else:

        username = os.getenv(
            "DB_USER"
        )

        password = os.getenv(
            "DB_PASSWORD"
        )


        if not username or not password:

            raise RuntimeError(
                "DB_USER and DB_PASSWORD are required "
                "when DB_TRUSTED_CONNECTION=no."
            )


        odbc_connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={password};"
            "TrustServerCertificate=yes;"
        )


    connection_url = (
        "mssql+pyodbc:///?odbc_connect="
        + quote_plus(
            odbc_connection_string
        )
    )


    return create_engine(
        connection_url,
        pool_pre_ping=True,
        future=True,
    )


# =============================================================================
# Compatibility Alias
# =============================================================================

def get_engine() -> Engine:
    """
    Compatibility alias for other project modules.
    """

    return get_database_engine()


# =============================================================================
# Connection Test
# =============================================================================

def test_database_connection() -> dict:
    """
    Test SQL Server connection.

    Does not expose credentials.
    """

    engine = get_database_engine()


    try:

        with engine.connect() as connection:

            result = connection.execute(
                text(
                    """
                    SELECT
                        DB_NAME() AS DatabaseName,
                        @@SERVERNAME AS ServerName,
                        CAST(
                            SERVERPROPERTY('ProductVersion')
                            AS VARCHAR(100)
                        ) AS SQLServerVersion;
                    """
                )
            ).mappings().one()


            return {
                "success": True,
                "database": result[
                    "DatabaseName"
                ],
                "server": result[
                    "ServerName"
                ],
                "version": result[
                    "SQLServerVersion"
                ],
            }


    finally:

        engine.dispose()


# =============================================================================
# Direct Execution Test
# =============================================================================

if __name__ == "__main__":

    status = (
        test_database_connection()
    )

    print(
        "SQL Server connection successful."
    )

    print(
        f"Database : {status['database']}"
    )

    print(
        f"Server   : {status['server']}"
    )

    print(
        f"Version  : {status['version']}"
    )