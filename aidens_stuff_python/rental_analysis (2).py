import pandas as pd

def select_rows(df, towns, flat, start, end):
    in_range = df["quarter"].between(start, end)
    df = df[in_range]
    if towns:
        df = df[df["town"].isin(towns)]
    if flat != "All":
        df = df[df["flat_type"] == flat]
    return df.copy()

def growth(df, start, end):
    old = {}
    new = {}
    for q, prices in [(start, old), (end, new)]:
        rows = df[df["quarter"] == q]
        for town, flat, rent in rows[["town", "flat_type", "rent"]].values:
            prices[town, flat] = rent

    ans = []
    for town, flat in old:
        if (town, flat) not in new:
            continue
        a = old[town, flat]
        b = new[town, flat]
        ans.append([town, flat, a, b, b - a])

    cols = ["town", "flat_type", "old", "new", "change"]
    res = pd.DataFrame(ans, columns=cols)
    for col in ["old", "new", "change"]:
        res[col] = res[col].astype(df["rent"].dtype)
    res["growth_pct"] = (100 * res["change"] / res["old"]).round(2)
    return res.sort_values("growth_pct", ascending=False)

def best(df, budget):
    # median first, then budget
    groups = df.groupby(["town", "flat_type"])["rent"]
    ans = groups.agg(["median", "size"]).reset_index()
    ans.columns = ["town", "flat_type", "rent", "records"]
    ans = ans[ans["rent"] <= budget].copy()
    ans["left_over"] = budget - ans["rent"]
    return ans.sort_values("rent")

def match_counts(rent, cols):
    rows = []
    for col in cols:
        cnt = rent[col].count()
        rows.append({"Measure": col, "Matched": cnt, "Unmatched": len(rent) - cnt})
    return rows
