"""
ERG A/B Experiment Finalization

Finalizes the synthetic experiment:
CampaignID = 12

Control underlying conversion probability:
~8%

Treatment underlying conversion probability:
~9%

The observed result remains probabilistic.
"""

import random
from datetime import timedelta

import pandas as pd
from sqlalchemy import text

from python.database.connection import get_engine


EXPERIMENT_CAMPAIGN_ID = 12

CONTROL_PROBABILITY = 0.08
TREATMENT_PROBABILITY = 0.09


def main():

    print("=" * 60)
    print("ERG A/B EXPERIMENT FINALIZATION")
    print("=" * 60)

    engine = get_engine()

    # =========================================================
    # READ EXPERIMENT
    # =========================================================

    experiment = pd.read_sql(
        """
        SELECT
            CampaignCustomerID,
            CampaignID,
            CustomerID,
            ExperimentGroup,
            AssignedDate,
            WasExposed,
            Converted,
            ConversionDate
        FROM dbo.CampaignCustomers
        WHERE CampaignID = 12
        ORDER BY CampaignCustomerID;
        """,
        engine,
    )

    if len(experiment) != 3000:
        raise RuntimeError(
            f"Expected 3,000 experiment customers, "
            f"found {len(experiment):,}."
        )

    campaign = pd.read_sql(
        """
        SELECT
            CampaignID,
            StartDate,
            EndDate
        FROM dbo.MarketingCampaigns
        WHERE CampaignID = 12;
        """,
        engine,
    ).iloc[0]

    campaign_end = pd.Timestamp(
        campaign["EndDate"]
    ).date()

    # =========================================================
    # PRE-CHECK
    # =========================================================

    control_count = (
        experiment[
            "ExperimentGroup"
        ].eq("Control")
        .sum()
    )

    treatment_count = (
        experiment[
            "ExperimentGroup"
        ].eq("Treatment")
        .sum()
    )

    print("\nEXPERIMENT POPULATION")
    print("-" * 60)

    print(
        f"Control   : {control_count:,}"
    )

    print(
        f"Treatment : {treatment_count:,}"
    )

    assert control_count == 1500
    assert treatment_count == 1500

    # =========================================================
    # GENERATE OUTCOMES
    # =========================================================

    rng = random.Random(42)

    converted = []
    conversion_dates = []

    for row in experiment.itertuples(
        index=False
    ):

        if row.ExperimentGroup == "Control":
            probability = (
                CONTROL_PROBABILITY
            )

        elif row.ExperimentGroup == "Treatment":
            probability = (
                TREATMENT_PROBABILITY
            )

        else:
            raise ValueError(
                "Unexpected experiment group."
            )

        # Keep ITT population intact.
        # Exposure can later support a secondary analysis,
        # but assignment drives primary comparison.
        did_convert = (
            rng.random()
            < probability
        )

        if did_convert:

            assigned_date = pd.Timestamp(
                row.AssignedDate
            ).date()

            available_days = max(
                0,
                (
                    campaign_end
                    - assigned_date
                ).days,
            )

            conversion_date = (
                assigned_date
                + timedelta(
                    days=rng.randint(
                        0,
                        available_days,
                    )
                )
            )

        else:

            conversion_date = None

        converted.append(
            did_convert
        )

        conversion_dates.append(
            conversion_date
        )

    experiment[
        "NewConverted"
    ] = converted

    experiment[
        "NewConversionDate"
    ] = conversion_dates

    # =========================================================
    # RESULTS BEFORE SQL UPDATE
    # =========================================================

    summary = (
        experiment
        .groupby(
            "ExperimentGroup"
        )
        .agg(
            Customers=(
                "CustomerID",
                "count",
            ),
            Conversions=(
                "NewConverted",
                "sum",
            ),
        )
    )

    summary[
        "ConversionRate"
    ] = (
        summary[
            "Conversions"
        ]
        /
        summary[
            "Customers"
        ]
    )

    control_rate = float(
        summary.loc[
            "Control",
            "ConversionRate",
        ]
    )

    treatment_rate = float(
        summary.loc[
            "Treatment",
            "ConversionRate",
        ]
    )

    absolute_lift = (
        treatment_rate
        - control_rate
    )

    relative_lift = (
        absolute_lift
        / control_rate
        if control_rate
        else 0
    )

    print("\nGENERATED EXPERIMENT RESULT")
    print("-" * 60)

    print(summary)

    print(
        f"\nControl Rate   : "
        f"{control_rate * 100:.2f}%"
    )

    print(
        f"Treatment Rate : "
        f"{treatment_rate * 100:.2f}%"
    )

    print(
        f"Absolute Lift  : "
        f"{absolute_lift * 100:.2f} pp"
    )

    print(
        f"Relative Lift  : "
        f"{relative_lift * 100:.2f}%"
    )

    # =========================================================
    # TEMPORAL VALIDATION
    # =========================================================

    converted_rows = experiment[
        experiment[
            "NewConverted"
        ]
    ]

    invalid_dates = 0

    for row in converted_rows.itertuples(
        index=False
    ):

        if (
            row.NewConversionDate
            <
            pd.Timestamp(
                row.AssignedDate
            ).date()
        ):
            invalid_dates += 1

        if (
            row.NewConversionDate
            >
            campaign_end
        ):
            invalid_dates += 1

    assert invalid_dates == 0

    # =========================================================
    # UPDATE SQL SERVER
    # =========================================================

    print("\nUPDATING SQL SERVER")
    print("-" * 60)

    update_sql = text(
        """
        UPDATE dbo.CampaignCustomers

        SET
            Converted = :converted,
            ConversionDate = :conversion_date

        WHERE
            CampaignCustomerID
            = :campaign_customer_id;
        """
    )

    update_rows = []

    for row in experiment.itertuples(
        index=False
    ):

        update_rows.append(
            {
                "converted":
                    bool(
                        row.NewConverted
                    ),

                "conversion_date":
                    row.NewConversionDate,

                "campaign_customer_id":
                    int(
                        row.CampaignCustomerID
                    ),
            }
        )

    with engine.begin() as connection:

        connection.execute(
            update_sql,
            update_rows,
        )

    # =========================================================
    # SQL VERIFICATION
    # =========================================================

    with engine.connect() as connection:

        sql_results = (
            connection.execute(
                text(
                    """
                    SELECT
                        ExperimentGroup,

                        COUNT(*) AS Customers,

                        SUM(
                            CASE
                                WHEN Converted = 1
                                THEN 1
                                ELSE 0
                            END
                        ) AS Conversions,

                        CAST(
                            100.0
                            *
                            SUM(
                                CASE
                                    WHEN Converted = 1
                                    THEN 1
                                    ELSE 0
                                END
                            )
                            /
                            COUNT(*)
                            AS DECIMAL(8,4)
                        ) AS ConversionRatePct

                    FROM dbo.CampaignCustomers

                    WHERE CampaignID = 12

                    GROUP BY
                        ExperimentGroup

                    ORDER BY
                        ExperimentGroup;
                    """
                )
            ).mappings().all()
        )

        invalid_sql_dates = (
            connection.execute(
                text(
                    """
                    SELECT COUNT(*)

                    FROM dbo.CampaignCustomers AS cc

                    INNER JOIN dbo.MarketingCampaigns AS mc
                        ON cc.CampaignID
                         = mc.CampaignID

                    WHERE
                        cc.CampaignID = 12

                        AND
                        (
                            (
                                cc.Converted = 1
                                AND
                                cc.ConversionDate IS NULL
                            )

                            OR

                            (
                                cc.Converted = 0
                                AND
                                cc.ConversionDate IS NOT NULL
                            )

                            OR

                            (
                                cc.ConversionDate
                                < cc.AssignedDate
                            )

                            OR

                            (
                                cc.ConversionDate
                                > mc.EndDate
                            )
                        );
                    """
                )
            ).scalar_one()
        )

    print("\nSQL SERVER RESULT")
    print("-" * 60)

    for row in sql_results:

        print(
            f"{row['ExperimentGroup']:<10}"
            f" | Customers: "
            f"{row['Customers']:>4,}"
            f" | Conversions: "
            f"{row['Conversions']:>4,}"
            f" | Rate: "
            f"{row['ConversionRatePct']:>7}%"
        )

    print(
        f"\nInvalid Experiment Dates: "
        f"{invalid_sql_dates}"
    )

    assert invalid_sql_dates == 0

    print()
    print("=" * 60)
    print(
        "A/B EXPERIMENT FINALIZATION PASSED"
    )
    print("=" * 60)

    print(
        "\nStatistical significance is NOT "
        "being decided here."
    )

    print(
        "The formal hypothesis test will "
        "be performed later in Python."
    )


if __name__ == "__main__":
    main()