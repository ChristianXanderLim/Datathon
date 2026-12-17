import pandas as pd

def add_mrt(data, mrt):
    data = data.copy()
    mrt = mrt.copy()
    mrt = mrt[mrt["type"].str.contains("MRT")]
    count = mrt.groupby("town")["station_name"].nunique()
    data["mrt_count"] = data["town"].map(count)
    return data