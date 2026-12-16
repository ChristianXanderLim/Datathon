

# Guys dont touch this file yet ok ill go do it -Christian

import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Rent.cheap", layout="wide")
# todo: fix
@st.cache_data
def load_data():
    np.random.seed(42)
    dates = pd.date_range("2026-01-01", periods=30)
    return pd.DataFrame({
        "Date": np.tile(dates, 3),
        "Region": np.repeat(["North", "South", "West"], 30),
        "Rent Price": np.random.randint(1000, 5000, size=90),
        "Orders": np.random.randint(10, 80, size=90),
    })

df = load_data()

st.sidebar.header("Filter Options")
selected_regions = st.sidebar.multiselect(
    "Select Regions",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)
min_revenue = st.sidebar.slider("Minimum Rent", 1000, 5000, 1500)

# Filter
filtered_df = df[
    (df["Region"].isin(selected_regions)) & 
    (df["Revenue"] >= min_revenue)
]
st.title(" Nationwide Rent Prices")


st.divider()

# 6. Tabs for Visuals & Raw Data
tab1, tab2 = st.tabs([" Rental Trends", " Data Explorer"])


with tab1:
    st.subheader("Filtered Records")
    st.dataframe(filtered_df, use_container_width=True)


