"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 06 Marketing
===============================================================================
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from apps.sql_dashboard.components.filters import (
    render_global_filters,
)
from apps.sql_dashboard.components.formatting import (
    format_aed,
    format_count,
    format_pct,
)
from apps.sql_dashboard.components.theme import (
    ERG_GOLD,
    ERG_GREEN,
    ERG_RED,
    apply_erg_theme,
    render_footer,
    render_page_header,
)
from apps.sql_dashboard.queries.marketing import (
    get_attribution_coverage,
    get_campaign_conversion,
    get_campaign_performance,
    get_experiment_summary,
    get_marketing_channel_performance,
    get_marketing_kpis,
    get_monthly_campaign_performance,
    get_promotion_performance,
    get_promotion_usage,
)


# =============================================================================
# Page
# =============================================================================

st.set_page_config(
    page_title="ERG | Marketing Analytics",
    page_icon="📣",
    layout="wide",
)

apply_erg_theme()


render_page_header(
    title="Marketing Analytics",
    subtitle=(
        "Campaign attribution, audience conversion, commercial efficiency, "
        "promotions and controlled experiment monitoring."
    ),
    section="EMIRATES RETAIL GROUP • MARKETING",
)


filters = render_global_filters()


# =============================================================================
# Important Interpretation
# =============================================================================

st.info(
    "Campaign-attributed revenue is recorded attribution, not estimated "
    "incremental revenue. Attributed ROMI should therefore be interpreted "
    "as a commercial efficiency measure rather than causal marketing impact."
)


# =============================================================================
# KPIs
# =============================================================================

try:

    with st.spinner(
        "Loading marketing performance..."
    ):
        kpis = get_marketing_kpis(
            **filters
        )

except Exception as error:

    st.error(
        "Unable to load Marketing Analytics data."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if kpis.empty:

    st.info(
        "No marketing-attributed sales available."
    )

    st.stop()


kpi = kpis.iloc[0]


row1 = st.columns(4)


row1[0].metric(
    "Attributed Revenue",
    format_aed(
        kpi["AttributedRevenue"]
    ),
)


row1[1].metric(
    "Attributed Gross Profit",
    format_aed(
        kpi["AttributedGrossProfit"]
    ),
)


row1[2].metric(
    "Campaign Cost",
    format_aed(
        kpi["CampaignCost"]
    ),
)


row1[3].metric(
    "Attributed ROMI",
    format_pct(
        kpi["AttributedROMIPct"]
    ),
)


row2 = st.columns(4)


row2[0].metric(
    "Campaigns with Sales",
    format_count(
        kpi["CampaignsWithAttributedSales"]
    ),
)


row2[1].metric(
    "Attributed Orders",
    format_count(
        kpi["AttributedOrders"]
    ),
)


row2[2].metric(
    "Attributed Customers",
    format_count(
        kpi["AttributedCustomers"]
    ),
)


row2[3].metric(
    "Revenue / Campaign Cost",
    (
        f'{float(kpi["RevenueToCostRatio"] or 0):,.2f}x'
    ),
)


# =============================================================================
# Monthly Trend
# =============================================================================

st.divider()

st.subheader(
    "Attributed Commercial Trend"
)


try:
    monthly = (
        get_monthly_campaign_performance(
            **filters
        )
    )
except Exception:
    monthly = None


if (
    monthly is not None
    and not monthly.empty
):

    figure = px.line(
        monthly,
        x="SalesYearMonth",
        y=[
            "AttributedRevenue",
            "AttributedGrossProfit",
        ],
        markers=True,
        title=(
            "Monthly Campaign-Attributed Performance"
        ),
        color_discrete_sequence=[
            ERG_GREEN,
            ERG_GOLD,
        ],
    )


    figure.update_layout(
        xaxis_title="Month",
        yaxis_title="AED",
        legend_title_text="Metric",
        hovermode="x unified",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Campaign Ranking
# =============================================================================

st.divider()

st.subheader(
    "Campaign Commercial Performance"
)


try:
    campaigns = get_campaign_performance(
        **filters
    )
except Exception as error:

    campaigns = None

    st.warning(
        f"Unable to load campaigns: {error}"
    )


if (
    campaigns is not None
    and not campaigns.empty
):

    campaign_left, campaign_right = (
        st.columns(2)
    )


    with campaign_left:

        top_campaigns = (
            campaigns
            .nlargest(
                12,
                "AttributedRevenue",
            )
            .sort_values(
                "AttributedRevenue",
                ascending=True,
            )
        )


        figure = px.bar(
            top_campaigns,
            x="AttributedRevenue",
            y="CampaignName",
            orientation="h",
            color="AttributedROMIPct",
            title=(
                "Campaign Revenue & Attributed ROMI"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title=(
                "Attributed Revenue (AED)"
            ),
            yaxis_title="Campaign",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with campaign_right:

        figure = px.scatter(
            campaigns,
            x="CampaignCost",
            y="AttributedGrossProfit",
            size="AttributedRevenue",
            color="AttributedROMIPct",
            hover_name="CampaignName",
            hover_data=[
                "CampaignType",
                "MarketingChannel",
                "AttributedOrders",
            ],
            title=(
                "Campaign Cost vs Attributed Gross Profit"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Campaign Cost (AED)",
            yaxis_title=(
                "Attributed Gross Profit (AED)"
            ),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Marketing Channel
# =============================================================================

st.divider()

st.subheader(
    "Marketing Channel Performance"
)


try:
    channels = (
        get_marketing_channel_performance(
            **filters
        )
    )
except Exception:
    channels = None


if (
    channels is not None
    and not channels.empty
):

    channel_left, channel_right = (
        st.columns(2)
    )


    with channel_left:

        figure = px.bar(
            channels,
            x="MarketingChannel",
            y="AttributedRevenue",
            color="AttributedROMIPct",
            title=(
                "Attributed Revenue by Marketing Channel"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Marketing Channel",
            yaxis_title="Attributed Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with channel_right:

        figure = px.bar(
            channels,
            x="MarketingChannel",
            y="AttributedROMIPct",
            title=(
                "Attributed ROMI by Marketing Channel"
            ),
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.add_hline(
            y=0,
            line_dash="dash",
            line_color=ERG_RED,
        )


        figure.update_layout(
            xaxis_title="Marketing Channel",
            yaxis_title="Attributed ROMI (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Attribution Coverage
# =============================================================================

st.divider()

st.subheader(
    "Campaign Attribution Coverage"
)


try:
    coverage = (
        get_attribution_coverage(
            **filters
        )
    )
except Exception:
    coverage = None


if (
    coverage is not None
    and not coverage.empty
):

    coverage_left, coverage_right = (
        st.columns(2)
    )


    with coverage_left:

        figure = px.pie(
            coverage,
            names="AttributionStatus",
            values="TotalOrders",
            title=(
                "Order Attribution Coverage"
            ),
            color="AttributionStatus",
            color_discrete_map={
                "Campaign Attributed":
                    ERG_GREEN,
                "No Campaign Attribution":
                    "#D0D5DD",
            },
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with coverage_right:

        figure = px.pie(
            coverage,
            names="AttributionStatus",
            values="TotalRevenue",
            title=(
                "Revenue Attribution Coverage"
            ),
            color="AttributionStatus",
            color_discrete_map={
                "Campaign Attributed":
                    ERG_GOLD,
                "No Campaign Attribution":
                    "#D0D5DD",
            },
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    st.caption(
        "Attribution coverage measures how much completed commercial "
        "activity has a CampaignID. It is not an effectiveness KPI."
    )


# =============================================================================
# Campaign Audience and Conversion
# =============================================================================

st.divider()

st.subheader(
    "Audience & Conversion"
)


try:
    conversion = (
        get_campaign_conversion()
    )
except Exception:
    conversion = None


if (
    conversion is not None
    and not conversion.empty
):

    conversion_data = (
        conversion
        .sort_values(
            "ConversionRatePct",
            ascending=False,
        )
        .head(15)
    )


    figure = px.bar(
        conversion_data,
        x="CampaignName",
        y="ConversionRatePct",
        color="ExposureRatePct",
        title=(
            "Campaign Recorded Conversion Rate"
        ),
        color_continuous_scale=[
            ERG_GOLD,
            ERG_GREEN,
        ],
    )


    figure.update_layout(
        xaxis_title="Campaign",
        yaxis_title="Conversion Rate (%)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    st.caption(
        "CampaignCustomers.Converted measures recorded campaign "
        "conversion and is distinct from Orders.CampaignID attribution."
    )


# =============================================================================
# Promotions
# =============================================================================

st.divider()

st.subheader(
    "Promotion Performance"
)


try:
    usage = get_promotion_usage(
        **filters
    )

    promotions = (
        get_promotion_performance(
            **filters,
            top_n=15,
        )
    )

except Exception:
    usage = None
    promotions = None


promotion_left, promotion_right = (
    st.columns(2)
)


with promotion_left:

    if (
        usage is not None
        and not usage.empty
    ):

        figure = px.bar(
            usage,
            x="PromotionUsageType",
            y="TotalRevenue",
            color="PromotionUsageType",
            title=(
                "Promotional vs Non-Promotional Revenue"
            ),
            color_discrete_map={
                "Promotional":
                    ERG_GOLD,
                "Non-Promotional":
                    ERG_GREEN,
            },
        )


        figure.update_layout(
            showlegend=False,
            xaxis_title="",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


with promotion_right:

    if (
        promotions is not None
        and not promotions.empty
    ):

        promotion_chart = (
            promotions
            .sort_values(
                "PromotionRevenue",
                ascending=True,
            )
        )


        figure = px.bar(
            promotion_chart,
            x="PromotionRevenue",
            y="PromotionName",
            orientation="h",
            color="GrossMarginPct",
            title=(
                "Top Promotions by Revenue"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Promotion Revenue (AED)",
            yaxis_title="Promotion",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


st.caption(
    "Promotion comparisons are descriptive. Differences between "
    "promotional and non-promotional transactions do not prove uplift."
)


# =============================================================================
# A/B Experiments
# =============================================================================

st.divider()

st.subheader(
    "Controlled Experiments"
)


try:
    experiments = (
        get_experiment_summary()
    )
except Exception:
    experiments = None


if (
    experiments is not None
    and not experiments.empty
):

    figure = px.bar(
        experiments,
        x="CampaignName",
        y="ConversionRatePct",
        color="ExperimentGroup",
        barmode="group",
        title=(
            "Control vs Treatment Conversion"
        ),
        color_discrete_map={
            "Control":
                "#667085",
            "Treatment":
                ERG_GREEN,
        },
    )


    figure.update_layout(
        xaxis_title="Experiment Campaign",
        yaxis_title="Conversion Rate (%)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    with st.expander(
        "View Experiment Group Data"
    ):

        st.dataframe(
            experiments,
            use_container_width=True,
            hide_index=True,
        )


    st.caption(
        "Observed Control/Treatment differences are descriptive here. "
        "Statistical significance testing is handled separately in Python."
    )

else:

    st.info(
        "No Control/Treatment experiments available."
    )


# =============================================================================
# Campaign Detail
# =============================================================================

if (
    campaigns is not None
    and not campaigns.empty
):

    st.divider()

    st.subheader(
        "Campaign Detail"
    )


    st.dataframe(
        campaigns,
        use_container_width=True,
        hide_index=True,
    )


    st.download_button(
        label=(
            "Download Campaign Performance CSV"
        ),
        data=(
            campaigns
            .to_csv(index=False)
            .encode("utf-8-sig")
        ),
        file_name=(
            "erg_campaign_performance.csv"
        ),
        mime="text/csv",
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "vw_SalesDetail / MarketingCampaigns / CampaignCustomers • "
    "Attributed revenue is not causal incremental revenue • "
    "Attributed ROMI uses recorded gross profit and campaign cost."
)