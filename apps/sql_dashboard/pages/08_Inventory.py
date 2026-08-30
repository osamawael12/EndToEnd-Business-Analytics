"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 08 Inventory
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

from apps.sql_dashboard.queries.inventory import (
    get_inventory_by_category,
    get_inventory_by_location,
    get_inventory_kpis,
    get_inventory_snapshot_trend,
    get_inventory_status,
    get_inventory_watchlist,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Inventory Analytics",
    page_icon="📦",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Inventory Analytics",
    subtitle=(
        "Current stock position, inventory value, availability, "
        "reorder exposure and location-level stock health."
    ),
    section="EMIRATES RETAIL GROUP • INVENTORY",
)


# =============================================================================
# Filters
# =============================================================================

filters = render_global_filters()


st.info(
    "Current Inventory is a point-in-time analysis. "
    "The sidebar Start/End Date and Sales Channel do not change current "
    "inventory values. Product and Store filters remain applicable."
)


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading current inventory..."
    ):

        kpi_data = get_inventory_kpis(
            **filters
        )

except Exception as error:

    st.error(
        "Unable to load Inventory Analytics data."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if kpi_data.empty:

    st.info(
        "No inventory data available "
        "for the selected filters."
    )

    st.stop()


kpi = kpi_data.iloc[0]


# =============================================================================
# KPI Row 1
# =============================================================================

row1 = st.columns(4)


row1[0].metric(
    "On-Hand Units",
    format_count(
        kpi["OnHandQuantity"]
    ),
)


row1[1].metric(
    "Available Units",
    format_count(
        kpi["AvailableQuantity"]
    ),
)


row1[2].metric(
    "On-Hand Inventory Value",
    format_aed(
        kpi["OnHandInventoryValue"]
    ),
)


row1[3].metric(
    "Available Inventory Value",
    format_aed(
        kpi["AvailableInventoryValue"]
    ),
)


# =============================================================================
# KPI Row 2
# =============================================================================

row2 = st.columns(4)


row2[0].metric(
    "Inventory Products",
    format_count(
        kpi["InventoryProducts"]
    ),
)


row2[1].metric(
    "Inventory Locations",
    format_count(
        kpi["InventoryLocations"]
    ),
)


row2[2].metric(
    "Out-of-Stock Positions",
    format_count(
        kpi["OutOfStockPositions"]
    ),
)


row2[3].metric(
    "Out-of-Stock Rate",
    format_pct(
        kpi["OutOfStockPositionRatePct"]
    ),
)


# =============================================================================
# Inventory Health
# =============================================================================

st.divider()

st.subheader(
    "Stock Health"
)


try:
    status = get_inventory_status(
        **filters
    )
except Exception as error:

    status = None

    st.warning(
        f"Unable to load stock health: {error}"
    )


if (
    status is not None
    and not status.empty
):

    health_left, health_right = (
        st.columns(2)
    )


    color_map = {
        "Healthy": ERG_GREEN,
        "Reorder Required": ERG_GOLD,
        "Below Safety Stock": "#F79009",
        "Out of Stock": ERG_RED,
    }


    with health_left:

        figure = px.pie(
            status,
            names="InventoryStatus",
            values="InventoryPositions",
            title=(
                "Inventory Positions by Status"
            ),
            color="InventoryStatus",
            color_discrete_map=color_map,
            hole=0.45,
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with health_right:

        figure = px.bar(
            status,
            x="InventoryStatus",
            y="OnHandInventoryValue",
            color="InventoryStatus",
            title=(
                "Inventory Value by Stock Status"
            ),
            color_discrete_map=color_map,
        )


        figure.update_layout(
            showlegend=False,
            xaxis_title="Stock Status",
            yaxis_title="Inventory Value (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Location Analysis
# =============================================================================

st.divider()

st.subheader(
    "Inventory by Location"
)


try:
    locations = get_inventory_by_location(
        **filters
    )
except Exception:
    locations = None


if (
    locations is not None
    and not locations.empty
):

    location_left, location_right = (
        st.columns(2)
    )


    with location_left:

        chart_data = (
            locations
            .nlargest(
                15,
                "OnHandInventoryValue",
            )
            .sort_values(
                "OnHandInventoryValue",
                ascending=True,
            )
        )


        figure = px.bar(
            chart_data,
            x="OnHandInventoryValue",
            y="LocationName",
            orientation="h",
            color="LocationType",
            title=(
                "Inventory Value by Location"
            ),
            color_discrete_map={
                "Store": ERG_GREEN,
                "Warehouse": "#2E90FA",
            },
        )


        figure.update_layout(
            xaxis_title="On-Hand Value (AED)",
            yaxis_title="Location",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with location_right:

        chart_data = (
            locations
            .nlargest(
                15,
                "AttentionPositions",
            )
            .sort_values(
                "AttentionPositions",
                ascending=True,
            )
        )


        figure = px.bar(
            chart_data,
            x="AttentionPositions",
            y="LocationName",
            orientation="h",
            color="LocationType",
            title=(
                "Stock Attention Positions by Location"
            ),
            color_discrete_map={
                "Store": ERG_RED,
                "Warehouse": ERG_GOLD,
            },
        )


        figure.update_layout(
            xaxis_title="Positions Requiring Attention",
            yaxis_title="Location",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Category Inventory
# =============================================================================

st.divider()

st.subheader(
    "Inventory Portfolio"
)


try:
    categories = get_inventory_by_category(
        **filters
    )
except Exception:
    categories = None


if (
    categories is not None
    and not categories.empty
):

    portfolio_left, portfolio_right = (
        st.columns(2)
    )


    with portfolio_left:

        category_value = (
            categories
            .nlargest(
                12,
                "OnHandInventoryValue",
            )
            .sort_values(
                "OnHandInventoryValue",
                ascending=True,
            )
        )


        figure = px.bar(
            category_value,
            x="OnHandInventoryValue",
            y="CategoryName",
            orientation="h",
            title=(
                "Inventory Value by Category"
            ),
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="On-Hand Value (AED)",
            yaxis_title="Category",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with portfolio_right:

        category_attention = (
            categories
            .nlargest(
                12,
                "AttentionPositions",
            )
            .sort_values(
                "AttentionPositions",
                ascending=True,
            )
        )


        figure = px.bar(
            category_attention,
            x="AttentionPositions",
            y="CategoryName",
            orientation="h",
            title=(
                "Stock Risk by Category"
            ),
            color_discrete_sequence=[
                ERG_RED
            ],
        )


        figure.update_layout(
            xaxis_title="Positions Requiring Attention",
            yaxis_title="Category",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Historical Snapshot Trend
# =============================================================================

st.divider()

st.subheader(
    "Inventory Snapshot Trend"
)


try:

    trend = get_inventory_snapshot_trend(
        store_id=filters["store_id"],
        department_id=filters["department_id"],
        category_id=filters["category_id"],
        brand_id=filters["brand_id"],
    )

except Exception as error:

    trend = None

    st.warning(
        f"Unable to load inventory history: {error}"
    )


if (
    trend is not None
    and not trend.empty
):

    trend_left, trend_right = (
        st.columns(2)
    )


    with trend_left:

        figure = px.line(
            trend,
            x="SnapshotDate",
            y=[
                "OnHandQuantity",
                "AvailableQuantity",
            ],
            title=(
                "Inventory Units Over Time"
            ),
            color_discrete_sequence=[
                ERG_GREEN,
                ERG_GOLD,
            ],
        )


        figure.update_layout(
            xaxis_title="Snapshot Date",
            yaxis_title="Units",
            legend_title_text="Metric",
            hovermode="x unified",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with trend_right:

        figure = px.line(
            trend,
            x="SnapshotDate",
            y="OnHandInventoryValue",
            title=(
                "Inventory Value Over Time"
            ),
            color_discrete_sequence=[
                "#2E90FA"
            ],
        )


        figure.update_layout(
            xaxis_title="Snapshot Date",
            yaxis_title="On-Hand Value (AED)",
            hovermode="x unified",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


else:

    st.info(
        "No historical inventory snapshots "
        "available for the selected product/location filters."
    )


# =============================================================================
# Watchlist
# =============================================================================

st.divider()

st.subheader(
    "Inventory Attention Watchlist"
)


try:
    watchlist = get_inventory_watchlist(
        **filters
    )
except Exception as error:

    watchlist = None

    st.warning(
        f"Unable to load inventory watchlist: {error}"
    )


if (
    watchlist is not None
    and not watchlist.empty
):

    critical = int(
        (
            watchlist["InventoryStatus"]
            == "Out of Stock"
        ).sum()
    )


    below_safety = int(
        (
            watchlist["InventoryStatus"]
            == "Below Safety Stock"
        ).sum()
    )


    reorder = int(
        (
            watchlist["InventoryStatus"]
            == "Reorder Required"
        ).sum()
    )


    w1, w2, w3, w4 = (
        st.columns(4)
    )


    w1.metric(
        "Positions to Review",
        format_count(
            len(watchlist)
        ),
    )


    w2.metric(
        "Out of Stock",
        format_count(
            critical
        ),
    )


    w3.metric(
        "Below Safety Stock",
        format_count(
            below_safety
        ),
    )


    w4.metric(
        "Reorder Required",
        format_count(
            reorder
        ),
    )


    status_filter = st.multiselect(
        "Watchlist status",
        options=[
            "Out of Stock",
            "Below Safety Stock",
            "Reorder Required",
        ],
        default=[
            "Out of Stock",
            "Below Safety Stock",
            "Reorder Required",
        ],
    )


    filtered_watchlist = (
        watchlist[
            watchlist[
                "InventoryStatus"
            ].isin(
                status_filter
            )
        ]
    )


    st.dataframe(
        filtered_watchlist,
        use_container_width=True,
        hide_index=True,
    )


    st.download_button(
        label=(
            "Download Inventory Watchlist CSV"
        ),
        data=(
            filtered_watchlist
            .to_csv(index=False)
            .encode("utf-8-sig")
        ),
        file_name=(
            "erg_inventory_watchlist.csv"
        ),
        mime="text/csv",
    )


else:

    st.success(
        "No inventory positions currently "
        "require attention for the selected filters."
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "vw_CurrentInventoryStatus / vw_InventoryStatus • "
    "Current inventory uses the latest snapshot per product/location • "
    "Historical snapshots are not summed across dates."
)