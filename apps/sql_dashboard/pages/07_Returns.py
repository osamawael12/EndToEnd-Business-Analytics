"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 07 Returns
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

from apps.sql_dashboard.queries.returns import (
    get_brand_returns,
    get_category_returns,
    get_channel_returns,
    get_monthly_returns,
    get_product_returns,
    get_return_kpis,
)


# =============================================================================
# Page
# =============================================================================

st.set_page_config(
    page_title="ERG | Returns Analytics",
    page_icon="↩️",
    layout="wide",
)

apply_erg_theme()


render_page_header(
    title="Returns Analytics",
    subtitle=(
        "Return rates, refunds, product exposure and "
        "commercial value affected by recorded returns."
    ),
    section="EMIRATES RETAIL GROUP • RETURNS",
)


filters = render_global_filters()


st.caption(
    "The selected period refers to the original completed sale date. "
    "Returns are linked back to those sold order items."
)


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading return performance..."
    ):

        kpi_data = get_return_kpis(
            **filters
        )

except Exception as error:

    st.error(
        "Unable to load Returns Analytics data."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if kpi_data.empty:

    st.info(
        "No return data available."
    )

    st.stop()


kpi = kpi_data.iloc[0]


row1 = st.columns(4)


row1[0].metric(
    "Returned Units",
    format_count(
        kpi["TotalReturnedUnits"]
    ),
)


row1[1].metric(
    "Unit Return Rate",
    format_pct(
        kpi["UnitReturnRatePct"]
    ),
)


row1[2].metric(
    "Refund Amount",
    format_aed(
        kpi["TotalRefundAmount"]
    ),
)


row1[3].metric(
    "Refund / Revenue",
    format_pct(
        kpi["RefundToRevenuePct"]
    ),
)


row2 = st.columns(4)


row2[0].metric(
    "Units Sold",
    format_count(
        kpi["TotalUnitsSold"]
    ),
)


row2[1].metric(
    "Revenue Before Returns",
    format_aed(
        kpi["RevenueBeforeReturns"]
    ),
)


row2[2].metric(
    "Revenue After Returns",
    format_aed(
        kpi["RevenueAfterReturns"]
    ),
)


row2[3].metric(
    "Returned Order Lines",
    format_count(
        kpi["ReturnedOrderItemRows"]
    ),
)


# =============================================================================
# Monthly Trend
# =============================================================================

st.divider()

st.subheader(
    "Return Trend"
)


try:
    monthly = get_monthly_returns(
        **filters
    )
except Exception as error:

    monthly = None

    st.warning(
        f"Unable to load return trend: {error}"
    )


if (
    monthly is not None
    and not monthly.empty
):

    left, right = st.columns(2)


    with left:

        figure = px.line(
            monthly,
            x="SalesYearMonth",
            y="UnitReturnRatePct",
            markers=True,
            title=(
                "Unit Return Rate by Sale Month"
            ),
            color_discrete_sequence=[
                ERG_RED
            ],
        )

        figure.update_layout(
            xaxis_title="Original Sale Month",
            yaxis_title="Return Rate (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with right:

        figure = px.bar(
            monthly,
            x="SalesYearMonth",
            y="TotalRefundAmount",
            title=(
                "Refund Value by Original Sale Month"
            ),
            color_discrete_sequence=[
                ERG_GOLD
            ],
        )

        figure.update_layout(
            xaxis_title="Original Sale Month",
            yaxis_title="Refund Amount (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Category + Brand
# =============================================================================

st.divider()

st.subheader(
    "Portfolio Return Exposure"
)


try:
    categories = get_category_returns(
        **filters
    )
except Exception:
    categories = None


try:
    brands = get_brand_returns(
        **filters
    )
except Exception:
    brands = None


left, right = st.columns(2)


with left:

    if (
        categories is not None
        and not categories.empty
    ):

        category_data = (
            categories
            .nlargest(
                12,
                "TotalRefundAmount",
            )
            .sort_values(
                "TotalRefundAmount",
                ascending=True,
            )
        )

        figure = px.bar(
            category_data,
            x="TotalRefundAmount",
            y="CategoryName",
            orientation="h",
            color="UnitReturnRatePct",
            title=(
                "Category Refund Exposure"
            ),
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )

        figure.update_layout(
            xaxis_title="Refund Amount (AED)",
            yaxis_title="Category",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


with right:

    if (
        brands is not None
        and not brands.empty
    ):

        brand_data = (
            brands
            .nlargest(
                12,
                "TotalRefundAmount",
            )
            .sort_values(
                "TotalRefundAmount",
                ascending=True,
            )
        )

        figure = px.bar(
            brand_data,
            x="TotalRefundAmount",
            y="BrandName",
            orientation="h",
            color="UnitReturnRatePct",
            title=(
                "Brand Refund Exposure"
            ),
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )

        figure.update_layout(
            xaxis_title="Refund Amount (AED)",
            yaxis_title="Brand",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Channel
# =============================================================================

st.divider()

st.subheader(
    "Return Performance by Sales Channel"
)


try:
    channels = get_channel_returns(
        **filters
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
            x="ChannelName",
            y="UnitReturnRatePct",
            color="UnitReturnRatePct",
            title=(
                "Unit Return Rate by Channel"
            ),
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )

        figure.update_layout(
            xaxis_title="Sales Channel",
            yaxis_title="Return Rate (%)",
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
            x="ChannelName",
            y="TotalRefundAmount",
            title=(
                "Refund Amount by Channel"
            ),
            color_discrete_sequence=[
                ERG_RED
            ],
        )

        figure.update_layout(
            xaxis_title="Sales Channel",
            yaxis_title="Refund Amount (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Products
# =============================================================================

st.divider()

st.subheader(
    "Product Return Watchlist"
)


try:
    products = get_product_returns(
        **filters
    )
except Exception as error:

    products = None

    st.warning(
        f"Unable to load product returns: {error}"
    )


if (
    products is not None
    and not products.empty
):

    returned_products = (
        products[
            products[
                "TotalReturnedUnits"
            ] > 0
        ]
        .copy()
    )


    if not returned_products.empty:

        ranking_metric = st.selectbox(
            "Rank returned products by",
            options=[
                "TotalRefundAmount",
                "UnitReturnRatePct",
                "TotalReturnedUnits",
            ],
            format_func=lambda value: {
                "TotalRefundAmount":
                    "Refund Amount",

                "UnitReturnRatePct":
                    "Unit Return Rate",

                "TotalReturnedUnits":
                    "Returned Units",
            }[value],
        )


        top_n = st.slider(
            "Products to display",
            min_value=5,
            max_value=30,
            value=15,
            step=5,
        )


        chart_data = (
            returned_products
            .nlargest(
                top_n,
                ranking_metric,
            )
            .sort_values(
                ranking_metric,
                ascending=True,
            )
        )


        figure = px.bar(
            chart_data,
            x=ranking_metric,
            y="ProductName",
            orientation="h",
            color="UnitReturnRatePct",
            hover_data=[
                "SKU",
                "BrandName",
                "CategoryName",
                "TotalUnitsSold",
                "TotalReturnedUnits",
                "TotalRefundAmount",
            ],
            title=(
                "Products with Recorded Returns"
            ),
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )


        figure.update_layout(
            yaxis_title="Product",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


        with st.expander(
            "View Product Return Detail"
        ):

            st.dataframe(
                returned_products,
                use_container_width=True,
                hide_index=True,
            )


        st.download_button(
            label=(
                "Download Product Returns CSV"
            ),
            data=(
                returned_products
                .to_csv(index=False)
                .encode("utf-8-sig")
            ),
            file_name=(
                "erg_product_returns.csv"
            ),
            mime="text/csv",
        )


    else:

        st.success(
            "No recorded returns for the "
            "selected sales population."
        )


# =============================================================================
# Interpretation
# =============================================================================

st.divider()


st.info(
    "Revenue After Returns = recorded sales revenue minus recorded refund "
    "amount. Gross Profit After Refunds is an analytical estimate because "
    "returned inventory cost recovery or write-off cost is not recorded "
    "explicitly in the current schema."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Source: BusinessAnalyticsDB • "
    "vw_SalesDetail / vw_ReturnAnalysis • "
    "Sales and returns are aggregated separately to prevent duplication • "
    "Return rates use completed sold units as the denominator."
)