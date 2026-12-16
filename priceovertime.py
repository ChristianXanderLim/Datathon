import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# We r referencing the "/data/MedianRentByTownAndFlatType.csv" dataset [ 2005 - 2026 ]
# make sure to use this function BEFORE filtering
def drawgraph(data, town, flattype):

    graphdata = []
    years = []
    
    # query for data
    data.query(f"town == '{town}' & flat_type == '{flattype}'")
    for row in range(len(data)):
        if data.at[row, 'town'] == town and data.at[row, 'flat_type'] == flattype:
            graphdata.append(data.at[row, "median_rent"])
            years.append(data.at[row, "quarter"])
    # Line Graph drawing
    fig, ax = plt.subplots()
    ax.plot(years, graphdata, color="black", marker = "o")

    ax.set_title("prices over time")
    ax.set_xlabel("quarter")
    ax.set_ylabel("price")

    st.pyplot(fig)

    # 

def calculategrowth(data, start, end):
    data = data.copy()
    data["median_rent"] = pd.to_numeric(data["median_rent"], errors="coerce")
    data = data.dropna(subset=["median_rent"])
    mp = {}
    ans = []
    for i in data.index:
        town = data.at[i, "town"].strip()
        flat = data.at[i, "flat_type"]
        rent = data.at[i, "median_rent"]
        q = data.at[i, "quarter"]
        if q == start:
            mp[(town, flat)] = rent
    for i in data.index:
        town = data.at[i, "town"].strip()
        flat = data.at[i, "flat_type"]
        rent = data.at[i, "median_rent"]
        q = data.at[i, "quarter"]
        if q == end and (town, flat) in mp:
            old = mp[(town, flat)]
            diff = rent - old
            pct = round(diff / old * 100, 2)
            ans.append([pct, town, flat, old, rent, diff])
    ans.sort(reverse=True)
    return pd.DataFrame(ans, columns=[
        "Growth (%)", "Town", "Flat Type",
        "Old Rent", "New Rent", "Increase"
    ])