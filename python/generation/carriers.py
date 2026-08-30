"""
ERG Synthetic Shipping Carriers
"""

import pandas as pd


def generate_carriers() -> pd.DataFrame:

    data = [
        {
            "CarrierID": 1,
            "CarrierName": "Falcon Express",
            "IsActive": True,
        },
        {
            "CarrierID": 2,
            "CarrierName": "Gulf Swift Logistics",
            "IsActive": True,
        },
        {
            "CarrierID": 3,
            "CarrierName": "Emirates Parcel",
            "IsActive": True,
        },
        {
            "CarrierID": 4,
            "CarrierName": "Desert Route Delivery",
            "IsActive": True,
        },
        {
            "CarrierID": 5,
            "CarrierName": "Metro Courier",
            "IsActive": True,
        },
        {
            "CarrierID": 6,
            "CarrierName": "Seven Emirates Logistics",
            "IsActive": True,
        },
    ]

    return pd.DataFrame(data)