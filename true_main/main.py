#import
from pathlib import Path

import pandas as pd
import streamlit as st
import priceovertime as price
import setup
from rental_style import paint, town_photos
from rental_views import overview_chart,old_stuff
from flat_finder import broke_check

st.set_page_config(page_title="Rentalytics · Singapore", layout="wide",
                   initial_sidebar_state="expanded")

#cocofanto search reference
@st.cache_data(show_spinner="Counting flats… lost count… 🐑")
def load_data(csv_birthday):
    med, records, _, choochoo = setup.setup()
    for df in (med,records,choochoo):
        df["town"] = df.town.str.strip().str.upper()
    for df in (med,records):
        # 4-room and 4-rm pls stop being different
        size = df.flat_type.str.strip().str.upper()
        size = size.str.replace("-ROOM","-RM",regex=False)
        df["flat_type"] = size.replace("EXECUTIVE","EXEC")
        df["median_rent"] = pd.to_numeric(df.median_rent,errors="coerce")
    med = med[med.median_rent>0].groupby(["town","flat_type","quarter"],as_index=False).median_rent.median()
    records = records[records.median_rent>0].dropna(subset=["town","flat_type","rent_approval_date"]).copy()
    dates = pd.to_datetime(records.rent_approval_date,errors="coerce")
    records["quarter"] = dates.dt.to_period("Q").astype(str).str.replace("Q","-Q")
    choochoo = choochoo[choochoo.type.str.contains("MRT",na=False)].copy()
    choochoo["opened"] = pd.to_datetime(choochoo.mrt_opened,errors="coerce")
    return med,records,choochoo

#if staten=mers
def select(df,town,flat):
    if town!="All towns":
        df = df[df.town==town]
    if flat!="All flat types":
        df = df[df.flat_type==flat]
    return df.copy()

# the i give up button
def reset():
    for k in ["rt_town","rt_flat","rt_budget","rt_dates","rt_month","rt_all","aid_town","aid_street","aid_block"]:
        st.session_state.pop(k,None)

def main():
    paint()
    # csv got edited? make streamlit read it again
    csv_birthday = []
    for file in sorted(Path("data").glob("*.csv")):
        csv_birthday.append((file.name, file.stat().st_mtime_ns))
    try:
        med, records, choochoo = load_data(csv_birthday)
    except (ValueError,KeyError,OSError) as err:
        st.error(f"Could not read the project data. {err}")
        return
    quarters = sorted(med.quarter.unique())
    if len(quarters)<2:
        st.error("Two published quarters are needed for a comparison.")
        return
    with st.sidebar:
        st.markdown('<div class="rt-brand"><i></i> Rentalytics</div>',unsafe_allow_html=True)
        town = st.selectbox("Town",["All towns"]+sorted(med.town.unique()),key="rt_town")
        flat = st.selectbox("Flat type",["All flat types"]+sorted(med.flat_type.unique()),key="rt_flat")
        # 5 quarters cos q3 to q3 includes both q3s
        lastFew = quarters[-5:]
        start,end = st.select_slider("Comparison period",quarters,value=(lastFew[0],lastFew[-1]),key="rt_dates")
        st.button("Reset filters",on_click=reset,width="stretch")
    town_photos(town)
    # comparing q3 to q3. fierce competition
    if start==end:
        st.info("Pick two different quarters to see rent changes.")
    rents = select(med[med.quarter.between(start,end)],town,flat)
    last = rents[rents.quarter==end].copy()
    #growth & rent comparison
    growth = pd.DataFrame()
    if start!=end:
        growth = price.growth(rents,start,end)
    all_records = select(records,town,flat)
    approvals = all_records[all_records.quarter.between(start,end)]
    with st.container(key="summary"):
        a,b,c,d = st.columns(4)
        a.metric("Median rent · "+end,"—" if last.empty else f"S${last.median_rent.median():,.0f}")
        b.metric("Median change","—" if growth.empty else f"{growth.Growth.median():+.2f}%")
        c.metric("Groups compared",f"{len(growth):,}")
        d.metric("Rental approvals",f"{len(approvals):,}")
    with st.container(key="report"):
        overview,hunt,theForest,dinosaurs = st.tabs(["Overview","Find a flat","Rent analysis","Records"])
        #comparison chart
        with overview:
            overview_chart(rents,growth,start,end)
        with hunt:
            broke_check(last,approvals,records,choochoo,end)
        # entire forest in here and we still have no greenery data
        with theForest:
            try:
                from recommendation import show_recommendations
            except (ImportError, SyntaxError) as err:
                st.error(f"Rent analysis failed to load. {err}")
            else:
                show_recommendations()
        with dinosaurs:
            old_stuff(all_records,approvals)

if __name__=="__main__":
    main()

#end of main.py
