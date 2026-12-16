import streamlit as st
import setup

from backend.FilterCode import filteringbyarea as area
from backend.FilterCode import filteringbyflat as flat
from backend.FilterCode import filteringbymedian as median
from backend.FilterCode import priceovertime as price

def main():
    st.title("renting")
    datarent05, datarent21, meanrent = setup.setup()
    data = datarent21.copy()
    data = area.filtering_by_area(data)
    data = flat.filtering_by_flat(data)
    data = median.filter(data)
if __name__ == "__main__":
    main()