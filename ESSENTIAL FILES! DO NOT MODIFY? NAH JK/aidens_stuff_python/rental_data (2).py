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

def optional_csv(name, notes):
    try:
        return read(name)
    except (ValueError, OSError) as error:
        notes.append(f"Skipped {name}.csv ({error})")
        return None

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
    rent = read("RentingOutofFlatsfromJan2021")
    median = read("MedianRentByTownAndFlatType")
    mrt = read("mrt_stations")

    if rent is None or median is None or mrt is None:
        raise ValueError("Check data/ for both HDB rent files and mrt_stations.csv")

    for df in [rent,median,mrt]:
        df["town"] = df["town"].str.upper().str.strip()

    for df in [rent,median]:
        flat = df["flat_type"].str.strip().str.upper()
        flat = flat.str.replace("-ROOM","-RM")
        df["flat_type"] = flat.replace("EXECUTIVE","EXEC")
        df["rent"] = pd.to_numeric(df["rent"],errors="coerce")
        df.dropna(subset=["town","flat_type","rent"],inplace=True)

    rent = rent[rent["rent"]>0].copy()
    median = median[median["rent"]>0].copy()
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
