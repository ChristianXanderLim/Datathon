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
#growth
def growth(data, start, end):
    data = data.copy()
    data["median_rent"] = pd.to_numeric(data["median_rent"], errors="coerce")
    data = data.dropna(subset=["median_rent"]).reset_index(drop=True)

    starting_rents = {}

    for row_index in range(len(data)):
        if data.loc[row_index, "quarter"] == start:
            town = data.loc[row_index, "town"].strip()
            flat_type = data.loc[row_index, "flat_type"]
            rent = data.loc[row_index, "median_rent"]
            starting_rents[(town, flat_type)] = rent

    growth_rows = []

    for row_index in range(len(data)):
        if data.loc[row_index, "quarter"] == end:
            town = data.loc[row_index, "town"].strip()
            flat_type = data.loc[row_index, "flat_type"]
            key = (town, flat_type)

            if key in starting_rents:
                old_rent = starting_rents[key]
                new_rent = data.loc[row_index, "median_rent"]
                rent_increase = new_rent - old_rent
                growth_percent = round(rent_increase / old_rent * 100, 2)
                growth_rows.append([
                    growth_percent,
                    town,
                    flat_type,
                    old_rent,
                    new_rent,
                    rent_increase
                ])

    result = pd.DataFrame(
        growth_rows,
        columns=[
            "Growth",
            "Town",
            "Flat Type",
            "Old Rent",
            "New Rent",
            "Increase",
        ],
    )
    return result.sort_values("Growth", ascending=False)
    #end growth