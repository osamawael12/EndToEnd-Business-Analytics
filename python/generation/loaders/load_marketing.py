"""
ERG Marketing Data Loader

Loads:
- MarketingCampaigns
- CampaignCustomers
- Promotions
"""

from sqlalchemy import text

from python.database.connection import get_engine
from python.database.loader import load_dataframe
from python.generation.campaigns import (
    generate_campaigns,
    generate_campaign_customers,
)
from python.generation.customers import generate_customers
from python.generation.promotions import generate_promotions


def main():

    print("=" * 60)
    print("ERG MARKETING DATA LOAD")
    print("=" * 60)

    # =========================================================
    # 1. GENERATE DATA
    # =========================================================

    customers = generate_customers(
        count=5000,
        seed=42,
    )

    campaigns = generate_campaigns()

    campaign_customers = generate_campaign_customers(
        campaigns=campaigns,
        customers=customers,
        seed=42,
    )

    promotions = generate_promotions()

    print("\nGENERATED DATA")
    print("-" * 60)

    print(
        f"Campaigns             : "
        f"{len(campaigns):,}"
    )

    print(
        f"Campaign Assignments  : "
        f"{len(campaign_customers):,}"
    )

    print(
        f"Promotions            : "
        f"{len(promotions):,}"
    )

    # =========================================================
    # 2. BASIC VALIDATION
    # =========================================================

    assert campaigns[
        "CampaignID"
    ].is_unique

    assert promotions[
        "PromotionID"
    ].is_unique

    assert campaign_customers[
        "CampaignCustomerID"
    ].is_unique

    assert not campaign_customers.duplicated(
        [
            "CampaignID",
            "CustomerID",
        ]
    ).any()

    # ---------------------------------------------------------
    # Foreign-key validation
    # ---------------------------------------------------------

    assert campaign_customers[
        "CampaignID"
    ].isin(
        campaigns["CampaignID"]
    ).all()

    assert campaign_customers[
        "CustomerID"
    ].isin(
        customers["CustomerID"]
    ).all()

    # ---------------------------------------------------------
    # Campaign dates
    # ---------------------------------------------------------

    assert (
        campaigns["EndDate"]
        >= campaigns["StartDate"]
    ).all()

    assert (
        campaigns["CampaignCost"]
        >= 0
    ).all()

    # ---------------------------------------------------------
    # Promotions
    # ---------------------------------------------------------

    assert (
        promotions["EndDate"]
        >= promotions["StartDate"]
    ).all()

    assert (
        promotions["DiscountValue"]
        >= 0
    ).all()

    # =========================================================
    # 3. A/B EXPERIMENT VALIDATION
    # =========================================================

    experiment_campaigns = campaigns[
        campaigns["IsExperiment"]
    ]

    assert len(
        experiment_campaigns
    ) == 1

    experiment_campaign_id = int(
        experiment_campaigns[
            "CampaignID"
        ].iloc[0]
    )

    experiment = campaign_customers[
        campaign_customers[
            "CampaignID"
        ]
        == experiment_campaign_id
    ]

    control = experiment[
        experiment[
            "ExperimentGroup"
        ]
        == "Control"
    ]

    treatment = experiment[
        experiment[
            "ExperimentGroup"
        ]
        == "Treatment"
    ]

    print("\nA/B EXPERIMENT")
    print("-" * 60)

    print(
        f"Campaign ID      : "
        f"{experiment_campaign_id}"
    )

    print(
        f"Experiment Size  : "
        f"{len(experiment):,}"
    )

    print(
        f"Control          : "
        f"{len(control):,}"
    )

    print(
        f"Treatment        : "
        f"{len(treatment):,}"
    )

    print(
        f"Exposure Rate    : "
        f"{experiment['WasExposed'].mean() * 100:.2f}%"
    )

    assert len(
        experiment
    ) == 3000

    assert len(
        control
    ) == 1500

    assert len(
        treatment
    ) == 1500

    assert set(
        experiment[
            "ExperimentGroup"
        ].unique()
    ) == {
        "Control",
        "Treatment",
    }

    # Conversion must still be empty/false.
    # Orders have not been generated yet.

    assert not experiment[
        "Converted"
    ].any()

    assert experiment[
        "ConversionDate"
    ].isna().all()

    print(
        "\nPre-load validation PASSED."
    )

    # =========================================================
    # 4. CHECK SQL CUSTOMER DATA
    # =========================================================

    engine = get_engine()

    with engine.connect() as connection:

        sql_customer_count = (
            connection.execute(
                text(
                    """
                    SELECT COUNT(*)
                    FROM dbo.Customers;
                    """
                )
            ).scalar_one()
        )

    if sql_customer_count != 5000:

        raise RuntimeError(
            "dbo.Customers must contain "
            "5,000 customers before loading "
            f"marketing data. Found: "
            f"{sql_customer_count:,}"
        )

    # =========================================================
    # 5. LOAD SQL SERVER
    # =========================================================

    print("\nLOADING SQL SERVER")
    print("-" * 60)

    # Parent first
    load_dataframe(
        campaigns,
        "MarketingCampaigns",
    )

    # Child second
    load_dataframe(
        campaign_customers,
        "CampaignCustomers",
    )

    load_dataframe(
        promotions,
        "Promotions",
    )

    # =========================================================
    # 6. SQL VERIFICATION
    # =========================================================

    with engine.connect() as connection:

        result = connection.execute(
            text(
                """
                SELECT

                    (
                        SELECT COUNT(*)
                        FROM dbo.MarketingCampaigns
                    ) AS CampaignCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CampaignCustomers
                    ) AS AssignmentCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.Promotions
                    ) AS PromotionCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CampaignCustomers
                        WHERE CampaignID = :campaign_id
                          AND ExperimentGroup = 'Control'
                    ) AS ControlCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CampaignCustomers
                        WHERE CampaignID = :campaign_id
                          AND ExperimentGroup = 'Treatment'
                    ) AS TreatmentCount,

                    (
                        SELECT COUNT(*)
                        FROM dbo.CampaignCustomers
                        WHERE CampaignID = :campaign_id
                          AND Converted = 1
                    ) AS ConversionCount;
                """
            ),
            {
                "campaign_id":
                    experiment_campaign_id
            },
        ).mappings().one()

    print("\nSQL SERVER VERIFICATION")
    print("-" * 60)

    print(
        f"Campaigns       : "
        f"{result['CampaignCount']:,}"
    )

    print(
        f"Assignments     : "
        f"{result['AssignmentCount']:,}"
    )

    print(
        f"Promotions      : "
        f"{result['PromotionCount']:,}"
    )

    print(
        f"Control         : "
        f"{result['ControlCount']:,}"
    )

    print(
        f"Treatment       : "
        f"{result['TreatmentCount']:,}"
    )

    print(
        f"Conversions Now : "
        f"{result['ConversionCount']:,}"
    )

    # =========================================================
    # 7. FINAL ASSERTIONS
    # =========================================================

    assert (
        result["CampaignCount"]
        == len(campaigns)
    )

    assert (
        result["AssignmentCount"]
        == len(campaign_customers)
    )

    assert (
        result["PromotionCount"]
        == len(promotions)
    )

    assert (
        result["ControlCount"]
        == 1500
    )

    assert (
        result["TreatmentCount"]
        == 1500
    )

    assert (
        result["ConversionCount"]
        == 0
    )

    print(
        "\nMarketing data load PASSED."
    )

    print(
        "Experiment conversions will be "
        "derived later from generated Orders."
    )


if __name__ == "__main__":
    main()