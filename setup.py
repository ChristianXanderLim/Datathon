import pandas as pd

# DO NOT MODIFY!!! ( Base Foundation )

def setup():
    Medianrentbytown = pd.read_csv("data/MedianRentByTownAndFlatType.csv")
    rentbytown21 = pd.read_csv("data/RentingOutofFlatsfromJan2021.csv")
    meanrent = pd.read_csv("data/Singapore_rents_2023-Q4_to_2026-Q3_HDB_and_private_non-landed_-_Summary.csv")
    MRTfactor = pd.read_csv("data/mrt_stations.csv")
    return Medianrentbytown.copy(), rentbytown21.copy(), meanrent.copy(), MRTfactor.copy()
