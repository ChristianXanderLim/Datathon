import streamlit as st
import setup

import filteringbyarea as area
import filteringbyflat as flat
import filteringbymedian as median
import priceovertime as price

def main():
    st.title("renting")
    datarent05, datarent21, meanrent = setup.setup()
    data = datarent21.copy()
    data = area.filtering_by_area(data)
    data = flat.filtering_by_flat(data)
    data = median.filter(data)
if __name__ == "__main__":
    main()