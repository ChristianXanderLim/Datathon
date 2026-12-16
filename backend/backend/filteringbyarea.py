import numpy as np
import pandas as pd
import matplotlib as plt
import streamlit as st

#town type
TOWN = ["ANG MO KIO", "BEDOK", "BISHAN", "BUKIT BATOK", "BUKIT MERAH", "BUKIT PANJANG", "BUKIT TIMAH", "CENTRAL", "CHOA CHU KANG", "CLEMENTI", "GEYLANG", "HOUGANG", "JURONG EAST", "JURONG WEST", "KALLANG/WHAMPOA", "LIM CHU KANG", "MARINE PARADE", "PASIR RIS", "PUNGGOL", "QUEENSTOWN", "SEMBAWANG", "SENGKANG", "SERANGOON", "TAMPINES", "TOA PAYOH", "WOODLANDS", "YISHUN"]
def filtering_by_area(data):
  data = data.copy()
  data["towns_type"] = data["town_type"].astype(str).str.strip().str.upper()
  flat = st.selectbox("Filter by town Type", flat)
  if flat != "All":
    data = data[data["town_type"] == TOWN]
  st.dataframe(data)
  return data