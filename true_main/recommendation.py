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
address = ["block", "street_name"]
market = ["town", "flat_type"]
keys = market + ["q"]
amenities = ["MRT", "Bus stops", "Schools", "Sports"]


def read(name):
    # in case codespaces gives us 98,108,107 again
    raw = (data / (name + ".csv")).read_bytes()
    if re.match(rb"^(?:\d{1,3},){10}", raw[:100]):
        raw = bytes(map(int, raw.strip().rstrip(b",").split(b",")))
    df = pd.read_csv(BytesIO(raw), dtype=str, encoding="utf-8-sig")
    df.columns = df.columns.str.lower().str.strip()
    return df


def coordinates(df):
    df = df.copy()
    for col in ["latitude", "longitude"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df[df.latitude.between(1, 1.6) & df.longitude.between(103, 105)].copy()


def add_places(blocks, lookup, end):
    from sklearn.neighbors import BallTree

    bus = read("bus_stops")
    sport = read("SportFacilities")

    schools = read("Generalinformationofschools")
    schools["postal"] = schools.postal_code.str.zfill(6)
    schools = schools.merge(
        lookup[lookup.kind == "school"], on="postal", validate="m:1"
    )

    rail = read("mrt_stations")
    opened = pd.to_datetime(rail.mrt_opened, errors="coerce")
    rail = rail[opened <= end.end_time].copy()
    rail["station"] = rail.station_name.str.upper().str.strip()
    rail = rail.merge(lookup[lookup.kind == "mrt"], on="station")

    # bus stops within 500m, everything else 1km
    xy = ["latitude", "longitude"]
    points = np.radians(blocks[xy].values)

    for label, sites in zip(amenities, [rail, bus, schools, sport]):
        sites = coordinates(sites)
        if label == "Sports":
            sites = sites.drop_duplicates(xy)
        if label == "Bus stops":
            sites = sites.drop_duplicates("bus_stop_num")

        radius = 500 if label == "Bus stops" else 1000
        tree = BallTree(np.radians(sites[xy].values), metric="haversine")
        blocks[label] = tree.query_radius(
            points, r=radius / 6371000, count_only=True
        )

    return blocks


# get last year and next year for the same town + flat type
def rent_history():
    med = read("MedianRentByTownAndFlatType")
    med["q"] = pd.PeriodIndex(med.quarter.str.replace("-", ""), freq="Q")
    med["Rent"] = pd.to_numeric(med.median_rent, errors="coerce")
    med = med[med.Rent > 0].copy()
    for col in market:
        med[col] = med[col].str.strip().str.upper()

    med = med.groupby(keys, as_index=False)["Rent"].median()
    prices = {}
    for row in med.itertuples():
        prices[row.town, row.flat_type, row.q] = row.Rent

    earlier = []
    later = []
    for row in med.itertuples():
        # 4 quarters back, not 4 rows back. some quarters are missing
        earlier.append(prices.get((row.town, row.flat_type, row.q - 4), np.nan))
        later.append(prices.get((row.town, row.flat_type, row.q + 4), np.nan))

    med["Earlier"] = earlier
    med["Later"] = later
    med["Previous growth"] = 100 * (med.Rent / med.Earlier - 1)
    med["Growth"] = 100 * (med.Later / med.Rent - 1)
    same_size = med.groupby(["q", "flat_type"])
    med["Relative rent"] = med.Rent / same_size["Rent"].transform("median")
    med["Market trend"] = same_size["Previous growth"].transform("median")
    return med


def block_data(med):
    rentals = read("RentingOutofFlatsfromJan2021")
    rentals["q"] = pd.to_datetime(rentals.rent_approval_date).dt.to_period("Q")
    rentals["flat_type"] = rentals.flat_type.str.replace("-ROOM", "-RM").replace(
        "EXECUTIVE", "EXEC"
    )

    properties = read("HDBPropertyInformation").rename(
        columns={"blk_no": "block", "street": "street_name"}
    )

    lookup = read("amenity_locations")
    blocks = coordinates(lookup[lookup.kind == "block"])[
        address + ["latitude", "longitude"]
    ]

    for df in [rentals, properties, blocks]:
        for col in address:
            df[col] = (
                df[col]
                .str.upper()
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )

    blocks = add_places(blocks, lookup, med.q.max())
    rentals = rentals.merge(
        blocks[address + amenities], on=address, how="left", validate="m:1"
    )

    prop = properties[address + ["year_completed"]].drop_duplicates()
    prop = prop.drop_duplicates(address, keep=False)
    rentals = rentals.merge(prop, on=address, how="left", validate="m:1")

    built = pd.to_numeric(rentals.year_completed, errors="coerce")
    rentals["Block age"] = rentals.q.dt.year - built
    rentals.loc[rentals["Block age"] < 0, "Block age"] = np.nan

    groups = rentals.groupby(keys)
    stats = groups[["Block age"] + amenities].median()
    stats["Approvals"] = groups.size()

    required = ["Growth", "Previous growth", "Block age", "Approvals"]
    df = med.join(stats, on=keys)
    df = df.dropna(subset=required).copy()

    return df


def mrt_counts(df):
    # only count stations open at the start

    rail = read("mrt_stations")
    rail = rail[rail.type.str.contains("MRT", na=False)].copy()
    rail["opened"] = pd.to_datetime(
        rail.mrt_opened, errors="coerce"
    ).dt.to_period("Q")

    for q in df.q.unique():
        rows = df.q == q
        towns = df.loc[rows, "town"]
        opened = rail[rail.opened <= q]

        new = opened[opened.opened > q - 4]

        counts = opened.groupby("town").station_name.nunique()
        added = new.groupby("town").station_name.nunique()
        df.loc[rows, "MRT stations"] = towns.map(counts).fillna(0)
        df.loc[rows, "New MRT stations"] = towns.map(added).fillna(0)
    return df


# turn town and flat type into yes/no columns
def inputs(rows):
    return pd.get_dummies(rows[factors], columns=market, dtype=float)


factors = [
    "Previous growth",
    "Market trend",
    "Relative rent",
    "Rent",
    "Block age",
    "Approvals",
    "MRT stations",
    "New MRT stations",
    "town",
    "flat_type",
]


def train_forest(train):
    from sklearn.ensemble import RandomForestRegressor

    x = inputs(train)
    y = train["Growth"]

    # 80 trees guess the % increase and we take their average
    forest = RandomForestRegressor(
        n_estimators=80,
        max_depth=9,
        min_samples_leaf=8,
        max_features=0.7,
        random_state=42,
    )

    forest.fit(x, y)
    return forest


def average_error(forest, test):
    x = inputs(test)
    x = x.reindex(columns=forest.feature_names_in_, fill_value=0)

    guesses = forest.predict(x)
    errors = (test["Growth"] - guesses).abs()
    return errors.mean()


def check_factors(forest, test, error):
    # mess up one column at a time and see how much worse the guesses get
    rng = np.random.default_rng(42)
    results = []

    for name in factors:
        shuffled = test.copy()
        errors = []

        for i in range(10):
            shuffled[name] = rng.permutation(test[name].to_numpy())
            errors.append(average_error(forest, shuffled))

        label = name
        if name in market:
            label = name.replace("_", " ").capitalize()
        results.append([label, np.mean(errors) - error])

    table = pd.DataFrame(results, columns=["Factor", "Added error (pp)"])
    return table.set_index("Factor").sort_values(
        "Added error (pp)", ascending=False
    )


@st.cache_data(show_spinner="Asking 80 trees about rent… 🌳")
def analyse(versions):
    med = rent_history()
    df = block_data(med)
    df = mrt_counts(df)

    # test the last 4 quarters. training needs the full year of results by then
    cutoff = df.q.max() - 3
    train = df[df.q + 4 <= cutoff]
    test = df[df.q >= cutoff]

    if train.empty or test.empty:
        raise ValueError("Insufficient history for a one-year test.")

    forest = train_forest(train)
    error = average_error(forest, test)
    baseline = test["Growth"].abs().mean()  # what if we guessed 0 every time

    importance = check_factors(forest, test, error)

    return df, importance, error, baseline, len(train), len(test), cutoff


def show_recommendations():
    if not st.checkbox(
        "Ask the trees",
        key="rf_growth",
        help="80 trees estimate yearly rent growth across all towns.",
    ):
        return

    versions = []
    for file in sorted(data.glob("*.csv")):
        versions.append((file.name, file.stat().st_mtime_ns))

    try:
        df, importance, error, baseline, _, _, _ = analyse(versions)
    except (ImportError, ValueError, KeyError, OSError) as e:
        st.error(str(e))
        return

    show_errors(importance, error, baseline)
    compare_towns(df)


def show_errors(importance, error, baseline):
    st.subheader(
        "Stuff that matters",
        help="Longer positive bars mean the model made bigger errors when we mixed up that factor. This does not prove cause and effect. Errors are in percentage points.",
    )

    a, b = st.columns(2)
    a.metric("Forest error", f"{error:.2f} pp")
    b.metric("Guessing no change", f"{baseline:.2f} pp")

    if error >= baseline:
        st.warning("The trees didn’t beat a guess of no change.")

    st.bar_chart(importance, horizontal=True, sort=False)
    with st.expander("Show me the numbers"):
        st.dataframe(importance.round(3))


def compare_towns(df):
    st.markdown("#### Rent around Singapore")
    periods = sorted(df.q.unique(), reverse=True)
    q = st.selectbox(
        "Yearly comparison",
        periods,
        format_func=lambda q: f"{q} – {q+4}",
        key="rf_period",
    )

    sample = df[df.q == q]
    types = sorted(sample.flat_type.unique())
    default = 0
    if "4-RM" in types:
        default = types.index("4-RM")

    flat = st.selectbox("Flat type", types, index=default, key="rf_size")

    towns = sample[sample.flat_type == flat].copy()
    towns["Growth"] = towns.Growth.round(3)
    columns = [
        "town",
        "Rent",
        "Later",
        "Growth",
        "Approvals",
        "Block age",
        "MRT stations",
        "New MRT stations",
    ]
    labels = {
        "town": "Town",
        "Rent": "Start",
        "Later": "End",
        "Growth": "Growth (%)",
    }

    table = towns[columns].sort_values("Growth", ascending=False)
    table = table.rename(columns=labels).round(2)
    st.dataframe(table, hide_index=True)

    compare_growth(towns)


def compare_growth(towns):
    choices = [
        "Block age",
        "MRT stations",
        "New MRT stations",
        "Approvals",
        "Previous growth",
        "Relative rent",
    ]

    factor = st.selectbox(
        "Compare rent growth with", choices + amenities, key="rf_factor"
    )

    if factor in amenities:
        st.info("Current map only. Excluded from training.")

    pairs = towns[[factor, "Growth", "town"]].dropna()
    same_values = pairs[factor].nunique() < 2 or pairs.Growth.nunique() < 2
    if len(pairs) < 3 or same_values:
        st.info("Not enough variation. Pick something else.")
    else:
        corr = pairs[factor].corr(pairs.Growth)
        st.write(f"Correlation ({len(pairs)} towns): {corr:+.2f}")
        st.scatter_chart(pairs, x=factor, y="Growth", y_label="Annual growth (%)")
        with st.expander("Show me the towns"):
            st.dataframe(pairs.sort_values(factor).round(3), hide_index=True)


if __name__ == "__main__":
    show_recommendations()
