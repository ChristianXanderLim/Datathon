import streamlit as st
import altair as alt
from html import escape

def overview_chart(rents,growth,start,end):
    left,right = st.columns([1.6,1],gap="large")
    with left:
        st.subheader("Rent over time (median S$/month)")
        wigglyLine = rents.groupby("quarter",as_index=False).median_rent.median()
        if wigglyLine.empty:
            st.info("No published medians for this selection.")
        else:
            chart = alt.Chart(wigglyLine).encode(
                x=alt.X("quarter:O",title=None,axis=alt.Axis(labelAngle=-35,labelOverlap=True)),
                y=alt.Y("median_rent:Q",title=None,scale=alt.Scale(zero=False),axis=alt.Axis(format=",.0f")),
                tooltip=[alt.Tooltip("quarter:O",title="Quarter"),alt.Tooltip("median_rent:Q",title="S$",format=",.0f")])
            st.altair_chart(chart.mark_line(color="#eee5c8",strokeWidth=3,point=len(wigglyLine)<22).properties(height=245),width="stretch")
    with right:
        #growthchart
        st.subheader("Biggest rent jumps")
        # rent going down is good news but wrong chart
        ouch = growth
        if not growth.empty:
            ouch = growth[growth.Growth > 0].head(5)
        if ouch.empty:
            st.info("No matching rents for both quarters." if growth.empty else "No rent increases in this selection.")
        for _,row in ouch.iterrows():
            label = escape(row.Town.title()+" · "+row["Flat Type"])
            # biggest ouch gets the whole bar
            width = 100 * row.Growth / ouch.Growth.max()
            st.markdown(f'<div class="rt-item"><div class="rt-line"><span>{label}</span><b>+{row.Growth:.2f}%</b></div><div class="rt-track"><div class="rt-fill" style="width:{width}%"></div></div></div>',unsafe_allow_html=True)
    if not growth.empty:
        st.subheader("Rent ups and downs")
        st.dataframe(growth.rename(columns={"Old Rent":start+" (S$)","New Rent":end+" (S$)","Growth":"Growth (%)","Increase":"Change (S$)"}),hide_index=True,width="stretch")
    #end of growthchars

def old_stuff(all_records,approvals):
    st.subheader("Past rentals", help="Shows the latest 500 matching records.")
    timeTravel = st.checkbox("Show all dates",key="rt_all")
    table = approvals
    if timeTravel:
        table = all_records
    months = ["All months"]+sorted(table.rent_approval_date.unique(),reverse=True)
    if st.session_state.get("rt_month") not in months:
        st.session_state.pop("rt_month",None)
    # all months = all months in the range. unless u ticked the thing above
    month = st.selectbox("Approval month",months,key="rt_month")
    if month!="All months":
        table = table[table.rent_approval_date==month]
    table = table.sort_values("rent_approval_date",ascending=False)
    fields = {"rent_approval_date":"Month","town":"Town","block":"Block","street_name":"Street","flat_type":"Flat type","median_rent":"Monthly rent (S$)"}
    st.dataframe(table[list(fields)].head(500).rename(columns=fields),hide_index=True,width="stretch")
