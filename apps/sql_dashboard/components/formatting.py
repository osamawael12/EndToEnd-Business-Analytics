"""
===============================================================================
Project : Emirates Retail Group (ERG)
File    : components/formatting.py
Purpose : Consistent dashboard number formatting
===============================================================================
"""

from __future__ import annotations

import math


def safe_number(
    value,
) -> float:

    try:

        number = float(value)

        if math.isnan(number):
            return 0.0

        return number

    except (
        TypeError,
        ValueError,
    ):

        return 0.0


def format_aed(
    value,
) -> str:

    value = safe_number(
        value
    )

    absolute = abs(
        value
    )


    if absolute >= 1_000_000_000:

        return (
            f"AED "
            f"{value / 1_000_000_000:.2f}B"
        )


    if absolute >= 1_000_000:

        return (
            f"AED "
            f"{value / 1_000_000:.2f}M"
        )


    if absolute >= 1_000:

        return (
            f"AED "
            f"{value / 1_000:.1f}K"
        )


    return (
        f"AED {value:,.2f}"
    )


def format_count(
    value,
) -> str:

    value = safe_number(
        value
    )

    absolute = abs(
        value
    )


    if absolute >= 1_000_000:

        return (
            f"{value / 1_000_000:.2f}M"
        )


    if absolute >= 1_000:

        return (
            f"{value / 1_000:.1f}K"
        )


    return (
        f"{value:,.0f}"
    )


def format_pct(
    value,
) -> str:

    value = safe_number(
        value
    )

    return (
        f"{value:.1f}%"
    )