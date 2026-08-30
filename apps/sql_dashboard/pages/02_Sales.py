"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 02 Sales
===============================================================================
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from apps.sql_dashboard.components.filters import render_global_filters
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
from apps.sql_dashboard.queries.sales import (
    get_brand_sales,
    get_category_sales,
    get_channel_sales,
    get_day_of_week_sales,
    get_department_sales,
    get_monthly_sales,
    get_order_value_distribution,
    get_sales_kpis,
    get_top_products,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Sales Analytics",
    page_icon="📈",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Sales Analytics",
    subtitle=(
        "Detailed commercial performance across time, channels, "
        "product hierarchy, order economics and customer purchasing."
    ),
    section="EMIRATES RETAIL GROUP • SALES",
)


# =============================================================================
# Filters
# =============================================================================

filters = render_global_filters()


# =============================================================================
# KPI Summary
# =============================================================================

try:
    with st.spinner("Loading sales performance..."):
        kpi_data = get_sales_kpis(**filters)

except Exception as error:
    st.error("Unable to load Sales Analytics data.")

    with st.expander("Technical Details"):
        st.code(str(error))

    st.stop()


if kpi_data.empty:
    st.info("No sales data available for the selected filters.")
    st.stop()


kpi = kpi_data.iloc[0]


row1 = st.columns(4)

row1[0].metric(
    "Net Revenue",
    format_aed(kpi["TotalRevenue"]),
)

row1[1].metric(
    "Gross Profit",
    format_aed(kpi["TotalGrossProfit"]),
)

row1[2].metric(
    "Gross Margin",
    format_pct(kpi["GrossMarginPct"]),
)

row1[3].metric(
    "Completed Orders",
    format_count(kpi["TotalOrders"]),
)


row2 = st.columns(4)

row2[0].metric(
    "Units Sold",
    format_count(kpi["TotalUnitsSold"]),
)

row2[1].metric(
    "Average Order Value",
    format_aed(kpi["AverageOrderValue"]),
)

row2[2].metric(
    "Average Selling Price",
    format_aed(kpi["AverageSellingPrice"]),
)

row2[3].metric(
    "Effective Discount",
    format_pct(kpi["EffectiveDiscountRatePct"]),
)


# =============================================================================
# Monthly Performance
# =============================================================================

st.divider()
st.subheader("Sales Trend")


try:
    monthly = get_monthly_sales(**filters)
except Exception as error:
    monthly = None
    st.warning(f"Unable to load monthly sales: {error}")


if monthly is not None and not monthly.empty:

    revenue_chart = px.line(
        monthly,
        x="SalesYearMonth",
        y=["TotalRevenue", "TotalGrossProfit"],
        markers=True,
        title="Monthly Revenue and Gross Profit",
        color_discrete_sequence=[
            ERG_GREEN,
            ERG_GOLD,
        ],
    )

    revenue_chart.update_layout(
        xaxis_title="Month",
        yaxis_title="AED",
        legend_title_text="Metric",
        hovermode="x unified",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        revenue_chart,
        use_container_width=True,
    )


    trend_left, trend_right = st.columns(2)


    with trend_left:

        orders_chart = px.bar(
            monthly,
            x="SalesYearMonth",
            y="TotalOrders",
            title="Monthly Completed Orders",
            color_discrete_sequence=[ERG_GREEN],
        )

        orders_chart.update_layout(
            xaxis_title="Month",
            yaxis_title="Orders",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            orders_chart,
            use_container_width=True,
        )


    with trend_right:

        margin_chart = px.line(
            monthly,
            x="SalesYearMonth",
            y="GrossMarginPct",
            markers=True,
            title="Monthly Gross Margin",
            color_discrete_sequence=[ERG_RED],
        )

        margin_chart.update_layout(
            xaxis_title="Month",
            yaxis_title="Gross Margin (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            margin_chart,
            use_container_width=True,
        )


else:
    st.info("No monthly performance data available.")


# =============================================================================
# Channel + Day of Week
# =============================================================================

st.divider()
st.subheader("Sales Mix")

mix_left, mix_right = st.columns(2)


with mix_left:

    try:
        channels = get_channel_sales(**filters)
    except Exception:
        channels = None

    if channels is not None and not channels.empty:

        channel_chart = px.bar(
            channels,
            x="ChannelName",
            y="TotalRevenue",
            color="ChannelName",
            title="Revenue by Sales Channel",
            color_discrete_sequence=[
                ERG_GREEN,
                ERG_RED,
                ERG_GOLD,
                "#344054",
                "#2E90FA",
            ],
        )

        channel_chart.update_layout(
            showlegend=False,
            xaxis_title="Channel",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            channel_chart,
            use_container_width=True,
        )

    else:
        st.info("No channel data available.")


with mix_right:

    try:
        weekdays = get_day_of_week_sales(**filters)
    except Exception:
        weekdays = None

    if weekdays is not None and not weekdays.empty:

        day_order = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ]

        day_chart = px.bar(
            weekdays,
            x="DayOfWeekName",
            y="TotalRevenue",
            title="Revenue by Day of Week",
            category_orders={
                "DayOfWeekName": day_order
            },
            color_discrete_sequence=[ERG_GOLD],
        )

        day_chart.update_layout(
            xaxis_title="Day",
            yaxis_title="Revenue (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            day_chart,
            use_container_width=True,
        )

    else:
        st.info("No day-of-week data available.")


# =============================================================================
# Product Hierarchy
# =============================================================================

st.divider()
st.subheader("Product Portfolio Performance")


try:
    departments = get_department_sales(**filters)
except Exception:
    departments = None


try:
    categories = get_category_sales(**filters)
except Exception:
    categories = None


product_left, product_right = st.columns(2)


with product_left:

    if departments is not None and not departments.empty:

        department_chart = px.bar(
            departments.sort_values(
                "TotalRevenue",
                ascending=True,
            ),
            x="TotalRevenue",
            y="DepartmentName",
            orientation="h",
            title="Revenue by Department",
            color_discrete_sequence=[ERG_GREEN],
        )

        department_chart.update_layout(
            xaxis_title="Revenue (AED)",
            yaxis_title="Department",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            department_chart,
            use_container_width=True,
        )

    else:
        st.info("No department data available.")


with product_right:

    if categories is not None and not categories.empty:

        top_categories = (
            categories
            .nlargest(10, "TotalRevenue")
            .sort_values(
                "TotalRevenue",
                ascending=True,
            )
        )

        category_chart = px.bar(
            top_categories,
            x="TotalRevenue",
            y="CategoryName",
            orientation="h",
            title="Top Categories by Revenue",
            color_discrete_sequence=[ERG_GOLD],
        )

        category_chart.update_layout(
            xaxis_title="Revenue (AED)",
            yaxis_title="Category",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True,
        )

    else:
        st.info("No category data available.")


# =============================================================================
# Brands + Order Value
# =============================================================================

brand_left, order_right = st.columns(2)


with brand_left:

    try:
        brands = get_brand_sales(**filters)
    except Exception:
        brands = None

    if brands is not None and not brands.empty:

        top_brands = (
            brands
            .nlargest(10, "TotalRevenue")
            .sort_values(
                "TotalRevenue",
                ascending=True,
            )
        )

        brand_chart = px.bar(
            top_brands,
            x="TotalRevenue",
            y="BrandName",
            orientation="h",
            title="Top Brands by Revenue",
            color_discrete_sequence=[ERG_GREEN],
        )

        brand_chart.update_layout(
            xaxis_title="Revenue (AED)",
            yaxis_title="Brand",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            brand_chart,
            use_container_width=True,
        )

    else:
        st.info("No brand data available.")


with order_right:

    try:
        order_values = (
            get_order_value_distribution(
                **filters
            )
        )
    except Exception:
        order_values = None

    if (
        order_values is not None
        and not order_values.empty
    ):

        order_value_chart = px.bar(
            order_values,
            x="OrderValueBand",
            y="TotalOrders",
            title="Order Value Distribution",
            color_discrete_sequence=[ERG_RED],
        )

        order_value_chart.update_layout(
            xaxis_title="Order Value Band (AED)",
            yaxis_title="Completed Orders",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )

        st.plotly_chart(
            order_value_chart,
            use_container_width=True,
        )

    else:
        st.info("No order value data available.")


# =============================================================================
# Top Products
# =============================================================================

st.divider()
st.subheader("Top Products")


top_n = st.slider(
    "Number of products",
    min_value=5,
    max_value=30,
    value=15,
    step=5,
)


try:
    products = get_top_products(
        **filters,
        top_n=top_n,
    )
except Exception as error:
    products = None
    st.warning(f"Unable to load products: {error}")


if products is not None and not products.empty:

    product_chart_data = (
        products
        .sort_values(
            "TotalRevenue",
            ascending=True,
        )
    )

    product_chart = px.bar(
        product_chart_data,
        x="TotalRevenue",
        y="ProductName",
        orientation="h",
        title=f"Top {top_n} Products by Revenue",
        color="GrossMarginPct",
        color_continuous_scale=[
            ERG_RED,
            ERG_GOLD,
            ERG_GREEN,
        ],
    )

    product_chart.update_layout(
        xaxis_title="Revenue (AED)",
        yaxis_title="Product",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        product_chart,
        use_container_width=True,
    )


    with st.expander("View Product Performance Data"):

        st.dataframe(
            products,
            use_container_width=True,
            hide_index=True,
        )


    csv_data = (
        products
        .to_csv(index=False)
        .encode("utf-8-sig")
    )

    st.download_button(
        label="Download Product Performance CSV",
        data=csv_data,
        file_name="erg_sales_product_performance.csv",
        mime="text/csv",
    )

else:
    st.info(
        "No product performance data available "
        "for the selected filters."
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()

render_footer(
    "Source: BusinessAnalyticsDB • "
    "dbo.vw_SalesDetail • "
    "Completed orders only • "
    "Revenue before returns."
)