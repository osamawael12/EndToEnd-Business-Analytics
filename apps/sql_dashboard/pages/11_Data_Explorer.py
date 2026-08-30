"""
===============================================================================
Project     : Emirates Retail Group (ERG)
Application : SQL Analytics Dashboard
Page        : 11 Data Explorer
===============================================================================
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from apps.sql_dashboard.components.formatting import (
    format_count,
)

from apps.sql_dashboard.components.theme import (
    ERG_GREEN,
    apply_erg_theme,
    render_footer,
    render_page_header,
)

from apps.sql_dashboard.queries.data_explorer import (
    get_approved_views,
    get_null_profile,
    get_view_columns,
    get_view_preview,
    get_view_row_count,
)


# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="ERG | Data Explorer",
    page_icon="🔎",
    layout="wide",
)

apply_erg_theme()


# =============================================================================
# Header
# =============================================================================

render_page_header(
    title="Data Explorer",
    subtitle=(
        "Controlled exploration of trusted analytical views "
        "used across ERG reporting and analytics."
    ),
    section="EMIRATES RETAIL GROUP • DATA EXPLORER",
)


# =============================================================================
# View Selection
# =============================================================================

views = get_approved_views()


selected_view = st.selectbox(
    "Analytical View",
    options=list(
        views.keys()
    ),
)


config = views[
    selected_view
]


# =============================================================================
# View Context
# =============================================================================

context1, context2 = (
    st.columns(2)
)


with context1:

    st.markdown(
        f"**SQL View:** `{config['view']}`"
    )


with context2:

    st.markdown(
        f"**Grain:** {config['grain']}"
    )


st.caption(
    config["description"]
)


# =============================================================================
# Metadata
# =============================================================================

try:

    metadata = get_view_columns(
        selected_view
    )


    row_count_data = (
        get_view_row_count(
            selected_view
        )
    )


except Exception as error:

    st.error(
        "Unable to inspect the selected view."
    )


    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )


    st.stop()


total_rows = 0


if not row_count_data.empty:

    total_rows = int(
        row_count_data.iloc[0][
            "TotalRows"
        ]
        or 0
    )


m1, m2, m3 = st.columns(3)


m1.metric(
    "Rows",
    format_count(
        total_rows
    ),
)


m2.metric(
    "Columns",
    format_count(
        len(metadata)
    ),
)


nullable_columns = 0


if not metadata.empty:

    nullable_columns = int(
        (
            metadata[
                "IsNullable"
            ] == "YES"
        ).sum()
    )


m3.metric(
    "Nullable Columns",
    format_count(
        nullable_columns
    ),
)


# =============================================================================
# Data Dictionary
# =============================================================================

with st.expander(
    "View Column Metadata"
):

    st.dataframe(
        metadata,
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# Preview Controls
# =============================================================================

st.divider()

st.subheader(
    "Data Preview"
)


control1, control2 = (
    st.columns(2)
)


with control1:

    row_limit = st.selectbox(
        "Rows to load",
        options=[
            100,
            250,
            500,
            1000,
            2500,
            5000,
        ],
        index=2,
    )


with control2:

    search_text = (
        st.text_input(
            "Search loaded rows",
            placeholder=(
                "Search across displayed columns..."
            ),
        )
    )


# =============================================================================
# Load Preview
# =============================================================================

try:

    with st.spinner(
        f"Loading {selected_view}..."
    ):

        data = get_view_preview(
            selected_view,
            row_limit=row_limit,
        )


except Exception as error:

    st.error(
        "Unable to load the selected analytical view."
    )


    with st.expander(
        "Technical Details"
    ):

        st.code(
            str(error)
        )


    st.stop()


# =============================================================================
# Column Selection
# =============================================================================

if data.empty:

    st.info(
        "The selected analytical view "
        "contains no rows."
    )

else:

    all_columns = (
        data.columns.tolist()
    )


    selected_columns = (
        st.multiselect(
            "Columns to display",
            options=all_columns,
            default=all_columns,
        )
    )


    if not selected_columns:

        st.warning(
            "Select at least one column."
        )

        st.stop()


    display_data = (
        data[
            selected_columns
        ]
        .copy()
    )


    # =========================================================================
    # Local Search
    # =========================================================================

    if search_text.strip():

        search_value = (
            search_text
            .strip()
            .lower()
        )


        string_data = (
            display_data
            .astype(str)
        )


        mask = (
            string_data
            .apply(
                lambda column:
                    column
                    .str
                    .lower()
                    .str
                    .contains(
                        search_value,
                        na=False,
                        regex=False,
                    )
            )
            .any(axis=1)
        )


        display_data = (
            display_data[
                mask
            ]
        )


    # =========================================================================
    # Result Summary
    # =========================================================================

    summary1, summary2 = (
        st.columns(2)
    )


    summary1.metric(
        "Rows Loaded",
        format_count(
            len(data)
        ),
    )


    summary2.metric(
        "Rows Displayed",
        format_count(
            len(display_data)
        ),
    )


    # =========================================================================
    # Data
    # =========================================================================

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
        height=600,
    )


    # =========================================================================
    # Download
    # =========================================================================

    safe_filename = (
        selected_view
        .lower()
        .replace(
            " ",
            "_",
        )
    )


    csv_data = (
        display_data
        .to_csv(
            index=False
        )
        .encode(
            "utf-8-sig"
        )
    )


    st.download_button(
        label=(
            "Download Displayed Data CSV"
        ),
        data=csv_data,
        file_name=(
            f"erg_{safe_filename}.csv"
        ),
        mime="text/csv",
    )


    st.caption(
        "The CSV contains the currently loaded "
        "and locally filtered rows, not necessarily "
        "the entire database view."
    )


# =============================================================================
# Data Quality Profile
# =============================================================================

st.divider()

st.subheader(
    "Quick Data Quality Profile"
)


if not metadata.empty:

    profile_columns = (
        st.multiselect(
            "Columns to profile for NULL values",
            options=(
                metadata[
                    "ColumnName"
                ].tolist()
            ),
            default=(
                metadata[
                    "ColumnName"
                ]
                .tolist()[:5]
            ),
        )
    )


    if st.button(
        "Run NULL Profile"
    ):

        try:

            profile = (
                get_null_profile(
                    selected_view,
                    profile_columns,
                )
            )


        except Exception as error:

            profile = None

            st.error(
                f"Unable to run profile: {error}"
            )


        if (
            profile is not None
            and not profile.empty
        ):

            profile_row = (
                profile.iloc[0]
            )


            profile_total = int(
                profile_row[
                    "TotalRows"
                ]
                or 0
            )


            profile_records = []


            for column in profile_columns:

                null_count = int(
                    profile_row[
                        column
                    ]
                    or 0
                )


                if profile_total:

                    null_pct = (
                        100.0
                        * null_count
                        / profile_total
                    )

                else:

                    null_pct = 0.0


                profile_records.append(
                    {
                        "Column": column,
                        "NullCount":
                            null_count,
                        "NullPct":
                            round(
                                null_pct,
                                2,
                            ),
                    }
                )


            profile_dataframe = (
                pd.DataFrame(
                    profile_records
                )
            )


            st.dataframe(
                profile_dataframe,
                use_container_width=True,
                hide_index=True,
            )


            figure_data = (
                profile_dataframe
                .sort_values(
                    "NullPct",
                    ascending=True,
                )
            )


            if (
                figure_data[
                    "NullPct"
                ].max()
                > 0
            ):

                import plotly.express as px


                figure = px.bar(
                    figure_data,
                    x="NullPct",
                    y="Column",
                    orientation="h",
                    title=(
                        "NULL Percentage by Column"
                    ),
                    color_discrete_sequence=[
                        ERG_GREEN
                    ],
                )


                figure.update_layout(
                    xaxis_title="NULL %",
                    yaxis_title="Column",
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                )


                st.plotly_chart(
                    figure,
                    use_container_width=True,
                )


            else:

                st.success(
                    "No NULL values found in "
                    "the selected profile columns."
                )


# =============================================================================
# Usage Guidance
# =============================================================================

st.divider()


st.info(
    "Data Explorer exposes approved analytical views only. "
    "Different views have different grains, so values should not be joined "
    "or summed across views without respecting their documented grain."
)


# =============================================================================
# Footer
# =============================================================================

render_footer(
    "Source: BusinessAnalyticsDB • "
    "Approved dbo.vw_* analytical views only • "
    "Read-only exploration • "
    "Maximum preview: 5,000 rows."
)