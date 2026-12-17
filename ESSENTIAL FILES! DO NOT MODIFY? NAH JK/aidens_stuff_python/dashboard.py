import streamlit as st
from rental_data import load, stations
import rental_analysis as ra
from amenities import nearby
from convert_geo import data

st.set_page_config(layout="wide")

@st.cache_data
def get_data(file_versions):
    notes = []
    rent, median, mrt = load(notes)
    rent, cols = nearby(rent, notes)
    return rent, median, mrt, cols, notes

#  reload    if a csv changes
versions = []
for  file in sorted(data.glob("*")):
    if file.suffix.lower() in [".csv", ".geojson"]:
        versions.append((file.name, file.stat().st_mtime_ns))

try:
    rent, median, mrt, cols,  notes = get_data(versions)
except (OSError, ValueError, KeyError) as error:
    st.error(str(error))
    st.stop()
st.title("Singapore HDB rentals")

if notes:
    with st.expander("Data checks"):
        for note in notes:
            st.write(note)

with st.sidebar:
    towns = st.multiselect("Towns", sorted(rent["town"].unique()))
    types = sorted(rent["flat_type"].unique())
    flat = st.selectbox("Flat type", ["All"] + types)

    # only show quarters in both files
    quarters = sorted(set(rent["quarter"]) & set(median["quarter"]))

    if len(quarters) < 2:
        st.error("Need at least two quarters in both datasets.")
        st.stop()

    i = max(0, len(quarters) - 5)
    start, end = st.select_slider("Quarters", quarters, value=(quarters[i], quarters[-1]))
    budget = st.number_input("Monthly budget (S$)", 0, 20000, 3200, 100)

    rent = ra.select_rows(rent, towns, flat, start, end)
    median = ra.select_rows(median, towns, flat, start, end)

    coverage = []
    for col in cols:
        cnt  = rent[col].count()
        coverage.append({"Measure":col, "Matched":cnt, "Unmatched":len(rent)-cnt})

    rent["MRT"] = rent["town"].map(stations(mrt, end))
    k = st.number_input("Minimum MRT stations in town", 0, 50, 0)
    if k > 0:
        rent = rent[rent["MRT"] >= k]

    if "age" in rent and st.checkbox("Filter by block age"):
        age = st.slider("Maximum age", 0, 100, 30)
        rent = rent[rent["age"] <= age]

    for col in cols:
        if col == "park_pct":
            k = st.slider("Minimum park area within 1 km (%)", 0, 100, 0)
        else:
            name, radius = col.rsplit("_", 1)
            label = name.replace("_", " ") + " within " + radius
            k = st.number_input("Minimum " + label, min_value=0)
        if k > 0:
            rent = rent[rent[col] >= k]

    if len(cols) == 0:
        st.info("Nearby filters need block_coords.csv and location data.")

value, trends, places, records = st.tabs(["Best value", "Growth", "Amenities", "Records"])

with value:
    st.subheader("Which towns fit your budget?")
    st.caption(f"{end} · Whole flats · S${budget:,} a month")
    last = rent[rent["quarter"] == end]
    shortlist = ra.best(last, budget)
    if shortlist.empty:
        st.info("No matching town and flat type has a median within budget.")
    else:
        st.dataframe(shortlist, hide_index=True)
    st.caption("Left over = budget − median rent. Records = approved rentals.")

with trends:
    st.caption("Official medians use only the town, flat type and quarter filters.")
    changes = ra.growth(median, start, end)
    if start == end:
        st.info("Select two different quarters to compare rent changes.")
    elif changes.empty:
        st.info("No published rent for the same town and flat type at both dates.")
    else:
        st.dataframe(changes, hide_index=True)
    if not median.empty:
        median["group"] = median["town"] + " " + median["flat_type"]
        group = st.selectbox("Trend", sorted(median["group"].unique()))
        df = median[median["group"] == group]
        df = df.sort_values("quarter").set_index("quarter")
        st.line_chart(df["rent"])

with places:
    st.caption("Town MRT counts at the end quarter. Nearby sites use straight-line distances.")
    st.dataframe(rent.groupby("town")[["MRT"] + cols].median())
    if coverage:
        st.caption("Address matches before location and age filters")
        st.dataframe(coverage, hide_index=True)
        st.caption("Site counts use a snapshot. Park coverage measures mapped park area, not tree cover.")

with records:
    df = rent[rent["rent"] <= budget]
    df = df.sort_values("month", ascending=False)
    st.write(f"{len(df):,} approvals within budget. Showing {min(500, len(df)):,}.")
    st.dataframe(df.head(500))
    st.download_button("Download CSV", df.to_csv(index=False), "filtered.csv")
