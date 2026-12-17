from html import escape
from urllib.parse import quote
#import
import pandas as pd
import streamlit as st

from filteringbyarea import areas
import mrtanalysis as ma
import priceovertime as price
import setup


st.set_page_config(
    page_title="Rentalytics",#lol is this a real domain
    layout="wide",
    initial_sidebar_state="expanded",
)
#page color design
st.markdown(
    """
    <style>
    :root {
        --immersive-black: #090909;
        --immersive-gray: #5b5b58;
        --immersive-white: #f4f1e8;
    }

    html,
    body,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
      [data-testid="stMain"] {
        background: linear-gradient(
            180deg,
            #f2f0e8 0%,
            #d9d8d1 18%,
            #aaa9a3 38%,
            #555552 62%,
            #1b1b1a 82%,
             var(--immersive-black) 100%
        ) fixed !important;
    }

    .hdb-report {
        position: relative;
        min-height: calc(100vh - 3rem);
        margin: -2.5rem -4vw 5rem;
        overflow: hidden;
        border-radius: 0 0 32px 32px;
        background:
            linear-gradient(90deg, rgba(0, 0, 0, 0.78) 0%, rgba(0, 0, 0, 0.34) 48%, rgba(0, 0, 0, 0.05) 75%),
            linear-gradient(180deg, rgba(0, 0, 0, 0.12) 0%, rgba(0, 0, 0, 0.02) 48%, rgba(0, 0, 0, 0.72) 100%),
            var(--hero-image);
        background-position: center 58%;
        background-size: cover;
                 box-shadow: 0 24px 70px rgba(7, 9, 7, 0.28);
        isolation: isolate;
    }

    .hdb-preload {
        position: absolute;
        top: -1px;
        left: -1px;
        width: 1px;
        height: 1px;
        overflow: hidden;
        opacity: 0;
        pointer-events: none;
    }

    .hdb-preload img {
        width: 1px;
        height: 1px;
    }

    .hdb-report::before {
        content: "";
                 position: absolute;
             inset: 0;
        z-index: -1;
        background: linear-gradient(180deg, transparent 0%, rgba(0, 0, 0, 0.05) 62%, rgba(0, 0, 0, 0.30) 100%);
    }

    .hdb-report::after {
        content: "";
        position: absolute;
             left: -5%;
         right: -5%;
        bottom: -1px;
                 height: 18%;
        z-index: 0;
             background: linear-gradient(180deg, transparent, rgba(0, 0, 0, 0.48));
        pointer-events: none;
    }

    .hdb-header {
        position: absolute;
            top: 2rem;
                 left: 4vw;
                     right: 4vw;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 1rem;
        border-bottom: 1px solid rgba(238, 229, 200, 0.40);
        color: #f4efdc;
        font-size: 0.72rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hdb-header strong {
        font-family: Georgia, "Times New Roman", serif;
        font-size: 1.25rem;
        letter-spacing: 0.02em;
        text-transform: none;
    }

    .hdb-copy {
        position: absolute;
        left: 7vw;
        bottom: 9%;
        max-width: 760px;
        color: #f4efdc;
        text-shadow: 0 4px 28px rgba(7, 9, 7, 0.48);
        z-index: 2;
    }

    .hdb-kicker {
         margin-bottom: 1.1rem;
            color: #e5e1d5;
            font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.22em;
        text-transform: uppercase;
    }

    .hdb-copy h1 {
        max-width: 720px;
        margin: 0;
        color: #f8f3df;
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(3.4rem, 7vw, 7.2rem);
        font-weight: 500;
        line-height: 0.88;
        letter-spacing: -0.055em;
    }

    .hdb-deck {
        max-width: 520px;
        margin-top: 1.5rem;
        color: rgba(248, 243, 223, 0.82);
        font-size: clamp(1rem, 1.4vw, 1.22rem);
        line-height: 1.55;
    }

    .hdb-attribution {
        margin-top: 1.5rem;
        color: rgba(248, 243, 223, 0.72);
        font-size: 0.72rem;
        letter-spacing: 0.04em;
    }

    .hdb-attribution a {
        color: inherit;
        text-decoration: underline;
        text-underline-offset: 3px;
    }

    .hdb-towers {
        display: none;
    }

    .hdb-block {
        position: absolute;
        bottom: 0;
        width: 28%;
        border: 1px solid rgba(238, 229, 200, 0.16);
        background:
            repeating-linear-gradient(180deg,
                rgba(238, 229, 200, 0.16) 0 3px,
                transparent 3px 32px),
            linear-gradient(135deg, rgba(39, 52, 33, 0.94), rgba(143, 149, 112, 0.86));
        box-shadow: inset 8px 0 18px rgba(238, 229, 200, 0.05);
    }

    .hdb-block::before {
        content: "";
        position: absolute;
        inset: 18px 10%;
        background: repeating-linear-gradient(90deg,
            rgba(238, 229, 200, 0.34) 0 8px,
            transparent 8px 34px);
        opacity: 0.54;
    }

    .hdb-block.one {
        left: 4%;
        height: 58%;
    }

    .hdb-block.two {
        left: 35%;
        height: 82%;
        width: 34%;
    }

    .hdb-block.three {
        right: 0;
        height: 48%;
    }

    .hdb-scroll {
        position: absolute;
        right: 4vw;
        bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 0.8rem;
        color: rgba(248, 243, 223, 0.78);
        font-size: 0.68rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hdb-scroll::before {
        content: "";
        width: 52px;
        height: 1px;
        background: rgba(248, 243, 223, 0.68);
    }

    .st-key-overview-section,
    .st-key-growth-section,
    .st-key-transactions-section,
    .st-key-budget-amenities-section,
    .st-key-amenity-section {
        margin: 0 -1rem 5rem;
        padding: clamp(2rem, 6vh, 5rem) clamp(1.25rem, 3vw, 3rem);
        border: 1px solid rgba(244, 241, 232, 0.13);
        border-radius: 24px;
        background: linear-gradient(
            145deg,
            rgba(18, 18, 18, 0.82),
            rgba(45, 45, 43, 0.56)
        );
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.18);
        backdrop-filter: blur(14px);
    }

    .st-key-overview-section {
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .st-key-growth-section,
    .st-key-transactions-section {
        display: flex;
        flex-direction: column;
    }

    @media (max-width: 800px) {
        .hdb-report {
            min-height: 88vh;
            margin-left: -1rem;
            margin-right: -1rem;
        }

        .hdb-copy {
            left: 6vw;
            right: 6vw;
            bottom: 14%;
        }

        .hdb-copy h1 {
            font-size: clamp(3.2rem, 15vw, 5.2rem);
        }

        .hdb-towers {
            right: -12%;
            bottom: 8%;
            width: 78vw;
            opacity: 0.48;
        }

        .hdb-header span:last-child {
            display: none;
        }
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

    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        color: var(--immersive-white) !important;
    }

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] caption,
    [data-testid="stWidgetLabel"],
    [data-testid="stCaptionContainer"] {
        color: rgba(248, 245, 234, 0.92) !important;
        font-size: 1rem;
        line-height: 1.55;
    }

    [data-testid="stMarkdownContainer"] h2 {
        font-size: clamp(1.5rem, 2vw, 2rem);
        line-height: 1.25;
        margin-bottom: 0.75rem;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.95rem;
        font-weight: 650;
    }

    [data-testid="stMetricValue"] {
        font-size: clamp(1.65rem, 2.5vw, 2.25rem);
    }

    [data-testid="stTable"],
    [data-testid="stDataFrame"] {
        font-size: 1rem;
        color: #f8f5ea;
    }

    [data-testid="stSelectbox"] > div,
    [data-testid="stMultiSelect"] > div,
    [data-testid="stTextInput"] > div {
        background: rgba(238, 229, 200, 0.08);
        border-radius: 10px;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        color: rgba(248, 245, 234, 0.94) !important;
        font-size: 1rem;
    }

    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] {
        font-size: 1rem;
    }

    [data-testid="stCaptionContainer"],
    .stCaption {
        font-size: 0.95rem;
        line-height: 1.5;
    }
    </style>
    """,
    # end of style
    unsafe_allow_html=True,
)
#end of design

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

#wiki images
NEIGHBORHOOD_IMAGES = {
    "ANG MO KIO": "Ang Mo Kio Avenue 8.jpg",
    "BEDOK": "North-eastern shore of Bedok Reservoir.jpg",
    "BISHAN": "Bishan HDB apartment block 501.jpg",
    "BUKIT BATOK": "Little Guilin.jpg",
    "BUKIT MERAH": "Singapore Harbourfront 2010.JPG",
    "BUKIT PANJANG": "Bukit Panjang Park.jpg",
    "BUKIT TIMAH": "国家初级学院.JPG",
    "CENTRAL": "Marina Bay Singapore-3499.jpg",
    "CHOA CHU KANG": "Choa Chu Kang, Singapore - 1996.jpg",
    "CLEMENTI": "Clementi HDB 2.JPG",
    "GEYLANG": "Geylang-Road-By-Night-2008.jpg",
    "HOUGANG": "Hougang Central, Oct 06.JPG",
    "JURONG EAST": "Chinese Garden.JPG",
    "JURONG WEST": "HDB flats in Jurong West Central 2025.JPG",
    "KALLANG/WHAMPOA": "Tanjong Rhu Suspension Bridge.jpg",
    "LIM CHU KANG": "Koon Lee Nursery, Lim Chu Kang Road.jpg",
    "MARINE PARADE": "Marine Parade Promeanade 2.JPG",
    "PASIR RIS": "Pasir Ris HDB 8.JPG",
    "PUNGGOL": "Punggol Town Centre.jpg",
    "QUEENSTOWN": "Block 45 Stirling Road, Singapore.jpg",
    "SEMBAWANG": "HDB flats along Sembawang Drive.jpg",
    "SENGKANG": "Compassvale Court, Sep 06.JPG",
    "SERANGOON": "Serangoon North HDB.JPG",
    "TAMPINES": "Tampines Boulevard Park.jpg",
    "TOA PAYOH": "Toa Payoh Mall 10.JPG",
    "WOODLANDS": "TE2 Woodlands MRT Exit 6 20201118 121225.jpg",
    "YISHUN": "KhatibHDB.JPG",
}
#end of wiki images

@st.fragment(run_every="5s")
def render_neighborhood_carousel():
    if "neighborhood_index" not in st.session_state:
        st.session_state.neighborhood_index = 0

    index = st.session_state.neighborhood_index
    area = areas[index]
    image_name = NEIGHBORHOOD_IMAGES[area]
    image_url = (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        f"{quote(image_name)}?width=1800"
    )
    preload_urls = [
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        f"{quote(NEIGHBORHOOD_IMAGES[areas[(index + offset) % len(areas)]])}"
        "?width=1800"
        for offset in (1, 2)
    ]
    source_url = (
        "https://commons.wikimedia.org/wiki/File:"
        f"{quote(image_name.replace(' ', '_'))}"
    )
    display_area = area.title().replace("/", " / ")

    with st.container(key="neighborhood-carousel"):
        preload_images = "".join(
            f'<img src="{escape(url, quote=True)}" alt="" loading="eager" '
            'fetchpriority="low">'
            for url in preload_urls
        )
        st.markdown(
            f'<div class="hdb-preload" aria-hidden="true">{preload_images}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <section class="hdb-report" aria-label="{escape(display_area)} neighbourhood report"
                     style="--hero-image: url(&quot;{escape(image_url, quote=True)}&quot;)">
                <header class="hdb-header">
                    <h1>Rentalytics</h1>
                </header>
                <div class="hdb-copy">
                    <h1>{escape(display_area)}</h1>
                    <p class="hdb-deck">
                        View HDB prices and new trends
                    </p>
                </div>
            </section>
            """,
            unsafe_allow_html=True,
        )
    st.session_state.neighborhood_index = (index + 1) % len(areas)

#growthchart
def show_growth_table(data):
    st.dataframe(
        data,
        hide_index=True,
        width="stretch",
        column_config={
            "Growth": st.column_config.NumberColumn("Growth", format="%.2f%%"),
            "Old Rent": st.column_config.NumberColumn(
                "Starting rent", format="$%.0f"
            ),
            "New Rent": st.column_config.NumberColumn(
                "Ending rent", format="$%.0f"
            ),
            "Increase": st.column_config.NumberColumn(
                "Change", format="$%.0f"
            ),
        },
    )
#end of growthchars
#cocofanto search reference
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


def find_budget_matches(rent_data, rental_records, end_quarter, budget):
    latest_rents = rent_data[
            rent_data["quarter"] == end_quarter
    ].dropna(subset=["median_rent"])

    market_rows = []
    mrt_counts = (
        rental_records[["town", "mrt_count"]]
        .drop_duplicates("town")
        .set_index("town")["mrt_count"]
        .to_dict()
    )
    

    for (town, flat_type), group in latest_rents.groupby(
        ["town", "flat_type"], sort=True
    ):
        median_rent = group["median_rent"].median()
        mrt_count = int(mrt_counts.get(town, 0))
        record_count = int(
            (
                (rental_records["town"] == town)
                & (rental_records["flat_type"] == flat_type)
                & (rental_records["median_rent"] <= budget)
            ).sum()
        )
#if staten=mers
        if median_rent <= budget:
            market_rows.append({
                "Town": town,
                "Flat type": flat_type,
                "Median rent": median_rent,
                "Left over": budget - median_rent,
                "MRT stations": mrt_count,
                "Affordable records": record_count,
            })

    matches = pd.DataFrame(
        market_rows,
        columns=[
            "Town",
            "Flat type",
            "Median rent",
            "Left over",
            "MRT stations",
            "Affordable records",
        ],
    )
    if matches.empty:
        return matches
    return matches.sort_values(
        ["Median rent", "MRT stations"],
        ascending=[True, False],
    ).reset_index(drop=True)

#budget matche buttons
def show_budget_matches(matches, budget):
    if matches.empty:
        st.info(
            f"No town and flat-type combination is within the "
            f"${budget:,.0f} monthly budget."
        )
        return

    st.caption(
        f"{len(matches):,} combinations fit the budget "
        "using the latest published median rents."
    )
    st.dataframe(
        matches,
        hide_index=True,
        width="stretch",
        column_config={
            "Median rent": st.column_config.NumberColumn(
                "Median rent", format="$%.0f"
            ),
            "Left over": st.column_config.NumberColumn(
                "Left over", format="$%.0f"
            ),
            "MRT stations": st.column_config.NumberColumn(
                "MRT stations", format="%d"
            ),
            "Affordable records": st.column_config.NumberColumn(
                "Affordable records", format="%d"
            ),
        },
    )
# end of budget matches

def main():
    rent_data, rental_records = load_data()
    quarters = sorted(rent_data["quarter"].dropna().unique())
    towns = ["All towns"] + sorted(rent_data["town"].dropna().unique())
    flat_types = ["All flat types"] + sorted(rent_data["flat_type"].dropna().unique())
#neighbourhood pictuews
    render_neighborhood_carousel()
#comparison chart
    st.sidebar.markdown("## Dashboard filters")
    selected_town = st.sidebar.selectbox("Town", towns)
    selected_flat = st.sidebar.selectbox("Flat type", flat_types)
    budget = st.sidebar.number_input(
        "Monthly budget (S$)",
        min_value=0,
        max_value=20000,
        value=3200,
        step=100,
    )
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
    #growth & rent comparison
    median_rent = selected_end_rents["median_rent"].median()
    median_growth = growth_data["Growth"].median()

    with st.container(key="overview-section"):
        st.title("Singapore HDB Rental Market")
        st.caption(
            f"Comparing: **{start_quarter}** to **{end_quarter}** · "
            f"Showing **{selected_town}** · **{selected_flat}**"
        )

        rent_column, growth_column, market_column, records_column = st.columns(4)
        rent_column.metric(
            f"Median rent: {end_quarter}",
            "—" if pd.isna(median_rent) else f"${median_rent:,.0f}",
        )
        growth_column.metric(
            "Typical rent change",
            "—" if pd.isna(median_growth) else f"{median_growth:+.2f}%",
        )
        market_column.metric("Markets compared", f"{len(growth_data):,}")
        records_column.metric("Approved records", f"{len(filtered_records):,}")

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
                    y_label="Monthly rent",
                )

        with movers_column:
            st.subheader("Largest rent increases")
            st.caption(f"From {start_quarter} to {end_quarter}")
            if growth_data.empty:
                st.info("Not available.")
            else:
                show_growth_table(growth_data.head(5))

    with st.container(key="budget-amenities-section"):
        st.subheader("Budget + amenities")
        st.caption(
            f"Finds combinations within S${budget:,.0f} a month using "
            f"{end_quarter} median rents."
        )

        budget_matches = find_budget_matches(
            filtered_rents,
            filtered_records,
            end_quarter,
            float(budget),
        )
        show_budget_matches(budget_matches, float(budget))

        if not budget_matches.empty:
            best_match = budget_matches.iloc[0]
            best_column, left_column, mrt_column = st.columns(3)
            best_column.metric(
                "Lowest median",
                f"${best_match['Median rent']:,.0f}",
                f"{best_match['Town']} · {best_match['Flat type']}",
            )
            left_column.metric(
                "Most left over",
                f"${budget_matches['Left over'].max():,.0f}",
            )
            mrt_column.metric(
                "Most MRT stations",
                f"{int(budget_matches['MRT stations'].max())}",
            )

    with st.container(key="growth-section"):
        st.subheader("Rental growth by town and flat type")
        if growth_data.empty:
            st.info("Not available.")
        else:
            show_growth_table(growth_data)
    import sys
    from pathlib import Path
    
    folder = Path(__file__).resolve().parent
    sys.path.insert(0, str(folder / "aidens_stuff_python"))
    
    with st.container(key="amenity-section"):
        from nearby_places import show_amenities
        show_amenities(filtered_records, start_quarter, end_quarter)

    with st.container(key="transactions-section"):
        st.subheader("Approved rental transactions")
        months = sorted(
            filtered_records["rent_approval_date"].dropna().unique(),
            reverse=True,
        )
        flattypes = sorted(
            filtered_records["flat_type"].dropna().unique(),
            reverse=True,
        )
        towntypes = sorted(
            filtered_records["town"].dropna().unique(),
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
        
        flat_options = ["All flat types"] + flattypes
        flat_index = 0
        if len(flattypes) > 0:
            flat_index = 1

        selected_type = st.selectbox(
            "Flat type",
            flat_options,
            index=flat_index,
            key="flat_type",
        )
        if selected_type != "All flat types":
            filtered_records = filtered_records[
                filtered_records["flat_type"] == selected_type
            ]

        town_options = ["All towns"] + towntypes
        town_index = 0
        if len(towntypes) > 0:
            town_index = 1

        selected_town = st.selectbox(
            "Town",
            town_options,
            index=town_index,
            key="town",
        )
        if selected_town != "All towns":
            filtered_records = filtered_records[
                filtered_records["town"] == selected_town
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
                    "Monthly rent", format="$%.0f"
                ),
                "MRT stations": st.column_config.NumberColumn(
                    "MRT stations", format="%d"
                ),
            },
        )


if __name__ == "__main__":
    main()

#end of main.py