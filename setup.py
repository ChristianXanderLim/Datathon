import pandas as pd

# DO NOT MODIFY!!

def setup():
    rentbytown05 = pd.read_csv("/workspaces/Datathon/data/MedianRentByTownAndFlatType.csv")
    rentbytown21 = pd.read_csv("/workspaces/Datathon/data/RentingOutofFlatsfromJan2021.csv")
    meanrent = pd.read_csv("/workspaces/Datathon/data/MedianRentByTownAndFlatType.csv")
    return rentbytown05.copy(), rentbytown21.copy(), meanrent.copy()

setup()
print("helloworld")

