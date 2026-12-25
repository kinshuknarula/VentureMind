def build_findings(df, products, profit, daily):
    findings = []
    if not products.empty:
        leader = products.iloc[0]
        findings.append({
            "level": "REVENUE OPPORTUNITY",
            "title": "Revenue-leading menu item",
            "evidence": f"{leader['item']} generated ₹{leader['Revenue']:,.2f} in recorded revenue.",
            "action": "Review availability, consistency and customer feedback for this item before making menu changes.",
            "limitation": "Revenue leadership does not necessarily mean highest gross profit."
        })
        top3_share = products.head(3)["Revenue"].sum() / products["Revenue"].sum() * 100 if products["Revenue"].sum() else 0
        findings.append({
            "level": "NEEDS ATTENTION" if top3_share > 60 else "OBSERVATION",
            "title": "Revenue concentration",
            "evidence": f"The top three menu items account for {top3_share:.1f}% of recorded menu revenue.",
            "action": "Review whether the business is comfortable relying on this share of revenue from a small number of items.",
            "limitation": "Concentration is not automatically harmful; customer demand and menu strategy matter."
        })
    if not daily.empty:
        best = daily.loc[daily["Revenue"].idxmax()]
        findings.append({
            "level": "SALES PATTERN",
            "title": "Strongest recorded sales day",
            "evidence": f"{best['Date']} recorded the highest daily revenue at ₹{best['Revenue']:,.2f}.",
            "action": "Check staffing, stock availability and promotions around stronger trading days.",
            "limitation": "A single strongest day does not establish a recurring pattern or its cause."
        })
    if profit["available"] and not profit["products"].empty:
        gp = profit["products"].iloc[0]
        findings.append({
            "level": "PROFITABILITY OPPORTUNITY",
            "title": "Highest gross profit contribution",
            "evidence": f"{gp['item']} generated ₹{gp['Gross_Profit']:,.2f} gross profit using supplied ingredient costs.",
            "action": "Review whether its availability and quality can be maintained consistently.",
            "limitation": "This excludes operating expenses such as rent, salaries, utilities and taxes."
        })
        margin = profit["products"].dropna(subset=["Profit_Margin_%"])
        if not margin.empty:
            best_margin = margin.sort_values("Profit_Margin_%", ascending=False).iloc[0]
            findings.append({
                "level": "HIGH-MARGIN OPPORTUNITY",
                "title": "Highest gross profit margin",
                "evidence": f"{best_margin['item']} has a gross profit margin of {best_margin['Profit_Margin_%']:.2f}%.",
                "action": "Review whether this item could receive greater menu visibility while monitoring sales volume and costs.",
                "limitation": "A high margin percentage does not necessarily mean the highest total gross profit."
            })
    return findings

def run_simulator(current_revenue, current_units, price_pct, volume_pct, cost_pct, unit_cost):
    new_units = current_units * (1 + volume_pct / 100)
    current_unit_price = current_revenue / current_units if current_units else 0
    new_unit_price = current_unit_price * (1 + price_pct / 100)
    new_revenue = new_units * new_unit_price
    result = {
        "units": new_units,
        "revenue": new_revenue,
        "revenue_change": ((new_revenue/current_revenue)-1)*100 if current_revenue else 0,
        "gross_profit": None,
        "assumptions": "Assumes unit volume changes by the selected percentage and the average selling price changes by the selected percentage. It does not model customer reactions or capacity constraints."
    }
    if unit_cost is not None:
        new_unit_cost = unit_cost * (1 + cost_pct / 100)
        result["gross_profit"] = new_revenue - new_units * new_unit_cost
        result["assumptions"] += " Gross profit estimate deducts only the estimated ingredient cost; other operating expenses are excluded."
    return result
