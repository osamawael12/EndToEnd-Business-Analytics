import pandas as pd


def generate_emirates() -> pd.DataFrame:

    data = [
        (1, "Abu Dhabi", "AUH"),
        (2, "Dubai", "DXB"),
        (3, "Sharjah", "SHJ"),
        (4, "Ajman", "AJM"),
        (5, "Ras Al Khaimah", "RAK"),
        (6, "Fujairah", "FUJ"),
        (7, "Umm Al Quwain", "UAQ"),
    ]

    return pd.DataFrame(
        data,
        columns=[
            "EmirateID",
            "EmirateName",
            "EmirateCode",
        ],
    )


def generate_sales_channels() -> pd.DataFrame:

    data = [
        (1, "Physical Store"),
        (2, "E-commerce"),
    ]

    return pd.DataFrame(
        data,
        columns=[
            "ChannelID",
            "ChannelName",
        ],
    )