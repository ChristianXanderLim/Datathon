import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

#Median Rent
def filter(data):
    #Price Filtering ( For Monthly Rent )
    data["median_rent"] = pd.to_numeric(data["median_rent"], errors="coerce")
    price = st.selectbox("Filter by Monthly Rent",[
          "All",
          "0 < price <= 1000",
          "1000 < price <= 2000",
          "2000 < price <= 3000",
          "3000 < price <= 4000",],)

    #Filter by 0 < price <= $1000
    if price == "0 < price <= 1000":
        data = data[(data["median_rent"] > 0) & (data["median_rent"] <= 1000)]
    #Filter by 1000 < price <= $2000
    elif price == "1000 < price <= 2000":
        data = data[(data["median_rent"] > 1000) & (data["median_rent"] <= 2000)]
    #Filter by 2000 < price <= $3000
    elif price == "2000 < price <= 3000":
        data = data[(data["median_rent"] > 2000) & (data["median_rent"] <= 3000)]
    #Filter by 3000 < price <= $4000
    elif price == "3000 < price <= 4000":
        data = data[(data["median_rent"] > 3000) & (data["median_rent"] <= 4000)]
    
    st.dataframe(data)
    return data
#end of median filtering


