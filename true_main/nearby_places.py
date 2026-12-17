from pathlib import Path
from io import BytesIO
import re
import numpy as np
import pandas as pd
import streamlit as st

folder = Path(__file__).resolve().parent
data = folder / "data"
if (
    not (data / "amenity_locations.csv").is_file()
    and (folder.parent / "data").is_dir()
):
    data = folder.parent / "data"

# Background for the three extra types of coordinates in amenity_locations.csv.
# Accessed
# 17 Dec 2026. Keep these links in your dataset declaration.
# HDB block + street and MRT stations: HDB / OneMap and LTA / URA via
# https://github.com/ayaka14732/singapore-hdb-map/tree/main/data
# Source files hdb_geocoded.csv and mrt_network.json (station codes included).
# School postcodes: historical OneMap points, via
# https://github.com/xkjyeah/singapore-postal-codes/blob/master/buildings.json
# Median latitude/longitude per matched MOE postcode. Not an admission distance.
# https://data.gov.sg/open-data-licence and https://www.onemap.sg/legal/opendatalicence.html


@st.cache_data(show_spinner="Looking around the block… 👀")
def read_csv(path, modified):
    # 'modified' changes the cache key when a teammate replaces a file.
    # In the original ZIP several CSVs are saved as lists of byte values.
    # Decode those in memory so we don't change anyone else's copy on disk.
    raw = path.read_bytes()
    if re.match(rb"^(?:[0-9]{1,3},){10}", raw[:100]):
        raw = bytes(map(int, raw.strip().rstrip(b",").split(b",")))
    # Keep leading zeros in school postcodes, stop numbers and block IDs.
    df = pd.read_csv(BytesIO(raw), dtype=str, encoding="utf-8-sig")
    df.columns = df.columns.str.strip().str.lower()
    return df


def get(name):
    file = data / (name + ".csv")
    if not file.exists():
        raise ValueError("Missing data/" + file.name)
    return read_csv(file, file.stat().st_mtime_ns)


def distances(df, lat, lon):
    # Only one block is selected, so one pass over the sites is enough.
    # Haversine gives the great-circle distance. Convert degrees to radians
    # before using sin and cos. The Earth's radius is about 6,371,000 metres.
    df = df.copy()
    y = pd.to_numeric(df["latitude"], errors="coerce")
    x = pd.to_numeric(df["longitude"], errors="coerce")
    valid = y.between(1, 1.6) & x.between(103, 105)
    df = df[valid].copy()

    y = np.radians(y[valid])
    dy = y - np.radians(lat)
    dx = np.radians(x[valid] - lon)
    north = np.sin(dy / 2) ** 2
    east = np.sin(dx / 2) ** 2
    a = north + np.cos(y) * np.cos(np.radians(lat)) * east

    angle = 2 * np.arcsin(np.sqrt(a.clip(0, 1)))
    df["metres"] = 6371000 * angle
    return df.sort_values("metres")


def table(df, names):
    # cut off the distance
    if df.empty:
        st.info("No mapped locations match this selection.")
        return

    view = df[list(names)].copy()
    view["Straight line (m)"] = df["metres"].round().astype(int)
    st.dataframe(view.rename(columns=names), hide_index=True, height=255)


def show_amenities(filtered_records, start_quarter, end_quarter):
    st.subheader(
        "Stuff nearby",
        help="Only MRT openings use the selected date. School distances are estimates. Some sports venues are private.",
    )
    # Isolate errors in this section. A missing optional CSV should not prevent
    # the team's existing rent chart or transaction table from displaying.
    try:
        lookup = get("amenity_locations")
        blocks = lookup[lookup.kind == "block"].copy()

        # The dashboard already filtered the town and flat type. Restrict only
        # our local copy to the comparison period and keep each address once.

        start = pd.Period(
            start_quarter.replace("-", ""), freq="Q"
        ).start_time.strftime("%Y-%m")
        end = pd.Period(end_quarter.replace("-", ""), freq="Q").end_time.strftime(
            "%Y-%m"
        )
        dates = filtered_records["rent_approval_date"].between(start, end)
        rows = filtered_records.loc[
            dates, ["town", "street_name", "block"]
        ].drop_duplicates()

        for df in [blocks, rows]:
            for col in ["street_name", "block"]:
                df[col] = df[col].str.strip().str.upper()

        # Block 105 exists on several streets. Require both fields to agree.
        matched = rows.merge(blocks, on=["street_name", "block"], validate="m:1")
        if matched.empty:
            st.info(
                "No mapped blocks for this period. Try a later quarter or another town."
            )
            return

        a, b, c = st.columns([2, 3, 1])
        town = a.selectbox(
            "Town for amenities", sorted(matched.town.unique()), key="aid_town"
        )
        matched = matched[matched.town == town]

        street = b.selectbox(
            "Street", sorted(matched.street_name.unique()), key="aid_street"
        )
        matched = matched[matched.street_name == street]

        block = c.selectbox(
            "Block", sorted(matched.block.unique()), key="aid_block"
        )

        row = matched[matched.block == block].iloc[0]
        lat, lon = float(row.latitude), float(row.longitude)
    except (KeyError, OSError, ValueError, AttributeError) as error:
        st.warning(f"Check the block lookup and rental columns. {error}")
        return

    bus, mrt, sch, sport = st.tabs(["Bus stops", "MRT", "Schools", "Sports"])

    with bus:
        try:
            stops = distances(get("bus_stops"), lat, lon)
            stops = stops[stops.metres <= 500].drop_duplicates("bus_stop_num")

            st.metric("Bus stops within 500 m", len(stops))

            table(stops, {"bus_stop_num": "Stop number"})
        except (KeyError, OSError, ValueError) as error:
            st.warning(f"Check bus_stops.csv. {error}")

    with mrt:
        try:
            stations = get("mrt_stations")
            # Interchanges may have had LRT service earlier. Use the MRT date.
            # No town filter here. A station across a boundary can be closest.
            opened = pd.to_datetime(stations["mrt_opened"], errors="coerce")
            stations = stations[opened.dt.strftime("%Y-%m") <= end].copy()
            stations["station"] = stations["station_name"].str.upper().str.strip()

            rail = lookup[lookup.kind == "mrt"].merge(stations, on="station")

            rail = distances(rail, lat, lon).drop_duplicates("station")

            close = rail[rail.metres <= 1000]

            st.metric("MRT stations within 1 km by " + end_quarter, len(close))
            if close.empty and not rail.empty:
                close = rail.head(1).copy()
                close["station"] += " (nearest, over 1 km)"

            table(
                close,
                {
                    "station": "Station",
                    "codes": "Line codes",
                    "mrt_opened": "Opened",
                },
            )
        except (KeyError, OSError, ValueError) as error:
            st.warning(f"Check mrt_stations.csv. {error}")

    with sch:
        try:
            schools = get("Generalinformationofschools")
            schools["postal"] = schools["postal_code"].str.strip().str.zfill(6)
            schools = schools.merge(
                lookup[lookup.kind == "school"],
                how="left",
                on="postal",
                validate="m:1",
            )
            points = distances(schools, lat, lon)

            close = points[points.metres <= 1000]

            st.metric("Schools within approximately 1 km", len(close))
            level = st.selectbox(
                "School level",
                ["All"] + sorted(close.mainlevel_code.dropna().unique()),
                key="aid_level",
            )
            if level != "All":
                close = close[close.mainlevel_code == level]

            table(
                close,
                {
                    "school_name": "School",
                    "mainlevel_code": "Level",
                    "address": "Address",
                },
            )
        except (KeyError, OSError, ValueError) as error:
            st.warning(f"Check Generalinformationofschools.csv. {error}")

    with sport:
        try:
            sites = distances(get("SportFacilities"), lat, lon)

            close = sites[sites.metres <= 1000]
            # gym and court same spot btw
            # Keep both activities in the table but count the point only once.

            st.metric(
                "Sports locations within 1 km",
                len(close.drop_duplicates(["latitude", "longitude"])),
            )
            activity = st.selectbox(
                "Activity",
                ["All"] + sorted(close.sportsfacility.dropna().unique()),
                key="aid_sport",
            )
            if activity != "All":
                close = close[close.sportsfacility == activity]

            close = close.drop_duplicates(
                ["venuename", "sportsfacility", "latitude", "longitude"]
            )

            table(close, {"venuename": "Venue", "sportsfacility": "Activity"})
        except (KeyError, OSError, ValueError) as error:
            st.warning(f"Check SportFacilities.csv. {error}")
