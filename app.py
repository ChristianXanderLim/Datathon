import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


# Median Rent
def filtering_by_median(data):
  # Convert to numeric so '-' or 'na' doesn't crash the price filter
  data["median_rent"] = pd.to_numeric(data["median_rent"], errors="coerce")

  # Price Filtering ( For Monthly Rent )
  price = st.selectbox(
      "Filter by Monthly Rent",
      [
          "All",
          "0 < price <= $1000",
          "1000 < price <= $2000",
          "2000 < price <= $3000",
          "3000 < price <= $4000",
      ],
  )

  # Filter by 0 < price <= $1000
  if price == "0 < price <= $1000":
    data = data[(data["median_rent"] > 0) & (data["median_rent"] <= 1000)]

  # Filter by 1000 < price <= $2000
  elif price == "1000 < price <= $2000":
    data = data[(data["median_rent"] > 1000) & (data["median_rent"] <= 2000)]

  # Filter by 2000 < price <= $3000
  elif price == "2000 < price <= $3000":
    data = data[(data["median_rent"] > 2000) & (data["median_rent"] <= 3000)]

  # Filter by 3000 < price <= $4000
  elif price == "3000 < price <= $4000":
    data = data[(data["median_rent"] > 3000) & (data["median_rent"] <= 4000)]
  # End Of Price Filtering

  # Filter by
  st.dataframe(data)

  # Visual: Average Median Rent by Town
  if not data.empty and "town" in data.columns:
    avg_by_town = data.groupby("town")["median_rent"].mean().sort_values()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(avg_by_town.index, avg_by_town.values)
    ax.set_xlabel("Average Median Rent (S$)")
    ax.set_ylabel("Town")
    ax.set_title(f"Average Median Rent by Town ({price})")
    plt.tight_layout()
    st.pyplot(fig)

  return data
from setup import setup

Medianrentbytown, rentbytown21, meanrent = setup()
filtering_by_median(Medianrentbytown)
