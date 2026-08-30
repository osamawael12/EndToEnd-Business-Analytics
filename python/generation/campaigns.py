"""
ERG Marketing Campaign Generator

Generates:
- MarketingCampaigns
- CampaignCustomers

Project:
Emirates Retail Group (ERG)
"""

import random
from datetime import timedelta

import pandas as pd


# ============================================================================
# CAMPAIGN DEFINITIONS
# ============================================================================

CAMPAIGNS = [
    (
        1,
        "Ramadan 2022",
        "Promotional",
        "Email",
        "2022-03-20",
        "2022-05-01",
        180000,
        False,
    ),
    (
        2,
        "Summer 2022",
        "Promotional",
        "Social",
        "2022-06-15",
        "2022-08-15",
        140000,
        False,
    ),
    (
        3,
        "November 2022",
        "Acquisition",
        "Paid Search",
        "2022-11-01",
        "2022-11-30",
        260000,
        False,
    ),
    (
        4,
        "Ramadan 2023",
        "Promotional",
        "Email",
        "2023-03-10",
        "2023-04-20",
        210000,
        False,
    ),
    (
        5,
        "Back to School 2023",
        "Acquisition",
        "Social",
        "2023-08-01",
        "2023-09-10",
        175000,
        False,
    ),
    (
        6,
        "November 2023",
        "Promotional",
        "Paid Search",
        "2023-11-01",
        "2023-11-30",
        300000,
        False,
    ),
    (
        7,
        "Ramadan 2024",
        "Retention",
        "Email",
        "2024-03-01",
        "2024-04-09",
        230000,
        False,
    ),
    (
        8,
        "Summer 2024",
        "Acquisition",
        "Social",
        "2024-06-15",
        "2024-08-15",
        190000,
        False,
    ),
    (
        9,
        "November 2024",
        "Promotional",
        "App",
        "2024-11-01",
        "2024-11-30",
        340000,
        False,
    ),
    (
        10,
        "Ramadan 2025",
        "Retention",
        "Email",
        "2025-02-20",
        "2025-03-29",
        260000,
        False,
    ),
    (
        11,
        "Back to School 2025",
        "Promotional",
        "App",
        "2025-08-01",
        "2025-09-10",
        220000,
        False,
    ),
    (
        12,
        "Personalized Retention Experiment",
        "A/B Test",
        "Email",
        "2025-10-01",
        "2025-10-31",
        150000,
        True,
    ),
    (
        13,
        "November 2025",
        "Promotional",
        "Paid Search",
        "2025-11-01",
        "2025-11-30",
        380000,
        False,
    ),
]


# ============================================================================
# GENERATE MARKETING CAMPAIGNS
# ============================================================================

def generate_campaigns() -> pd.DataFrame:
    """
    Generate campaign master data.
    """

    rows = []

    for (
        campaign_id,
        campaign_name,
        campaign_type,
        marketing_channel,
        start_date,
        end_date,
        campaign_cost,
        is_experiment,
    ) in CAMPAIGNS:

        rows.append(
            {
                "CampaignID": campaign_id,
                "CampaignName": campaign_name,
                "CampaignType": campaign_type,
                "MarketingChannel": marketing_channel,
                "StartDate": pd.Timestamp(
                    start_date
                ).date(),
                "EndDate": pd.Timestamp(
                    end_date
                ).date(),
                "CampaignCost": campaign_cost,
                "IsExperiment": is_experiment,
                "IsActive": True,
            }
        )

    campaigns = pd.DataFrame(rows)

    return campaigns


# ============================================================================
# GENERATE CAMPAIGN CUSTOMER ASSIGNMENTS
# ============================================================================

def generate_campaign_customers(
    campaigns: pd.DataFrame,
    customers: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Assign eligible customers to marketing campaigns.

    Normal campaigns:
        Customers receive ExperimentGroup = Not Applicable.

    A/B experiment:
        Customers are assigned approximately 50/50
        between Control and Treatment.

    Conversion is intentionally left False here.

    Actual conversion will later be derived from
    qualifying generated Orders.
    """

    rng = random.Random(seed)

    rows = []

    campaign_customer_id = 1

    # ----------------------------------------------------------------
    # Validate required customer columns
    # ----------------------------------------------------------------

    required_customer_columns = {
        "CustomerID",
        "JoinDate",
    }

    missing_columns = (
        required_customer_columns
        - set(customers.columns)
    )

    if missing_columns:
        raise ValueError(
            "Customers DataFrame is missing columns: "
            f"{sorted(missing_columns)}"
        )

    # ----------------------------------------------------------------
    # Campaign loop
    # ----------------------------------------------------------------

    for campaign in campaigns.itertuples(
        index=False
    ):

        # Customers must already exist before campaign begins.
        eligible = customers[
            customers["JoinDate"]
            <= campaign.StartDate
        ].copy()

        if eligible.empty:
            continue

        # ============================================================
        # A/B EXPERIMENT
        # ============================================================

        if campaign.IsExperiment:

            sample_size = min(
                3000,
                len(eligible),
            )

            selected_ids = rng.sample(
                eligible[
                    "CustomerID"
                ].tolist(),
                sample_size,
            )

            # Shuffle before deterministic half split.
            rng.shuffle(selected_ids)

            half = (
                len(selected_ids)
                // 2
            )

            control_ids = set(
                selected_ids[:half]
            )

            treatment_ids = set(
                selected_ids[half:]
            )

            group_map = {}

            for customer_id in control_ids:
                group_map[
                    customer_id
                ] = "Control"

            for customer_id in treatment_ids:
                group_map[
                    customer_id
                ] = "Treatment"

        # ============================================================
        # NORMAL CAMPAIGN
        # ============================================================

        else:

            target_rate = rng.uniform(
                0.15,
                0.35,
            )

            sample_size = int(
                len(eligible)
                * target_rate
            )

            sample_size = max(
                1,
                sample_size,
            )

            sample_size = min(
                sample_size,
                len(eligible),
            )

            selected_ids = rng.sample(
                eligible[
                    "CustomerID"
                ].tolist(),
                sample_size,
            )

            group_map = {
                customer_id:
                    "Not Applicable"
                for customer_id
                in selected_ids
            }

        # ============================================================
        # ASSIGN CUSTOMERS
        # ============================================================

        campaign_days = (
            campaign.EndDate
            - campaign.StartDate
        ).days

        for customer_id in selected_ids:

            # Assignment occurs during first few campaign days.
            assigned_offset = rng.randint(
                0,
                min(
                    campaign_days,
                    3,
                ),
            )

            assigned_date = (
                campaign.StartDate
                + timedelta(
                    days=assigned_offset
                )
            )

            # Most assigned customers are exposed.
            was_exposed = (
                rng.random()
                < 0.94
            )

            rows.append(
                {
                    "CampaignCustomerID":
                        campaign_customer_id,

                    "CampaignID":
                        campaign.CampaignID,

                    "CustomerID":
                        customer_id,

                    "ExperimentGroup":
                        group_map[
                            customer_id
                        ],

                    "AssignedDate":
                        assigned_date,

                    "WasExposed":
                        was_exposed,

                    # --------------------------------------------
                    # IMPORTANT
                    # --------------------------------------------
                    # Conversion is NOT randomly generated here.
                    #
                    # It will later be derived from qualifying
                    # generated customer orders.
                    # --------------------------------------------

                    "Converted":
                        False,

                    "ConversionDate":
                        None,
                }
            )

            campaign_customer_id += 1

    campaign_customers = pd.DataFrame(
        rows
    )

    return campaign_customers