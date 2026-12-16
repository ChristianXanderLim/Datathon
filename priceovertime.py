import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

import setup

# We r referencing the "/data/MedianRentByTownAndFlatType.csv" dataset [ 2005 - 2026 ]
# make sure to use this function BEFORE filtering
def graph(data, town, flattype):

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


