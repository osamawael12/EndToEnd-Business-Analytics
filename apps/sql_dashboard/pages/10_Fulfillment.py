"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 10 Fulfillment
===============================================================================
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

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

from apps.sql_dashboard.queries.fulfillment import (
    get_carrier_performance,
    get_delivery_status,
    get_delivery_time_distribution,
    get_emirate_fulfillment,
    get_fulfillment_date_range,
    get_fulfillment_exceptions,
    get_fulfillment_kpis,
    get_monthly_fulfillment,
)


# =============================================================================
# Page
# =============================================================================

st.set_page_config(
    page_title="ERG | Fulfillment Analytics",
    page_icon="🚚",
    layout="wide",
)

apply_erg_theme()


render_page_header(
    title="Fulfillment Analytics",
    subtitle=(
        "Shipment volume, delivery reliability, carrier performance, "
        "delivery speed and operational fulfillment exceptions."
    ),
    section="EMIRATES RETAIL GROUP • FULFILLMENT",
)


# =============================================================================
# Fulfillment Date Range
# =============================================================================

try:

    date_range = (
        get_fulfillment_date_range()
    )

except Exception as error:

    st.error(
        "Unable to determine fulfillment date range."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if date_range.empty:

    st.info(
        "No fulfillment data available."
    )

    st.stop()


minimum_date = (
    date_range.iloc[0]["MinimumDate"]
)

maximum_date = (
    date_range.iloc[0]["MaximumDate"]
)


if minimum_date is None or maximum_date is None:

    st.info(
        "No shipment dates available."
    )

    st.stop()


minimum_date = (
    minimum_date.date()
    if hasattr(minimum_date, "date")
    else minimum_date
)


maximum_date = (
    maximum_date.date()
    if hasattr(maximum_date, "date")
    else maximum_date
)


# =============================================================================
# Sidebar Filters
# =============================================================================

st.sidebar.header(
    "Fulfillment Filters"
)


start_date = st.sidebar.date_input(
    "Order Start Date",
    value=minimum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="fulfillment_start_date",
)


end_date = st.sidebar.date_input(
    "Order End Date",
    value=maximum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="fulfillment_end_date",
)


if start_date > end_date:

    st.sidebar.error(
        "Start Date cannot be after End Date."
    )

    st.stop()


# =============================================================================
# Emirate Filter
# =============================================================================

from apps.sql_dashboard.queries.common import (
    get_emirates,
)


emirates = get_emirates()


selected_emirate = (
    st.sidebar.selectbox(
        "Billing Emirate",
        options=[
            "All",
            *emirates[
                "EmirateName"
            ].tolist(),
        ],
        key="fulfillment_emirate",
    )
)


if selected_emirate == "All":

    emirate_id = None

else:

    emirate_id = int(
        emirates.loc[
            emirates["EmirateName"]
            == selected_emirate,
            "EmirateID",
        ].iloc[0]
    )


params = {
    "start_date": start_date,
    "end_date": end_date,
    "emirate_id": emirate_id,
}


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading fulfillment performance..."
    ):

        kpi_data = get_fulfillment_kpis(
            **params
        )

except Exception as error:

    st.error(
        "Unable to load Fulfillment Analytics."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


kpi = kpi_data.iloc[0]


row1 = st.columns(4)


row1[0].metric(
    "Total Shipments",
    format_count(
        kpi["TotalShipments"]
    ),
)


row1[1].metric(
    "Delivered Shipments",
    format_count(
        kpi["DeliveredShipments"]
    ),
)


row1[2].metric(
    "On-Time Delivery",
    format_pct(
        kpi["OnTimeDeliveryRatePct"]
    ),
)


average_days = float(
    kpi["AverageDeliveryTimeDays"]
    or 0
)


row1[3].metric(
    "Avg. Delivery Time",
    f"{average_days:,.1f} days",
)


row2 = st.columns(4)


row2[0].metric(
    "Orders with Shipments",
    format_count(
        kpi["OrdersWithShipments"]
    ),
)


row2[1].metric(
    "Active Carriers",
    format_count(
        kpi["ActiveCarriers"]
    ),
)


row2[2].metric(
    "Undelivered Shipments",
    format_count(
        kpi["UndeliveredShipments"]
    ),
)


attempts = float(
    kpi["AverageDeliveryAttempts"]
    or 0
)


row2[3].metric(
    "Avg. Delivery Attempts",
    f"{attempts:,.2f}",
)


st.caption(
    "Fulfillment metrics use Shipment grain. "
    "An order can have more than one shipment."
)


# =============================================================================
# Monthly Trend
# =============================================================================

st.divider()

st.subheader(
    "Fulfillment Trend"
)


try:

    monthly = get_monthly_fulfillment(
        **params
    )

except Exception:
    monthly = None


if (
    monthly is not None
    and not monthly.empty
):

    trend_left, trend_right = (
        st.columns(2)
    )


    with trend_left:

        figure = px.line(
            monthly,
            x="YearMonth",
            y="TotalShipments",
            markers=True,
            title="Monthly Shipment Volume",
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="Month",
            yaxis_title="Shipments",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with trend_right:

        figure = px.line(
            monthly,
            x="YearMonth",
            y="OnTimeDeliveryRatePct",
            markers=True,
            title="Monthly On-Time Delivery Rate",
            color_discrete_sequence=[
                ERG_GOLD
            ],
        )


        figure.update_layout(
            xaxis_title="Month",
            yaxis_title="On-Time Delivery (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Delivery Status + Speed
# =============================================================================

st.divider()

st.subheader(
    "Delivery Performance"
)


try:

    status = get_delivery_status(
        **params
    )

    delivery_time = (
        get_delivery_time_distribution(
            **params
        )
    )

except Exception:
    status = None
    delivery_time = None


delivery_left, delivery_right = (
    st.columns(2)
)


with delivery_left:

    if (
        status is not None
        and not status.empty
    ):

        figure = px.pie(
            status,
            names="DeliveryPerformanceStatus",
            values="TotalShipments",
            title="Delivery Performance Status",
            hole=0.45,
            color="DeliveryPerformanceStatus",
            color_discrete_map={
                "On Time": ERG_GREEN,
                "Late": ERG_RED,
                "Not Delivered": ERG_GOLD,
            },
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


with delivery_right:

    if (
        delivery_time is not None
        and not delivery_time.empty
    ):

        figure = px.bar(
            delivery_time,
            x="DeliveryBand",
            y="TotalShipments",
            title="Delivery Time Distribution",
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="Delivery Time",
            yaxis_title="Shipments",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Carrier Performance
# =============================================================================

st.divider()

st.subheader(
    "Carrier Performance"
)


try:

    carriers = get_carrier_performance(
        **params
    )

except Exception as error:

    carriers = None

    st.warning(
        f"Unable to load carrier performance: {error}"
    )


if (
    carriers is not None
    and not carriers.empty
):

    carrier_left, carrier_right = (
        st.columns(2)
    )


    with carrier_left:

        figure = px.bar(
            carriers,
            x="CarrierName",
            y="OnTimeDeliveryRatePct",
            color="AverageDeliveryTimeDays",
            title="Carrier On-Time Delivery Rate",
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )


        figure.update_layout(
            xaxis_title="Carrier",
            yaxis_title="On-Time Delivery (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with carrier_right:

        figure = px.scatter(
            carriers,
            x="AverageDeliveryTimeDays",
            y="OnTimeDeliveryRatePct",
            size="TotalShipments",
            color="AverageDeliveryAttempts",
            hover_name="CarrierName",
            title="Carrier Reliability Matrix",
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )


        figure.update_layout(
            xaxis_title="Average Delivery Days",
            yaxis_title="On-Time Delivery (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Geographic Delivery
# =============================================================================

st.divider()

st.subheader(
    "Geographic Fulfillment"
)


try:

    geography = get_emirate_fulfillment(
        **params
    )

except Exception:
    geography = None


if (
    geography is not None
    and not geography.empty
):

    geo_left, geo_right = st.columns(2)


    with geo_left:

        figure = px.bar(
            geography,
            x="BillingEmirateName",
            y="TotalShipments",
            color="OnTimeDeliveryRatePct",
            title="Shipments by Billing Emirate",
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Emirate",
            yaxis_title="Shipments",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with geo_right:

        figure = px.bar(
            geography,
            x="BillingEmirateName",
            y="AverageDeliveryTimeDays",
            title="Average Delivery Time by Emirate",
            color_discrete_sequence=[
                ERG_GOLD
            ],
        )


        figure.update_layout(
            xaxis_title="Emirate",
            yaxis_title="Average Delivery Days",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Fulfillment Exceptions
# =============================================================================

st.divider()

st.subheader(
    "Fulfillment Exception Watchlist"
)


try:

    exceptions = (
        get_fulfillment_exceptions(
            **params
        )
    )

except Exception as error:

    exceptions = None

    st.warning(
        f"Unable to load fulfillment exceptions: {error}"
    )


if (
    exceptions is not None
    and not exceptions.empty
):

    late_count = int(
        (
            exceptions[
                "DeliveryPerformanceStatus"
            ] == "Late"
        ).sum()
    )


    undelivered_count = int(
        (
            exceptions[
                "DeliveryPerformanceStatus"
            ] == "Not Delivered"
        ).sum()
    )


    multiple_attempts = int(
        (
            exceptions[
                "DeliveryAttemptCount"
            ] > 1
        ).sum()
    )


    e1, e2, e3 = st.columns(3)


    e1.metric(
        "Late Shipments",
        format_count(
            late_count
        ),
    )


    e2.metric(
        "Not Delivered",
        format_count(
            undelivered_count
        ),
    )


    e3.metric(
        "Multiple Attempts",
        format_count(
            multiple_attempts
        ),
    )


    st.dataframe(
        exceptions,
        use_container_width=True,
        hide_index=True,
    )


    st.download_button(
        label="Download Fulfillment Exceptions CSV",
        data=(
            exceptions
            .to_csv(index=False)
            .encode("utf-8-sig")
        ),
        file_name=(
            "erg_fulfillment_exceptions.csv"
        ),
        mime="text/csv",
    )


else:

    st.success(
        "No fulfillment exceptions found "
        "for the selected period."
    )


# =============================================================================
# Shipping Fee Context
# =============================================================================

st.divider()


shipping_fees = float(
    kpi["RecordedShippingFees"]
    or 0
)


st.metric(
    "Recorded Shipping Fees",
    format_aed(
        shipping_fees
    ),
)


st.caption(
    "ShippingFee is presented as operational context only. "
    "It is not classified here as revenue or expense because "
    "the accounting meaning is not defined by the current KPI specification."
)


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "dbo.vw_FulfillmentPerformance • "
    "Grain: one row per shipment • "
    "On-time rate denominator includes delivered shipments only."
)