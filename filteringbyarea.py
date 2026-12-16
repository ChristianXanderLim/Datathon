import pandas as pd
import streamlit as st



def filtering_by_area(data):
    data = data.copy()
    data["town"] = data["town"].str.strip().str.upper()
    TOWN = ["All"] + sorted(data["town"].dropna().unique())
    town = st.selectbox("Filter by Town", TOWN)
    if town != "All":
        data = data[data["town"] == town]
    return data