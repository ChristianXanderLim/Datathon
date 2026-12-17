import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

#flat type
Flat = ["1-ROOM","2-ROOM","3-ROOM","4-ROOM","5-ROOM","EXECUTIVE", "1-RM", "2-RM","3-RM","4-RM","5-R,","EXEC"]
def filtering_by_flat(data):
  
  data = data.copy()
  data["flat_type"] = data["flat_type"].astype(str).str.strip().str.upper()
  flat = st.selectbox("Filter by Flat Type", Flat)
  if flat != "All":
    data = data[data["flat_type"] == flat]
  st.dataframe(data)
  return data
#end of filtering by flats


