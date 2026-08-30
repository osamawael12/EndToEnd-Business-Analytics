import pandas as pd


# ---------------------------------------------------------------------
# UAE PUBLIC HOLIDAYS
# Analytical / synthetic calendar dates.
# Lunar holidays may differ by a day from officially observed dates.
# ---------------------------------------------------------------------

UAE_HOLIDAYS = {
    # 2022
    "2022-01-01": "New Year's Day",
    "2022-04-30": "Eid Al Fitr Holiday",
    "2022-05-01": "Eid Al Fitr Holiday",
    "2022-05-02": "Eid Al Fitr",
    "2022-05-03": "Eid Al Fitr Holiday",
    "2022-05-04": "Eid Al Fitr Holiday",
    "2022-07-08": "Arafat Day",
    "2022-07-09": "Eid Al Adha",
    "2022-07-10": "Eid Al Adha Holiday",
    "2022-07-11": "Eid Al Adha Holiday",
    "2022-07-30": "Islamic New Year",
    "2022-10-08": "Prophet Muhammad's Birthday",
    "2022-12-01": "Commemoration Day",
    "2022-12-02": "UAE National Day",
    "2022-12-03": "UAE National Day Holiday",

    # 2023
    "2023-01-01": "New Year's Day",
    "2023-04-20": "Eid Al Fitr Holiday",
    "2023-04-21": "Eid Al Fitr",
    "2023-04-22": "Eid Al Fitr Holiday",
    "2023-04-23": "Eid Al Fitr Holiday",
    "2023-06-27": "Arafat Day",
    "2023-06-28": "Eid Al Adha",
    "2023-06-29": "Eid Al Adha Holiday",
    "2023-06-30": "Eid Al Adha Holiday",
    "2023-07-21": "Islamic New Year",
    "2023-09-29": "Prophet Muhammad's Birthday",
    "2023-12-01": "Commemoration Day",
    "2023-12-02": "UAE National Day",
    "2023-12-03": "UAE National Day Holiday",

    # 2024
    "2024-01-01": "New Year's Day",
    "2024-04-08": "Eid Al Fitr Holiday",
    "2024-04-09": "Eid Al Fitr Holiday",
    "2024-04-10": "Eid Al Fitr",
    "2024-04-11": "Eid Al Fitr Holiday",
    "2024-04-12": "Eid Al Fitr Holiday",
    "2024-06-15": "Arafat Day",
    "2024-06-16": "Eid Al Adha",
    "2024-06-17": "Eid Al Adha Holiday",
    "2024-06-18": "Eid Al Adha Holiday",
    "2024-07-07": "Islamic New Year",
    "2024-09-15": "Prophet Muhammad's Birthday",
    "2024-12-01": "Commemoration Day",
    "2024-12-02": "UAE National Day",
    "2024-12-03": "UAE National Day Holiday",

    # 2025
    "2025-01-01": "New Year's Day",
    "2025-03-30": "Eid Al Fitr",
    "2025-03-31": "Eid Al Fitr Holiday",
    "2025-04-01": "Eid Al Fitr Holiday",
    "2025-06-05": "Arafat Day",
    "2025-06-06": "Eid Al Adha",
    "2025-06-07": "Eid Al Adha Holiday",
    "2025-06-08": "Eid Al Adha Holiday",
    "2025-06-27": "Islamic New Year",
    "2025-09-05": "Prophet Muhammad's Birthday",
    "2025-12-01": "Commemoration Day",
    "2025-12-02": "UAE National Day",
    "2025-12-03": "UAE National Day Holiday",
}


# ---------------------------------------------------------------------
# RAMADAN PERIODS
# Approximate Gregorian periods used for synthetic retail modeling.
# ---------------------------------------------------------------------

RAMADAN_PERIODS = {
    2022: ("2022-04-02", "2022-05-01"),
    2023: ("2023-03-23", "2023-04-20"),
    2024: ("2024-03-11", "2024-04-09"),
    2025: ("2025-03-01", "2025-03-29"),
}


# ---------------------------------------------------------------------
# EID AL FITR RETAIL PERIODS
# Wider retail window, not only official holidays.
# ---------------------------------------------------------------------

EID_FITR_RETAIL = {
    2022: ("2022-04-25", "2022-05-07"),
    2023: ("2023-04-14", "2023-04-27"),
    2024: ("2024-04-03", "2024-04-15"),
    2025: ("2025-03-23", "2025-04-05"),
}


# ---------------------------------------------------------------------
# EID AL ADHA RETAIL PERIODS
# ---------------------------------------------------------------------

EID_ADHA_RETAIL = {
    2022: ("2022-07-03", "2022-07-13"),
    2023: ("2023-06-22", "2023-07-02"),
    2024: ("2024-06-10", "2024-06-20"),
    2025: ("2025-05-31", "2025-06-10"),
}


def _between(date_series, start, end):
    return (
        (date_series >= pd.Timestamp(start))
        & (date_series <= pd.Timestamp(end))
    )


def generate_calendar(
    start_date: str = "2022-01-01",
    end_date: str = "2025-12-31",
) -> pd.DataFrame:

    dates = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D",
    )

    df = pd.DataFrame({"Date": dates})

    # -------------------------------------------------------------
    # Basic calendar attributes
    # -------------------------------------------------------------

    df["Year"] = df["Date"].dt.year.astype("int16")
    df["Quarter"] = df["Date"].dt.quarter.astype("int8")
    df["MonthNumber"] = df["Date"].dt.month.astype("int8")
    df["MonthName"] = df["Date"].dt.month_name()
    df["YearMonth"] = df["Date"].dt.strftime("%Y-%m")

    df["WeekOfYear"] = (
        df["Date"]
        .dt
        .isocalendar()
        .week
        .astype("int16")
    )

    df["DayOfMonth"] = df["Date"].dt.day.astype("int8")

    # Monday = 1, Sunday = 7
    df["DayOfWeekNumber"] = (
        df["Date"].dt.dayofweek + 1
    ).astype("int8")

    df["DayOfWeekName"] = df["Date"].dt.day_name()

    # UAE weekend for the project period.
    df["IsWeekend"] = df["DayOfWeekNumber"].isin([6, 7])

    # -------------------------------------------------------------
    # Public Holidays
    # -------------------------------------------------------------

    holiday_map = {
        pd.Timestamp(date): name
        for date, name in UAE_HOLIDAYS.items()
    }

    df["HolidayName"] = df["Date"].map(holiday_map)

    df["IsUAEPublicHoliday"] = (
        df["HolidayName"].notna()
    )

    # -------------------------------------------------------------
    # Retail Season
    # -------------------------------------------------------------

    df["RetailSeason"] = "Regular"

    # Back-to-school
    back_to_school = (
        (df["MonthNumber"] == 8)
        | (
            (df["MonthNumber"] == 9)
            & (df["DayOfMonth"] <= 10)
        )
    )

    df.loc[
        back_to_school,
        "RetailSeason",
    ] = "Back to School"

    # November promotional season
    november = df["MonthNumber"] == 11

    df.loc[
        november,
        "RetailSeason",
    ] = "November Promotions"

    # UAE National Day retail period
    national_day = (
        (df["MonthNumber"] == 12)
        & (df["DayOfMonth"] <= 5)
    )

    df.loc[
        national_day,
        "RetailSeason",
    ] = "UAE National Day"

    # Year-end retail season
    year_end = (
        (df["MonthNumber"] == 12)
        & (df["DayOfMonth"] >= 15)
    )

    df.loc[
        year_end,
        "RetailSeason",
    ] = "Year End"

    # Ramadan
    for year, (start, end) in RAMADAN_PERIODS.items():

        mask = _between(
            df["Date"],
            start,
            end,
        )

        df.loc[
            mask,
            "RetailSeason",
        ] = "Ramadan"

    # Eid Al Fitr overrides Ramadan where periods overlap
    for year, (start, end) in EID_FITR_RETAIL.items():

        mask = _between(
            df["Date"],
            start,
            end,
        )

        df.loc[
            mask,
            "RetailSeason",
        ] = "Eid Al Fitr"

    # Eid Al Adha
    for year, (start, end) in EID_ADHA_RETAIL.items():

        mask = _between(
            df["Date"],
            start,
            end,
        )

        df.loc[
            mask,
            "RetailSeason",
        ] = "Eid Al Adha"

    return df