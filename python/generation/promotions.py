"""
ERG Synthetic Promotions
"""

import pandas as pd


PROMOTIONS = [
    (1, "Ramadan Electronics 2022", "Percentage Discount", "2022-04-01", "2022-05-04", 0.10, 500),
    (2, "Summer Fashion 2022", "Percentage Discount", "2022-06-20", "2022-08-15", 0.15, 200),
    (3, "November Mega Sale 2022", "Percentage Discount", "2022-11-01", "2022-11-30", 0.20, 100),

    (4, "Ramadan Home 2023", "Percentage Discount", "2023-03-23", "2023-04-23", 0.12, 300),
    (5, "Back to School 2023", "Percentage Discount", "2023-08-01", "2023-09-10", 0.10, 150),
    (6, "November Mega Sale 2023", "Percentage Discount", "2023-11-01", "2023-11-30", 0.22, 100),

    (7, "Ramadan Beauty 2024", "Percentage Discount", "2024-03-11", "2024-04-12", 0.15, 100),
    (8, "Summer Sports 2024", "Percentage Discount", "2024-06-15", "2024-08-15", 0.12, 200),
    (9, "November Mega Sale 2024", "Percentage Discount", "2024-11-01", "2024-11-30", 0.25, 100),

    (10, "Ramadan Loyalty 2025", "Loyalty", "2025-03-01", "2025-04-01", 0.10, 150),
    (11, "Back to School 2025", "Percentage Discount", "2025-08-01", "2025-09-10", 0.12, 150),
    (12, "Personalized Experiment Offer", "Percentage Discount", "2025-10-01", "2025-10-31", 0.10, 200),
    (13, "November Mega Sale 2025", "Percentage Discount", "2025-11-01", "2025-11-30", 0.25, 100),

    (14, "Fashion Bundle Offer", "Bundle", "2025-05-01", "2025-06-30", 0.08, 300),
    (15, "Loyalty Member Reward", "Loyalty", "2025-07-01", "2025-07-31", 0.08, 250),
]


def generate_promotions() -> pd.DataFrame:

    rows = []

    for (
        promotion_id,
        promotion_name,
        promotion_type,
        start_date,
        end_date,
        discount_value,
        minimum_spend,
    ) in PROMOTIONS:

        rows.append({
            "PromotionID": promotion_id,
            "PromotionName": promotion_name,
            "PromotionType": promotion_type,
            "StartDate": pd.Timestamp(start_date).date(),
            "EndDate": pd.Timestamp(end_date).date(),
            "DiscountValue": discount_value,
            "MinimumSpend": minimum_spend,
            "IsActive": True,
        })

    return pd.DataFrame(rows)