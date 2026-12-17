import pandas as pd
from convert_geo import data

key = ["block", "street_name"]

def csv_label(s):
    return s.lower().replace("_", "").replace(" ", "").replace("-", "")

def read(name):
    for file in data.glob("*.csv"):
        if csv_label(file.stem) != csv_label(name):
            continue

        df = pd.read_csv(file, dtype=str)
        df.columns = df.columns.map(csv_label)

        names = {"blkno":"block", "street":"street_name", "streetname":"street_name",
                 "flattype":"flat_type", "medianrent":"rent", "rentapprovaldate":"month",
                 "stationname":"station", "mrtopened":"opened", "lat":"latitude",
                 "lon":"longitude", "lng":"longitude"}
        return df.rename(columns=names)
    return None

def fix_address(df):
    for col in key:
        df[col] = df[col].str.upper().str.strip()
        df[col] = df[col].str.replace(r"\s+", " ", regex=True)

def fix_rent(df):
    df["flat_type"] = df["flat_type"].str.upper().str.strip()
    df["flat_type"] = df["flat_type"].str.replace("-ROOM", "-RM")
    df["flat_type"] = df["flat_type"].replace("EXECUTIVE", "EXEC")
    df["rent"] = pd.to_numeric(df["rent"], errors="coerce")
    df = df.dropna(subset=["town", "flat_type"])
    return df[df["rent"] > 0].copy()

def optional_csv(name, notes):
    try:
        return read(name)
    except (ValueError, OSError) as error:
        notes.append(f"Skipped {name}.csv ({error})")
        return None

def required(name, cols):
    df = read(name)
    if df is None:
        raise FileNotFoundError(f"Missing data/{name}.csv")
    for col in cols:
        if col not in df:
            raise ValueError(f"{name}.csv is missing {col}")
    df["town"] = df["town"].str.upper().str.strip()
    return df

def add_age(rent, notes):
    hdb = optional_csv("HDBPropertyInformation", notes)
    if hdb is None:
        hdb = optional_csv("hdb_property", notes)
    if hdb is None:
        return rent
    if "block" not in hdb or "street_name" not in hdb:
        notes.append("Can't match HDB properties without both block and street.")
        return rent

    fix_address(hdb)
    cols = key.copy()
    for col in ["yearcompleted", "maxfloorlvl", "commercial"]:
        if col in hdb:
            cols.append(col)

    hdb = hdb[cols].dropna(subset=key).drop_duplicates()
    hdb = hdb.drop_duplicates(key, keep=False)
    rent = rent.merge(hdb, on=key, how="left", validate="m:1")

    if "yearcompleted" in rent:
        year = rent["month"].str[:4].astype(int)
        built = pd.to_numeric(rent["yearcompleted"], errors="coerce")
        rent["age"] = year - built
        rent.loc[rent["age"] < 0, "age"] = None
    return rent

def load(notes=None):
    if notes is None:
        notes = []
    cols = ["town", "flat_type", "rent"]
    rent = required("RentingOutofFlatsfromJan2021", cols + key + ["month"])
    median = required("MedianRentByTownAndFlatType", cols + ["quarter"])
    mrt = required("mrt_stations", ["town", "type", "opened", "station"])

    rent = fix_rent(rent)
    median = fix_rent(median)
    fix_address(rent)
    date = pd.to_datetime(rent["month"], format="%Y-%m", errors="coerce")
    bad = date.isna().sum()
    if bad:
        notes.append(f"Skipped {bad} approvals with invalid months.")
        rent = rent[date.notna()].copy()
        date = date.dropna()
    rent["quarter"] = rent["month"].str[:4] + "-Q" + date.dt.quarter.astype(str)
    rent = add_age(rent, notes)

    # Bukit Panjang LRT 1999, MRT 2015
    mrt = mrt[mrt["type"].str.contains("MRT", na=False)].copy()
    mrt["opened"] = pd.to_datetime(mrt["opened"], errors="coerce")
    if mrt["opened"].isna().any():
        notes.append("Excluded stations with unknown MRT opening dates from counts.")
    return rent, median, mrt

def stations(mrt, end):
    last = pd.Period(end.replace("-", ""), freq="Q").end_time
    mrt = mrt[mrt["opened"] <= last]
    return mrt.groupby("town")["station"].nunique()
