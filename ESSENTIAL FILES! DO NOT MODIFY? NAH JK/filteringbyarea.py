import pandas as pd
import streamlit as st

#all areas
areas = ['ANG MO KIO', 'BEDOK', 'BISHAN', 'BUKIT BATOK', 'BUKIT MERAH', 'BUKIT PANJANG', 'BUKIT TIMAH', 'CENTRAL', 'CHOA CHU KANG', 'CLEMENTI', 'GEYLANG', 'HOUGANG', 'JURONG EAST', 'JURONG WEST', 'KALLANG/WHAMPOA', 'LIM CHU KANG', 'MARINE PARADE', 'PASIR RIS', 'PUNGGOL', 'QUEENSTOWN', 'SEMBAWANG', 'SENGKANG', 'SERANGOON','TAMPINES','TOA PAYOH','WOODLANDS','YISHUN']

def filtering_by_area(data):
    data = data.copy()
    data["town"] = data["town"].str.strip().str.upper()
    TOWN = ["All"] + sorted(data["town"].dropna().unique())
    town = st.selectbox("Filter by Town", TOWN)
    if town != "All":
        data = data[data["town"] == town]
    return data