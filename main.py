import streamlit as st
import setup
import mrtanalysis as ma
import filteringbyarea as area
import filteringbyflat as flat
import filteringbymedian as median
import priceovertime as price

def main():
    st.title("renting")
    datarent05, datarent21, meanrent, mrt = setup.setup()
    datarent21 = ma.add_mrt(datarent21, mrt)
    growthdata = price.growth(datarent05, "2025-Q3", "2026-Q3")
    st.subheader("Top 10 Fastest Rental Increases")
    st.dataframe(growthdata.head(10))
    data = datarent21.copy()
    data = area.filtering_by_area(data)
    data = flat.filtering_by_flat(data)
    data = median.filter(data)
if __name__ == "__main__":
    main()