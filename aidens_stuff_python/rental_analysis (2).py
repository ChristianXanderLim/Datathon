import pandas as pd

def select_rows(df,towns,flat,start,end):
    df = df[df["quarter"]>=start]
    df = df[df["quarter"]<=end]
    if len(towns)>0:
        df = df[df["town"].isin(towns)]
    if flat!="All":
        df = df[df["flat_type"]==flat]
    return df.copy()


def growth(df,start,end):
    old = {}
    new = {}
    for q,town,flat,x in df[["quarter","town","flat_type","rent"]].values:
        if q==start:
            old[town,flat] = x
        if q==end:
            new[town,flat] = x

    ans = []
    for town,flat in old:
        if (town,flat) not in new:
            continue
        a = old[town,flat]
        b = new[town,flat]
        ans.append([town,flat,a,b,b-a,(b-a)*100/a])

    cols = ["town","flat_type","old","new","change","growth_pct"]
    res = pd.DataFrame(ans,columns=cols)
    if res.empty:
        for col in cols[2:]:
            res[col] = res[col].astype(float)
    res["growth_pct"] = res["growth_pct"].round(2)
    return res.sort_values("growth_pct",ascending=False)


def best(df,budget):
    # cant filter by budget before taking median
    ans = []
    for (town,flat),group in df.groupby(["town","flat_type"]):
        price = group["rent"].median()
        ans.append([town,flat,price,len(group),budget-price])

    cols = ["town","flat_type","rent","records","left_over"]
    res = pd.DataFrame(ans,columns=cols)
    if res.empty:
        res = res.astype({"rent":float,"records":int,"left_over":float})
    res = res[res["rent"]<=budget]
    return res.sort_values("rent")
