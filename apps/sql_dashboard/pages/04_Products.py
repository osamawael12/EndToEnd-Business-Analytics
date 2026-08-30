"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 04 Products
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
from apps.sql_dashboard.queries.products import (
    get_brand_performance,
    get_category_performance,
    get_discount_band_performance,
    get_margin_opportunities,
    get_product_kpis,
    get_product_matrix,
    get_product_pareto,
    get_product_performance,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Product Analytics",
    page_icon="📦",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Product Analytics",
    subtitle=(
        "Portfolio performance, profitability, product mix, "
        "discount economics and commercial concentration."
    ),
    section="EMIRATES RETAIL GROUP • PRODUCTS",
)


# =============================================================================
# Filters
# =============================================================================

filters = render_global_filters()


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading product performance..."
    ):

        kpi_data = get_product_kpis(
            **filters
        )

except Exception as error:

    st.error(
        "Unable to load Product Analytics data."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if kpi_data.empty:

    st.info(
        "No product data available "
        "for the selected filters."
    )

    st.stop()


kpi = kpi_data.iloc[0]


# =============================================================================
# KPI Row 1
# =============================================================================

row1 = st.columns(4)


row1[0].metric(
    "Products Sold",
    format_count(
        kpi["ProductsSold"]
    ),
)


row1[1].metric(
    "Units Sold",
    format_count(
        kpi["TotalUnitsSold"]
    ),
)


row1[2].metric(
    "Product Revenue",
    format_aed(
        kpi["TotalRevenue"]
    ),
)


row1[3].metric(
    "Gross Profit",
    format_aed(
        kpi["TotalGrossProfit"]
    ),
)


# =============================================================================
# KPI Row 2
# =============================================================================

row2 = st.columns(4)


row2[0].metric(
    "Gross Margin",
    format_pct(
        kpi["GrossMarginPct"]
    ),
)


row2[1].metric(
    "Average Selling Price",
    format_aed(
        kpi["AverageSellingPrice"]
    ),
)


row2[2].metric(
    "Effective Discount",
    format_pct(
        kpi["EffectiveDiscountRatePct"]
    ),
)


row2[3].metric(
    "Brands Sold",
    format_count(
        kpi["BrandsSold"]
    ),
)


# =============================================================================
# Product Hierarchy
# =============================================================================

st.divider()

st.subheader(
    "Portfolio Mix"
)


try:
    categories = (
        get_category_performance(
            **filters
        )
    )
except Exception:
    categories = None


try:
    brands = (
        get_brand_performance(
            **filters
        )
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
                "TotalRevenue",
            )
            .sort_values(
                "TotalRevenue",
                ascending=True,
            )
        )


        figure = px.bar(
            category_data,
            x="TotalRevenue",
            y="CategoryName",
            orientation="h",
            color="GrossMarginPct",
            title=(
                "Category Revenue and Margin"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Revenue (AED)",
            yaxis_title="Category",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    else:

        st.info(
            "No category data available."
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
                "TotalRevenue",
            )
            .sort_values(
                "TotalRevenue",
                ascending=True,
            )
        )


        figure = px.bar(
            brand_data,
            x="TotalRevenue",
            y="BrandName",
            orientation="h",
            color="GrossMarginPct",
            title=(
                "Brand Revenue and Margin"
            ),
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Revenue (AED)",
            yaxis_title="Brand",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    else:

        st.info(
            "No brand data available."
        )


# =============================================================================
# Product Performance Matrix
# =============================================================================

st.divider()

st.subheader(
    "Product Performance Matrix"
)


try:
    matrix = get_product_matrix(
        **filters
    )
except Exception as error:
    matrix = None

    st.warning(
        f"Unable to load product matrix: {error}"
    )


if (
    matrix is not None
    and not matrix.empty
):

    figure = px.scatter(
        matrix,
        x="TotalRevenue",
        y="GrossMarginPct",
        size="TotalUnitsSold",
        color="ProductClassification",
        hover_name="ProductName",
        hover_data=[
            "SKU",
            "BrandName",
            "CategoryName",
            "TotalGrossProfit",
        ],
        title=(
            "Revenue vs Gross Margin by Product"
        ),
        color_discrete_map={
            "Star Product": ERG_GREEN,
            "Volume Driver / Margin Opportunity":
                ERG_GOLD,
            "Niche High Margin": "#2E90FA",
            "Low Performer": "#98A2B3",
        },
    )


    average_revenue = float(
        matrix[
            "AverageProductRevenue"
        ].iloc[0]
        or 0
    )


    portfolio_margin = float(
        matrix[
            "PortfolioGrossMarginPct"
        ].iloc[0]
        or 0
    )


    figure.add_vline(
        x=average_revenue,
        line_dash="dash",
        line_color="#667085",
    )


    figure.add_hline(
        y=portfolio_margin,
        line_dash="dash",
        line_color="#667085",
    )


    figure.update_layout(
        xaxis_title="Revenue (AED)",
        yaxis_title="Gross Margin (%)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    matrix_summary = (
        matrix
        .groupby(
            "ProductClassification",
            as_index=False,
        )
        .agg(
            Products=(
                "ProductID",
                "count",
            ),
            Revenue=(
                "TotalRevenue",
                "sum",
            ),
            GrossProfit=(
                "TotalGrossProfit",
                "sum",
            ),
        )
    )


    with st.expander(
        "View Portfolio Classification"
    ):

        st.dataframe(
            matrix_summary,
            use_container_width=True,
            hide_index=True,
        )


# =============================================================================
# Top Products
# =============================================================================

st.divider()

st.subheader(
    "Product Ranking"
)


try:
    products = get_product_performance(
        **filters
    )
except Exception as error:
    products = None

    st.warning(
        f"Unable to load product ranking: {error}"
    )


if (
    products is not None
    and not products.empty
):

    ranking_metric = st.selectbox(
        "Rank products by",
        options=[
            "TotalRevenue",
            "TotalGrossProfit",
            "TotalUnitsSold",
        ],
        format_func=lambda value: {
            "TotalRevenue": "Revenue",
            "TotalGrossProfit":
                "Gross Profit",
            "TotalUnitsSold":
                "Units Sold",
        }[value],
    )


    top_n = st.slider(
        "Number of products to display",
        min_value=5,
        max_value=30,
        value=15,
        step=5,
    )


    ranked = (
        products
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
        ranked,
        x=ranking_metric,
        y="ProductName",
        orientation="h",
        color="GrossMarginPct",
        title=(
            f"Top {top_n} Products"
        ),
        color_continuous_scale=[
            ERG_RED,
            ERG_GOLD,
            ERG_GREEN,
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


# =============================================================================
# Discount Profitability
# =============================================================================

st.divider()

st.subheader(
    "Discount & Margin Economics"
)


try:
    discount = (
        get_discount_band_performance(
            **filters
        )
    )
except Exception:
    discount = None


if (
    discount is not None
    and not discount.empty
):

    discount_left, discount_right = (
        st.columns(2)
    )


    with discount_left:

        figure = px.bar(
            discount,
            x="DiscountBand",
            y="TotalRevenue",
            title=(
                "Revenue by Discount Band"
            ),
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="Discount Band",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with discount_right:

        figure = px.line(
            discount,
            x="DiscountBand",
            y="GrossMarginPct",
            markers=True,
            title=(
                "Gross Margin by Discount Band"
            ),
            color_discrete_sequence=[
                ERG_RED
            ],
        )


        figure.update_layout(
            xaxis_title="Discount Band",
            yaxis_title="Gross Margin (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    st.caption(
        "Discount and margin relationships "
        "are descriptive associations and "
        "should not be interpreted as causal."
    )


# =============================================================================
# Product Pareto
# =============================================================================

st.divider()

st.subheader(
    "Portfolio Concentration"
)


try:
    pareto = get_product_pareto(
        **filters
    )
except Exception:
    pareto = None


if (
    pareto is not None
    and not pareto.empty
):

    threshold_rows = (
        pareto[
            pareto[
                "CumulativeRevenuePct"
            ] >= 80
        ]
    )


    if not threshold_rows.empty:

        threshold = (
            threshold_rows.iloc[0]
        )


        p1, p2, p3 = st.columns(3)


        p1.metric(
            "Products for ≥80% Revenue",
            format_count(
                threshold[
                    "ProductRank"
                ]
            ),
        )


        p2.metric(
            "Share of Products Required",
            format_pct(
                threshold[
                    "CumulativeProductPct"
                ]
            ),
        )


        p3.metric(
            "Revenue Covered",
            format_pct(
                threshold[
                    "CumulativeRevenuePct"
                ]
            ),
        )


    figure = px.line(
        pareto,
        x="CumulativeProductPct",
        y="CumulativeRevenuePct",
        title=(
            "Product Revenue Pareto Curve"
        ),
        color_discrete_sequence=[
            ERG_GREEN
        ],
    )


    figure.add_hline(
        y=80,
        line_dash="dash",
        line_color=ERG_RED,
    )


    figure.update_layout(
        xaxis_title=(
            "Cumulative Products (%)"
        ),
        yaxis_title=(
            "Cumulative Revenue (%)"
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


# =============================================================================
# Margin Opportunity Watchlist
# =============================================================================

st.divider()

st.subheader(
    "Margin Opportunity Watchlist"
)


try:
    opportunities = (
        get_margin_opportunities(
            **filters
        )
    )
except Exception:
    opportunities = None


if (
    opportunities is not None
    and not opportunities.empty
):

    opportunity_revenue = (
        opportunities[
            "TotalRevenue"
        ].sum()
    )


    portfolio_revenue = float(
        kpi["TotalRevenue"]
        or 0
    )


    if portfolio_revenue:

        opportunity_share = (
            100.0
            * opportunity_revenue
            / portfolio_revenue
        )

    else:

        opportunity_share = 0.0


    o1, o2, o3 = st.columns(3)


    o1.metric(
        "Products to Review",
        format_count(
            len(opportunities)
        ),
    )


    o2.metric(
        "Revenue Represented",
        format_aed(
            opportunity_revenue
        ),
    )


    o3.metric(
        "Portfolio Revenue Share",
        format_pct(
            opportunity_share
        ),
    )


    st.caption(
        "Products shown here have above-average "
        "revenue but gross margin below the "
        "selected portfolio benchmark."
    )


    st.dataframe(
        opportunities,
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# Product Data
# =============================================================================

if (
    products is not None
    and not products.empty
):

    with st.expander(
        "View Detailed Product Performance"
    ):

        st.dataframe(
            products,
            use_container_width=True,
            hide_index=True,
        )


    csv_data = (
        products
        .to_csv(
            index=False
        )
        .encode(
            "utf-8-sig"
        )
    )


    st.download_button(
        label=(
            "Download Product Performance CSV"
        ),
        data=csv_data,
        file_name=(
            "erg_product_performance.csv"
        ),
        mime="text/csv",
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "dbo.vw_SalesDetail • "
    "Completed orders only • "
    "Revenue and gross profit before returns • "
    "Gross profit is not accounting net profit."
)