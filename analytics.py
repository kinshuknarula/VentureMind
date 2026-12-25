import pandas as pd

def business_metrics(df):
    revenue = float(df["revenue"].sum())
    orders = int(df["order_id"].nunique())
    items = float(df["quantity"].sum())
    return {"revenue": revenue, "orders": orders, "items": items,
            "aov": revenue / orders if orders else 0.0}

def menu_metrics(df):
    return (df.groupby("item", as_index=False)
            .agg(Revenue=("revenue", "sum"),
                 Quantity_Sold=("quantity", "sum"),
                 Order_Count=("order_id", "nunique"))
            .sort_values("Revenue", ascending=False)
            .reset_index(drop=True))

def profitability_metrics(df, cost_available):
    empty = {"available": False, "matched": pd.DataFrame(), "products": pd.DataFrame(),
             "revenue": 0.0, "cost": 0.0, "gross_profit": 0.0, "margin": 0.0}
    if not cost_available or "unit_cost" not in df.columns:
        return empty
    matched = df.dropna(subset=["unit_cost"]).copy()
    if matched.empty:
        return {**empty, "available": True}
    revenue = float(matched["revenue"].sum())
    cost = float(matched["total_cost"].sum())
    gp = float(matched["gross_profit"].sum())
    products = (matched.groupby("item", as_index=False)
                .agg(Revenue=("revenue", "sum"),
                     Ingredient_Cost=("total_cost", "sum"),
                     Gross_Profit=("gross_profit", "sum"),
                     Quantity_Sold=("quantity", "sum")))
    products["Profit_Margin_%"] = products.apply(
        lambda r: (r["Gross_Profit"] / r["Revenue"] * 100) if r["Revenue"] else None, axis=1
    )
    products = products.sort_values("Gross_Profit", ascending=False).reset_index(drop=True)
    return {"available": True, "matched": matched, "products": products,
            "revenue": revenue, "cost": cost, "gross_profit": gp,
            "margin": gp / revenue * 100 if revenue else 0.0}

def daily_sales(df):
    result = df.groupby(df["order_date"].dt.date, as_index=False)["revenue"].sum()
    result.columns = ["Date", "Revenue"]
    return result.sort_values("Date")

def period_comparison(df):
    dates = sorted(df["order_date"].dt.date.unique())
    if len(dates) < 2:
        return None
    mid = len(dates) // 2
    d1, d2 = dates[:mid], dates[mid:]
    p1 = df[df["order_date"].dt.date.isin(d1)]
    p2 = df[df["order_date"].dt.date.isin(d2)]
    r1, r2 = float(p1["revenue"].sum()), float(p2["revenue"].sum())
    o1, o2 = int(p1["order_id"].nunique()), int(p2["order_id"].nunique())
    aov1 = r1/o1 if o1 else 0
    aov2 = r2/o2 if o2 else 0
    ar1, ar2 = r1/len(d1), r2/len(d2)
    change = ((ar2-ar1)/ar1*100) if ar1 else None
    m1 = p1.groupby("item")["revenue"].sum()
    m2 = p2.groupby("item")["revenue"].sum()
    menu = pd.concat([m1,m2],axis=1,keys=["Earlier Revenue","Recent Revenue"]).fillna(0)
    menu["Revenue Change"] = menu["Recent Revenue"] - menu["Earlier Revenue"]
    menu["Change %"] = menu.apply(
        lambda x: (x["Revenue Change"]/x["Earlier Revenue"]*100) if x["Earlier Revenue"] else None, axis=1
    )
    return {"avg_daily_revenue_1": ar1, "avg_daily_revenue_2": ar2,
            "daily_revenue_change": change, "aov_2": aov2,
            "menu_comparison": menu.sort_values("Revenue Change", ascending=False)}

def trend_metrics(df, daily):
    if daily.empty:
        return {}
    best = daily.loc[daily["Revenue"].idxmax()]
    worst = daily.loc[daily["Revenue"].idxmin()]
    weekday = df[df["order_date"].dt.dayofweek < 5]
    weekend = df[df["order_date"].dt.dayofweek >= 5]
    wd = weekday.groupby(weekday["order_date"].dt.date)["revenue"].sum()
    we = weekend.groupby(weekend["order_date"].dt.date)["revenue"].sum()
    return {"best_day": best, "worst_day": worst,
            "weekday_avg": float(wd.mean()) if not wd.empty else 0,
            "weekend_avg": float(we.mean()) if not we.empty else 0}
