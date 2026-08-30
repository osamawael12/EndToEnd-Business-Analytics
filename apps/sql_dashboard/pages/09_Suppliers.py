"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 09 Suppliers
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

from apps.sql_dashboard.queries.suppliers import (
    get_monthly_procurement,
    get_procurement_date_range,
    get_procurement_exceptions,
    get_receipt_status,
    get_supplier_kpis,
    get_supplier_performance,
    get_supplier_watchlist,
)


# =============================================================================
# Page
# =============================================================================

st.set_page_config(
    page_title="ERG | Supplier Analytics",
    page_icon="🚚",
    layout="wide",
)

apply_erg_theme()


render_page_header(
    title="Supplier Analytics",
    subtitle=(
        "Procurement spend, supplier fulfillment, receipt performance, "
        "lead times, rejection rates and operational exceptions."
    ),
    section="EMIRATES RETAIL GROUP • SUPPLIERS",
)


# =============================================================================
# Procurement Filters
# =============================================================================

try:

    date_range = (
        get_procurement_date_range()
    )

except Exception as error:

    st.error(
        "Unable to determine procurement date range."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


if date_range.empty:

    st.info(
        "No procurement data available."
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
        "No procurement dates available."
    )

    st.stop()


minimum_date = minimum_date.date() \
    if hasattr(minimum_date, "date") \
    else minimum_date

maximum_date = maximum_date.date() \
    if hasattr(maximum_date, "date") \
    else maximum_date


st.sidebar.header(
    "Procurement Filters"
)


start_date = st.sidebar.date_input(
    "PO Start Date",
    value=minimum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="supplier_start_date",
)


end_date = st.sidebar.date_input(
    "PO End Date",
    value=maximum_date,
    min_value=minimum_date,
    max_value=maximum_date,
    key="supplier_end_date",
)


if start_date > end_date:

    st.sidebar.error(
        "PO Start Date cannot be after PO End Date."
    )

    st.stop()


st.sidebar.caption(
    "Supplier analytics use Purchase Order dates, "
    "not commercial sales dates."
)


query_params = {
    "start_date": start_date,
    "end_date": end_date,
}


# =============================================================================
# KPI Summary
# =============================================================================

try:

    with st.spinner(
        "Loading procurement performance..."
    ):

        kpi_data = get_supplier_kpis(
            **query_params
        )

except Exception as error:

    st.error(
        "Unable to load Supplier Analytics."
    )

    with st.expander(
        "Technical Details"
    ):
        st.code(str(error))

    st.stop()


kpi = kpi_data.iloc[0]


row1 = st.columns(4)


row1[0].metric(
    "Active Suppliers",
    format_count(
        kpi["ActiveSuppliers"]
    ),
)


row1[1].metric(
    "Purchase Orders",
    format_count(
        kpi["TotalPurchaseOrders"]
    ),
)


row1[2].metric(
    "Procurement Spend",
    format_aed(
        kpi["ProcurementSpend"]
    ),
)


row1[3].metric(
    "Receipt Rate",
    format_pct(
        kpi["ReceiptRatePct"]
    ),
)


row2 = st.columns(4)


row2[0].metric(
    "Ordered Units",
    format_count(
        kpi["OrderedQuantity"]
    ),
)


row2[1].metric(
    "Received Units",
    format_count(
        kpi["ReceivedQuantity"]
    ),
)


row2[2].metric(
    "Rejection Rate",
    format_pct(
        kpi["RejectionRatePct"]
    ),
)


average_lead = float(
    kpi["AverageLeadTimeDays"]
    or 0
)


row2[3].metric(
    "Avg. Receipt Lead Time",
    f"{average_lead:,.1f} days",
)


# =============================================================================
# Monthly Procurement
# =============================================================================

st.divider()

st.subheader(
    "Procurement Trend"
)


try:

    monthly = get_monthly_procurement(
        **query_params
    )

except Exception:
    monthly = None


if (
    monthly is not None
    and not monthly.empty
):

    left, right = st.columns(2)


    with left:

        figure = px.line(
            monthly,
            x="YearMonth",
            y="ProcurementSpend",
            markers=True,
            title="Monthly Procurement Spend",
            color_discrete_sequence=[
                ERG_GREEN
            ],
        )


        figure.update_layout(
            xaxis_title="Month",
            yaxis_title="Spend (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with right:

        figure = px.line(
            monthly,
            x="YearMonth",
            y=[
                "OrderedQuantity",
                "ReceivedQuantity",
            ],
            markers=True,
            title="Ordered vs Received Units",
            color_discrete_sequence=[
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Month",
            yaxis_title="Units",
            legend_title_text="Metric",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Supplier Performance
# =============================================================================

st.divider()

st.subheader(
    "Supplier Performance"
)


try:

    suppliers = get_supplier_performance(
        **query_params
    )

except Exception as error:

    suppliers = None

    st.warning(
        f"Unable to load supplier performance: {error}"
    )


if (
    suppliers is not None
    and not suppliers.empty
):

    left, right = st.columns(2)


    with left:

        spend_data = (
            suppliers
            .nlargest(
                15,
                "ProcurementSpend",
            )
            .sort_values(
                "ProcurementSpend",
                ascending=True,
            )
        )


        figure = px.bar(
            spend_data,
            x="ProcurementSpend",
            y="SupplierName",
            orientation="h",
            color="ReceiptRatePct",
            title="Top Suppliers by Procurement Spend",
            color_continuous_scale=[
                ERG_RED,
                ERG_GOLD,
                ERG_GREEN,
            ],
        )


        figure.update_layout(
            xaxis_title="Procurement Spend (AED)",
            yaxis_title="Supplier",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with right:

        figure = px.scatter(
            suppliers,
            x="AverageLeadTimeDays",
            y="OnTimeReceiptRatePct",
            size="ProcurementSpend",
            color="RejectionRatePct",
            hover_name="SupplierName",
            hover_data=[
                "SupplierTier",
                "ReceiptRatePct",
                "TotalPurchaseOrders",
            ],
            title=(
                "Supplier Delivery & Quality Matrix"
            ),
            color_continuous_scale=[
                ERG_GREEN,
                ERG_GOLD,
                ERG_RED,
            ],
        )


        figure.update_layout(
            xaxis_title="Average Lead Time (Days)",
            yaxis_title="On-Time Receipt Rate (%)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Receipt Status
# =============================================================================

st.divider()

st.subheader(
    "Receipt Performance"
)


try:

    status = get_receipt_status(
        **query_params
    )

except Exception:
    status = None


if (
    status is not None
    and not status.empty
):

    left, right = st.columns(2)


    color_map = {
        "First Receipt On Time":
            ERG_GREEN,

        "First Receipt Late":
            ERG_RED,

        "Not Received":
            ERG_GOLD,
    }


    with left:

        figure = px.pie(
            status,
            names="FirstReceiptDeliveryStatus",
            values="PurchaseOrderLines",
            title="PO Lines by Receipt Status",
            hole=0.45,
            color="FirstReceiptDeliveryStatus",
            color_discrete_map=color_map,
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


    with right:

        figure = px.bar(
            status,
            x="FirstReceiptDeliveryStatus",
            y="OrderedAmount",
            color="FirstReceiptDeliveryStatus",
            title="Procurement Value by Receipt Status",
            color_discrete_map=color_map,
        )


        figure.update_layout(
            showlegend=False,
            xaxis_title="Receipt Status",
            yaxis_title="Ordered Amount (AED)",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )


        st.plotly_chart(
            figure,
            use_container_width=True,
        )


# =============================================================================
# Supplier Watchlist
# =============================================================================

st.divider()

st.subheader(
    "Supplier Watchlist"
)


try:

    watchlist = get_supplier_watchlist(
        **query_params
    )

except Exception:
    watchlist = None


if (
    watchlist is not None
    and not watchlist.empty
):

    critical = int(
        (
            watchlist[
                "SupplierHealth"
            ] == "Critical"
        ).sum()
    )


    review = int(
        (
            watchlist[
                "SupplierHealth"
            ] == "Review"
        ).sum()
    )


    healthy = int(
        (
            watchlist[
                "SupplierHealth"
            ] == "Healthy"
        ).sum()
    )


    w1, w2, w3 = st.columns(3)


    w1.metric(
        "Critical",
        format_count(
            critical
        ),
    )


    w2.metric(
        "Review",
        format_count(
            review
        ),
    )


    w3.metric(
        "Healthy",
        format_count(
            healthy
        ),
    )


    figure = px.bar(
        watchlist,
        x="SupplierName",
        y="ProcurementSpend",
        color="SupplierHealth",
        title="Supplier Health by Procurement Exposure",
        color_discrete_map={
            "Critical": ERG_RED,
            "Review": ERG_GOLD,
            "Healthy": ERG_GREEN,
        },
    )


    figure.update_layout(
        xaxis_title="Supplier",
        yaxis_title="Procurement Spend (AED)",
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )


    st.plotly_chart(
        figure,
        use_container_width=True,
    )


    with st.expander(
        "View Supplier Performance Table"
    ):

        st.dataframe(
            watchlist,
            use_container_width=True,
            hide_index=True,
        )


# =============================================================================
# Procurement Exceptions
# =============================================================================

st.divider()

st.subheader(
    "Procurement Exceptions"
)


try:

    exceptions = (
        get_procurement_exceptions(
            **query_params
        )
    )

except Exception as error:

    exceptions = None

    st.warning(
        f"Unable to load procurement exceptions: {error}"
    )


if (
    exceptions is not None
    and not exceptions.empty
):

    e1, e2, e3 = st.columns(3)


    e1.metric(
        "Exception Lines",
        format_count(
            len(exceptions)
        ),
    )


    e2.metric(
        "Outstanding Units",
        format_count(
            exceptions[
                "OutstandingQuantity"
            ].sum()
        ),
    )


    e3.metric(
        "Rejected Units",
        format_count(
            exceptions[
                "TotalRejectedQuantity"
            ].sum()
        ),
    )


    st.dataframe(
        exceptions,
        use_container_width=True,
        hide_index=True,
    )


    st.download_button(
        label="Download Procurement Exceptions CSV",
        data=(
            exceptions
            .to_csv(index=False)
            .encode("utf-8-sig")
        ),
        file_name=(
            "erg_procurement_exceptions.csv"
        ),
        mime="text/csv",
    )


else:

    st.success(
        "No procurement exceptions found "
        "for the selected period."
    )


# =============================================================================
# Footer
# =============================================================================

st.divider()


render_footer(
    "Source: BusinessAnalyticsDB • "
    "vw_PurchaseOrderPerformance • "
    "Supplier metrics use Purchase Order item grain • "
    "Receipt and rejection metrics use aggregated Goods Receipts."
)