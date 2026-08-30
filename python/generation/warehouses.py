"""
ERG Synthetic Warehouses Generator
"""

import pandas as pd


def generate_warehouses() -> pd.DataFrame:

    rows = [
        {
            "WarehouseID": 1,
            "WarehouseName": "ERG Dubai Central Fulfillment Center",
            "EmirateID": 2,
            "OpeningDate": "2014-03-01",
            "IsActive": True,
        },
        {
            "WarehouseID": 2,
            "WarehouseName": "ERG Dubai South Distribution Center",
            "EmirateID": 2,
            "OpeningDate": "2019-06-15",
            "IsActive": True,
        },
        {
            "WarehouseID": 3,
            "WarehouseName": "ERG Abu Dhabi Distribution Center",
            "EmirateID": 1,
            "OpeningDate": "2015-09-01",
            "IsActive": True,
        },
        {
            "WarehouseID": 4,
            "WarehouseName": "ERG Sharjah Distribution Center",
            "EmirateID": 3,
            "OpeningDate": "2017-02-10",
            "IsActive": True,
        },
        {
            "WarehouseID": 5,
            "WarehouseName": "ERG Northern Emirates Distribution Center",
            "EmirateID": 5,
            "OpeningDate": "2021-05-20",
            "IsActive": True,
        },
    ]

    df = pd.DataFrame(rows)

    df["OpeningDate"] = pd.to_datetime(
        df["OpeningDate"]
    ).dt.date

    return df