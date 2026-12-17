import pandas as pd
import streamlit as st

import mrtanalysis as ma
import priceovertime as price
import setup


st.set_page_config(
    page_title="Singapore Rental Market Monitor",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --immersive-black: #070907;
        --immersive-olive: #26351d;
        --immersive-green: #5f6b46;
        --immersive-cream: #eee5c8;
    }

    html,
    body,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: linear-gradient(
            180deg,
            var(--immersive-black) 0%,
            #0d110d 22%,
            var(--immersive-olive) 48%,
            var(--immersive-green) 68%,
            #b7b58e 84%,
            var(--immersive-cream) 100%
        ) fixed !important;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: rgba(7, 9, 7, 0.88);
        border-right: 1px solid rgba(238, 229, 200, 0.12);
        backdrop-filter: blur(18px);
    }

    [data-testid="stSidebarContent"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 88rem;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    [data-testid="stMetric"],
    [data-testid="stDataFrame"],
    [data-testid="stTable"],
    [data-testid="stExpander"] {
        background: rgba(7, 9, 7, 0.72);
        border: 1px solid rgba(238, 229, 200, 0.14);
        border-radius: 18px;
        box-shadow: 0 18px 45px rgba(7, 9, 7, 0.18);
        backdrop-filter: blur(16px);
    }

    [data-testid="stMetric"] {
        padding: 1rem 1.1rem;
    }

    [data-testid="stTabs"] {
        background: rgba(7, 9, 7, 0.68);
        border: 1px solid rgba(238, 229, 200, 0.12);
        border-radius: 18px;
        padding: 0.5rem 1rem 1rem;
        box-shadow: 0 18px 45px rgba(7, 9, 7, 0.16);
        backdrop-filter: blur(16px);
    }

    [data-testid="stTabs"] [role="tablist"] {
        border-bottom: 1px solid rgba(238, 229, 200, 0.14);
    }

    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        color: var(--immersive-cream) !important;
    }

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] caption,
    [data-testid="stWidgetLabel"],
    [data-testid="stCaptionContainer"] {
        color: rgba(238, 229, 200, 0.82) !important;
    }

    [data-baseweb="tab"] {
        color: rgba(238, 229, 200, 0.72);
    }

    [data-baseweb="tab"][aria-selected="true"] {
        color: var(--immersive-cream);
        border-bottom-color: #c6a15b;
    }

    [data-testid="stSelectbox"] > div,
    [data-testid="stMultiSelect"] > div,
    [data-testid="stTextInput"] > div {
        background: rgba(238, 229, 200, 0.08);
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    rent_data, rental_records, _, mrt_stations = setup.setup()

    rent_data["town"] = rent_data["town"].str.strip().str.upper()
    rent_data["flat_type"] = rent_data["flat_type"].str.strip().str.upper()
    rent_data["median_rent"] = pd.to_numeric(
        rent_data["median_rent"], errors="coerce"
    )

    rental_records["town"] = rental_records["town"].str.strip().str.upper()
    rental_records["flat_type"] = (
        rental_records["flat_type"]
        .str.strip()
        .str.upper()
        .str.replace("-ROOM", "-RM", regex=False)
        .replace({"EXECUTIVE": "EXEC"})
    )
    rental_records["median_rent"] = pd.to_numeric(
        rental_records["median_rent"], errors="coerce"
    )
    rental_records = ma.add_mrt(rental_records, mrt_stations)
    rental_records["mrt_count"] = rental_records["mrt_count"].fillna(0).astype(int)

    return rent_data, rental_records


def show_growth_table(data):
    st.dataframe(
        data,
        hide_index=True,
        width="stretch",
        column_config={
            "Growth (%)": st.column_config.NumberColumn("Growth", format="%.2f%%"),
            "Old Rent": st.column_config.NumberColumn(
                "Starting rent", format="S$%.0f"
            ),
            "New Rent": st.column_config.NumberColumn(
                "Ending rent", format="S$%.0f"
            ),
            "Increase": st.column_config.NumberColumn(
                "Change", format="S$%.0f"
            ),
        },
    )


def filter_market(data, selected_town, selected_flat):
    filtered_data = data.copy()

    if selected_town != "All towns":
        filtered_data = filtered_data[
            filtered_data["town"] == selected_town
        ]

    if selected_flat != "All flat types":
        filtered_data = filtered_data[
            filtered_data["flat_type"] == selected_flat
        ]

    return filtered_data


def main():
    rent_data, rental_records = load_data()
    quarters = sorted(rent_data["quarter"].dropna().unique())
    towns = ["All towns"] + sorted(rent_data["town"].dropna().unique())
    flat_types = ["All flat types"] + sorted(rent_data["flat_type"].dropna().unique())

    st.title("Singapore HDB Rental Market")

    st.sidebar.markdown("## Dashboard filters")
    selected_town = st.sidebar.selectbox("Town", towns)
    selected_flat = st.sidebar.selectbox("Flat type", flat_types)

    default_start = len(quarters) - 5
    if default_start < 0:
        default_start = 0

    start_quarter = st.sidebar.selectbox(
        "Compare from",
        quarters,
        index=default_start,
    )
    end_quarter = st.sidebar.selectbox(
        "Compare to",
        quarters,
        index=len(quarters) - 1,
    )

    if quarters.index(start_quarter) >= quarters.index(end_quarter):
        st.stop()

    rent_data = rent_data.dropna(subset=["median_rent"])
    filtered_rents = filter_market(rent_data, selected_town, selected_flat)

    growth_data = price.growth(filtered_rents, start_quarter, end_quarter)
    selected_end_rents = filtered_rents[
        filtered_rents["quarter"] == end_quarter
    ]

    filtered_records = filter_market(
        rental_records,
        selected_town,
        selected_flat,
    )

    median_rent = selected_end_rents["median_rent"].median()
    median_growth = growth_data["Growth (%)"].median()

    st.subheader("Market overview")
    st.caption(
        f"Comparing: **{start_quarter}** to **{end_quarter}**"
        f"Showing **{selected_town}** · **{selected_flat}**"
    )

    rent_column, growth_column, market_column, records_column = st.columns(4)
    rent_column.metric(
        f"Median rent: {end_quarter}",
        "—" if pd.isna(median_rent) else f"S${median_rent:,.0f}",
    )
    growth_column.metric(
        "Typical rent change",
        "—" if pd.isna(median_growth) else f"{median_growth:+.2f}%",
    )
    market_column.metric("Markets compared", f"{len(growth_data):,}")
    records_column.metric("Approved records", f"{len(filtered_records):,}")

    overview_tab, growth_tab, records_tab = st.tabs(
        ["Overview", "Growth by market", "Transactions"]
    )

    with overview_tab:
        chart_column, movers_column = st.columns(2)

        with chart_column:
            st.subheader("Rent trend")
            chart_data = filtered_rents[
                filtered_rents["quarter"] <= end_quarter
            ]
            chart_data = (
                chart_data.groupby("quarter", as_index=False)["median_rent"]
                .mean()
                .tail(20)
            )

            if chart_data.empty:
                st.info("Not available.")
            else:
                st.line_chart(
                    chart_data,
                    x="quarter",
                    y="median_rent",
                    height=350,
                    y_label="Monthly rent (S$)",
                )

        with movers_column:
            st.subheader("Largest rent increases")
            st.caption(f"From {start_quarter} to {end_quarter}")
            if growth_data.empty:
                st.info("Not available.")
            else:
                show_growth_table(growth_data.head(5))

    with growth_tab:
        st.subheader("Rental growth by town and flat type")
        if growth_data.empty:
            st.info("No matching rent data for this comparison.")
        else:
            show_growth_table(growth_data)

    with records_tab:
        st.subheader("Approved rental transactions")
        months = sorted(
            filtered_records["rent_approval_date"].dropna().unique(),
            reverse=True,
        )
        month_options = ["All months"] + months
        month_index = 0
        if len(months) > 0:
            month_index = 1

        selected_month = st.selectbox(
            "Approval month",
            month_options,
            index=month_index,
            key="approval_month",
        )
        if selected_month != "All months":
            filtered_records = filtered_records[
                filtered_records["rent_approval_date"] == selected_month
            ]

        filtered_records = filtered_records.sort_values(
            "rent_approval_date", ascending=False
        )
        st.caption(
            f"{len(filtered_records):,} available flats"
        )
        records_to_show = filtered_records.head(500).rename(
            columns={
                "rent_approval_date": "Approval month",
                "town": "Town",
                "block": "Block",
                "street_name": "Street",
                "flat_type": "Flat type",
                "median_rent": "Monthly rent",
                "mrt_count": "MRT stations in town",
            }
        )
        st.dataframe(
            records_to_show,
            hide_index=True,
            width="stretch",
            column_config={
                "Monthly rent": st.column_config.NumberColumn(
                    "Monthly rent", format="S$%.0f"
                ),
                "MRT stations": st.column_config.NumberColumn(
                    "MRT stations", format="%d"
                ),
            },
        )


if __name__ == "__main__":
    main()
