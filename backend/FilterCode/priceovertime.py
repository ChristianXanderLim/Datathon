import numpy as np
import pandas as pd
import matplotlib as plt
import streamlit as st

# We r referencing the "/data/MedianRentByTownAndFlatType.csv" dataset [ 2005 - 2026 ]
# make sure to use this function BEFORE filtering
def graph(data, town, flattype):

    graphdata = []
    years = []
    
    # get the data
    data.query[f'town == {town} & flat_type == {flattype}']
    for row in range(len(data)):
        graphdata.append(data.at[row, "median_rent"])
        years.append(data.at[row, "quuarter"])
    
    # make the graph
    fig, ax = plt.subplots()
    ax.plot(years, graphdata)

    ax.set_title("prices over time")
    ax.set_xlabel("quarter")
    