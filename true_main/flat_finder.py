import pandas as pd
import streamlit as st


def broke_check(last, approvals, records, choochoo, end):
    #budget matche buttons
    wallet = st.number_input(
        "Monthly budget (S$)", 0, 20000, 3200, 100, key="rt_budget"
    )
    st.subheader(f"What fits your budget · {end}")

    canAfford = last[last.median_rent <= wallet].copy()
    if canAfford.empty:
        st.info("No matches. Try a higher budget or another town.")
        return

    # same flats for the table and the block picker pls
    keys = ["town", "flat_type"]

    # cant use 2021 prices to flex how much we saved in 2026
    cheap = approvals[approvals.quarter == end]
    cheap = cheap[cheap.median_rent <= wallet]
    matching_rentals = cheap.merge(canAfford[keys], on=keys, validate="m:1")

    totals = matching_rentals.groupby(keys).size().rename("Affordable approvals")
    canAfford = canAfford.join(totals, on=keys)

    has_records = end in records.quarter.values
    if has_records:
        canAfford["Affordable approvals"] = (
            canAfford["Affordable approvals"].fillna(0).astype(int)
        )

    # no taking the 2015 downtown line in 2009 pls
    quarter_end = pd.Period(end.replace("-", ""), freq="Q").end_time
    open_stations = choochoo[choochoo.opened <= quarter_end]
    station_count = open_stations.groupby("town").station_name.nunique()

    canAfford["MRT stations"] = (
        canAfford.town.map(station_count).fillna(0).astype(int)
    )
    canAfford["Left over (S$)"] = wallet - canAfford.median_rent

    canAfford = canAfford.sort_values(
        ["median_rent", "MRT stations"], ascending=[True, False]
    )
    labels = {
        "town": "Town",
        "flat_type": "Flat type",
        "median_rent": "Median (S$)",
    }
    table = canAfford.drop(columns="quarter")
    st.dataframe(table.rename(columns=labels), hide_index=True, width="stretch")

    if not has_records:
        st.info(f"No block records for {end}. Try a more recent quarter.")
        return

    if matching_rentals.empty:
        st.info("No rentals in budget for these groups.")
        return

    try:
        from nearby_places import show_amenities
    except ImportError as err:
        st.info(f"Check nearby_places.py beside main.py. {err}")
        return

    show_amenities(matching_rentals, end, end)
    # end of budget matches
