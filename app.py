

import time

import streamlit as st
import pandas as pd
import plotly.express as px
from google import genai

st.set_page_config(
    page_title="VENTUREMIND",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>

/* Theme-aware dashboard background */
.stApp {
    background-color: var(--background-color);
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: var(--secondary-background-color);
    padding: 18px;
    border: 1px solid var(--border-color, rgba(128,128,128,0.25));
    border-radius: 12px;
    transition: all 0.2s ease;
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: var(--text-color);
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: var(--text-color);
}

/* Headings */
h1, h2, h3 {
    color: var(--text-color);
}

</style>
""", unsafe_allow_html=True)

st.title("VENTUREMIND")
st.caption("Your business data. Your next big decision.")
st.divider()

st.sidebar.header("Business dashboard")

uploaded_file = st.sidebar.file_uploader(
    "Upload restaurant sales data",
    type=["csv", "xlsx"]
)
cost_file = st.sidebar.file_uploader(
    "Upload restaurant cost data",
    type=["csv"],
    key="cost_file"
)
st.sidebar.info("Upload a sales file to begin your analysis.")

# SESSION STATE INITIALISATION
if "sales_file_name" not in st.session_state:
    st.session_state.sales_file_name = None

if "cost_file_name" not in st.session_state:
    st.session_state.cost_file_name = None


# DETECT FILE CHANGES
current_sales_file = uploaded_file.name if uploaded_file else None
current_cost_file = cost_file.name if cost_file else None

if st.session_state.sales_file_name != current_sales_file:
    st.session_state.sales_file_name = current_sales_file
    st.session_state.ai_messages = []

if st.session_state.cost_file_name != current_cost_file:
    st.session_state.cost_file_name = current_cost_file
    st.session_state.ai_messages = []


if uploaded_file is None:
    st.subheader("Welcome to your business intelligence dashboard")
    st.write(
        "Upload a CSV or Excel sales report to discover "
        "what's happening in your restaurant."
    )
    st.info(
        "Avoid uploading sensitive customer information. "
        "When you use AI analysis, relevant business data is "
        "sent to Google's Gemini API for processing."
    )

    st.subheader("What VENTUREMIND can analyse")



# VENTUREMIND APP NAVIGATION

if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"

pages = [
    "Home",
    "Overview",
    "Menu Intelligence",
    "Profitability",
    "Decision Centre",
    "Decision Simulator",
    "AI Analyst"
]

st.markdown("""
<style>
div.stButton > button {
    border-radius: 10px;
    min-height: 48px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR NAVIGATION

st.sidebar.title("VENTUREMIND")
st.sidebar.caption("Business Intelligence")

for page in pages:
    if st.sidebar.button(
        page,
        use_container_width=True,
        type="primary" if st.session_state.active_page == page else "secondary"
    ):
        st.session_state.active_page = page
        st.rerun()

st.sidebar.divider()

# HOME SCREEN

if st.session_state.active_page == "Home":

    st.title("Your business command centre")
    st.caption("Choose an intelligence tool to get started.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📊 Business Overview")
        st.caption("Revenue, orders and sales trends.")
        if st.button("Open Overview", key="home_overview", use_container_width=True):
            st.session_state.active_page = "Overview"
            st.rerun()

    with col2:
        st.subheader("🍽️ Menu Intelligence")
        st.caption("Understand your menu performance.")
        if st.button("Open Menu Intelligence", key="home_menu", use_container_width=True):
            st.session_state.active_page = "Menu Intelligence"
            st.rerun()

    with col3:
        st.subheader("💰 Profitability")
        st.caption("Explore costs, gross profit and margins.")
        if st.button("Open Profitability", key="home_profit", use_container_width=True):
            st.session_state.active_page = "Profitability"
            st.rerun()

    col4, col5, col6 = st.columns(3)

    with col4:
        st.subheader("🧠 Decision Centre")
        st.caption("Discover business priorities.")
        if st.button("Open Decision Centre", key="home_decision", use_container_width=True):
            st.session_state.active_page = "Decision Centre"
            st.rerun()

    with col5:
        st.subheader("🎛️ Decision Simulator")
        st.caption("Explore hypothetical scenarios.")
        if st.button("Open Simulator", key="home_simulator", use_container_width=True):
            st.session_state.active_page = "Decision Simulator"
            st.rerun()

    with col6:
        st.subheader("✨ AI Business Analyst")
        st.caption("Ask questions about your business.")
        if st.button("Open AI Analyst", key="home_ai", use_container_width=True):
            st.session_state.active_page = "AI Analyst"
            st.rerun()



        
        



try:
    # LOAD DATA
      
    if uploaded_file is None:
        st.info("Please upload a sales data file to begin.")
        st.stop()

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)




    required = [
        "order_date",
        "order_id",
        "item",
        "quantity",
        "unit_price"
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        st.error("Missing columns: " + ", ".join(missing))
        st.write("Required columns:", ", ".join(required))
        st.stop()

   
    # DATA QUALITY & VALIDATION ENGINE

    st.divider()
    st.header("Data Quality Report")

    original_df = df.copy()
    total_rows = len(original_df)

    # Check missing values
    missing_values = original_df[required].isna().sum().sum()

    # Check invalid dates
    parsed_dates = pd.to_datetime(
        original_df["order_date"],
        errors="coerce"
    )
    invalid_dates = parsed_dates.isna().sum()

    # Check invalid quantities and prices
    numeric_quantity = pd.to_numeric(
        original_df["quantity"],
        errors="coerce"
    )
    numeric_price = pd.to_numeric(
        original_df["unit_price"],
        errors="coerce"
    )

    invalid_quantities = (
        numeric_quantity.isna() |
        (numeric_quantity <= 0)
    ).sum()

    invalid_prices = (
        numeric_price.isna() |
        (numeric_price < 0)
    ).sum()

    # Check duplicate records
    duplicate_records = original_df.duplicated().sum()

    # Clean data
    df["order_date"] = parsed_dates
    df["quantity"] = numeric_quantity
    df["unit_price"] = numeric_price

    df = df.dropna(subset=required)

    df = df[
        (df["quantity"] > 0) &
        (df["unit_price"] >= 0)
    ]

    df = df.drop_duplicates()

    # Calculate revenue
    df["revenue"] = df["quantity"] * df["unit_price"]

    removed_rows = total_rows - len(df)

    # DATA QUALITY SCORE
    if total_rows > 0:
        quality_score = (len(df) / total_rows) * 100
    else:
        quality_score = 0

    # QUALITY STATUS
    if quality_score >= 95:
        quality_status = "Excellent"
        status_color = "success"
    elif quality_score >= 80:
        quality_status = "Needs Attention"
        status_color = "warning"
    else:
        quality_status = "Critical"
        status_color = "error"

    # DISPLAY QUALITY SCORE
    st.subheader("Overall Data Quality")

    score_col1, score_col2 = st.columns([2, 1])

    with score_col1:
        st.metric(
            "Data Quality Score",
            f"{quality_score:.1f}%"
        )

        st.progress(quality_score / 100)

    with score_col2:
        st.metric("Quality Status", quality_status)

    # DISPLAY ROW SUMMARY
    st.subheader("Record Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Uploaded Rows", total_rows)
    col2.metric("Valid Rows", len(df))
    col3.metric("Removed Rows", removed_rows)

    # VALIDATION FINDINGS
    st.subheader("Validation Findings")

    findings = [
        ("Missing values", missing_values),
        ("Invalid dates", invalid_dates),
        ("Invalid quantities", invalid_quantities),
        ("Invalid prices", invalid_prices),
        ("Duplicate records", duplicate_records)
    ]

    for issue, count in findings:
        if count == 0:
            st.success(f"{issue}: None found")
        else:
            st.warning(f"{issue}: {count} found")

    # BUSINESS-FRIENDLY SUMMARY
    st.subheader("Data Quality Summary")

    if removed_rows == 0:
        st.success(
            "All uploaded records were retained. "
            "No rows needed to be removed during cleaning."
        )
    else:
        st.info(
            f"VENTUREMIND retained {len(df)} of {total_rows} "
            f"uploaded records. {removed_rows} records were "
            "removed during cleaning. All subsequent analysis "
            "uses the retained records."
        )

    if df.empty:
        st.error("No valid sales records remain after cleaning.")
        st.stop()

    # PROFITABILITY ANALYSIS

    costs = None

    if cost_file is not None:
        costs = pd.read_csv(cost_file)

        required_cost_columns = ["item", "unit_cost"]

        missing_cost_columns = [
            col for col in required_cost_columns
            if col not in costs.columns
        ]

        if missing_cost_columns:
            st.error(
                "Cost file is missing columns: "
                + ", ".join(missing_cost_columns)
            )
            st.stop()

        costs["unit_cost"] = pd.to_numeric(
            costs["unit_cost"],
            errors="coerce"
        )

        costs = costs.dropna(subset=["item", "unit_cost"])
        costs = costs[costs["unit_cost"] >= 0]

        costs = costs.groupby(
            "item", as_index=False
        )["unit_cost"].mean()

        df = df.merge(costs, on="item", how="left")

        df["total_cost"] = df["quantity"] * df["unit_cost"]
        df["gross_profit"] = df["revenue"] - df["total_cost"]


    
    if df.empty:
        st.error("No valid sales records found.")
        st.stop()


if st.session_state.active_page == "Overview":

    # BUSINESS METRICS
        revenue = df["revenue"].sum()
        orders = df["order_id"].nunique()
        items = df["quantity"].sum()
        average = revenue / orders if orders else 0

        st.subheader("Your business at a glance")

        a, b, c, d = st.columns(4)

        a.metric("Total revenue", f"₹{revenue:,.2f}")
        b.metric("Total orders", f"{orders:,}")
        c.metric("Items sold", f"{items:,.0f}")
        d.metric("Average order value", f"₹{average:,.2f}")
        
        # REVENUE OVER TIME
        st.divider()
        st.subheader("Revenue over time")
    
        daily = (
            df.groupby(df["order_date"].dt.date)["revenue"]
            .sum()
            .reset_index()
        )
    
        daily.columns = ["Date", "Revenue"]
    
        fig = px.line(
            daily,
            x="Date",
            y="Revenue",
            markers=True
        )
    
        fig.update_layout(template="plotly_white")
    
        st.plotly_chart(fig, use_container_width=True)

   
    # MENU PERFORMANCE INTELLIGENCE

    st.divider()
    st.header("Menu Performance Intelligence")

    products = (
        df.groupby("item")
        .agg(
            Revenue=("revenue", "sum"),
            Quantity_Sold=("quantity", "sum"),
            Order_Count=("order_id", "nunique")
        )
        .sort_values("Revenue", ascending=False)
        .reset_index()
    )

    # KEY MENU INSIGHTS

    best_selling = products.sort_values(
        "Quantity_Sold", ascending=False
    ).iloc[0]

    revenue_leader = products.iloc[0]

    lowest_selling = products.sort_values(
        "Quantity_Sold", ascending=True
    ).iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Best-selling item",
        best_selling["item"],
        f'{best_selling["Quantity_Sold"]:.0f} units sold'
    )

    col2.metric(
        "Revenue leader",
        revenue_leader["item"],
        f'₹{revenue_leader["Revenue"]:,.2f}'
    )

    col3.metric(
        "Lowest-selling item",
        lowest_selling["item"],
        f'{lowest_selling["Quantity_Sold"]:.0f} units sold'
    )

    # TOP 10 REVENUE CHART

    st.subheader("Top 10 items by revenue")

    fig2 = px.bar(
        products.head(10),
        x="item",
        y="Revenue",
        color="Revenue",
        title="Menu revenue performance"
    )

    fig2.update_layout(template="plotly_white")

    st.plotly_chart(fig2, use_container_width=True)

    # MENU PERFORMANCE TABLE

    st.subheader("Detailed menu performance")

    st.dataframe(
        products,
        use_container_width=True
    )

    # MENU PERFORMANCE INSIGHTS

    st.subheader("Automatic Menu Insights")

    average_quantity = products["Quantity_Sold"].mean()
    average_revenue = products["Revenue"].mean()

    low_selling_items = products[
        products["Quantity_Sold"] < average_quantity * 0.5
    ]

    high_revenue_low_volume = products[
        (products["Revenue"] > average_revenue) &
        (products["Quantity_Sold"] < average_quantity)
    ]

    if not low_selling_items.empty:
        st.warning(
            "Items with comparatively low sales volume: "
            + ", ".join(low_selling_items["item"].astype(str).tolist())
        )
    else:
        st.success("No menu items have particularly low sales volume.")

    if not high_revenue_low_volume.empty:
        st.info(
            "High-revenue items with below-average sales volume: "
            + ", ".join(
                high_revenue_low_volume["item"].astype(str).tolist()
            )
        )
    else:
        st.info("No high-revenue, below-average-volume items identified.")

    st.caption(
        "These insights are based on the uploaded sales data. "
        "Low sales do not necessarily mean an item is unprofitable."
    )

    # PROFITABILITY VARIABLES

    profit_products = None
    total_revenue = 0
    total_cost = 0
    total_profit = 0
    profit_margin = 0

    
    # PROFITABILITY DASHBOARD

    if cost_file is not None:

        st.divider()
        st.header("Profitability Analysis")

        analysed_df = df.dropna(subset=["unit_cost"]).copy()

        if analysed_df.empty:
            st.warning(
                "No matching menu items were found in the cost file."
            )

        else:
            total_revenue = analysed_df["revenue"].sum()
            total_cost = analysed_df["total_cost"].sum()
            total_profit = analysed_df["gross_profit"].sum()

            profit_margin = (
                total_profit / total_revenue * 100
                if total_revenue else 0
            )

            p1, p2, p3, p4 = st.columns(4)

            p1.markdown(
                f"""
                <div style="background:#1E3A5F;color:white;padding:18px;border-radius:12px;">
                    <small>Matched Revenue</small>
                    <h3 style="color:white;">₹{total_revenue:,.2f}</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

            p2.markdown(
                f"""
                <div style="background:#593B24;color:white;padding:18px;border-radius:12px;">
                    <small>Ingredient Cost</small>
                    <h3 style="color:white;">₹{total_cost:,.2f}</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

            p3.markdown(
                f"""
                <div style="background:#174D38;color:white;padding:18px;border-radius:12px;">
                    <small>Gross Profit</small>
                    <h3 style="color:white;">₹{total_profit:,.2f}</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

            p4.markdown(
                f"""
                <div style="background:#403267;color:white;padding:18px;border-radius:12px;">
                    <small>Gross Margin</small>
                    <h3 style="color:white;">{profit_margin:.1f}%</h3>
                </div>
                """,
                unsafe_allow_html=True
            )
            profit_products = (
                analysed_df.groupby("item")
                .agg(
                    Revenue=("revenue", "sum"),
                    Ingredient_Cost=("total_cost", "sum"),
                    Gross_Profit=("gross_profit", "sum"),
                    Quantity_Sold=("quantity", "sum")
                )
                .reset_index()
            )

            profit_products["Profit_Margin_%"] = (
                profit_products["Gross_Profit"]
                / profit_products["Revenue"].replace(0, float("nan"))
                * 100
            )

            profit_products = profit_products.sort_values(
                "Gross_Profit",
                ascending=False
            )

            st.subheader("Profitability by menu item")

            st.dataframe(
                profit_products,
                use_container_width=True
            )
            st.subheader("Gross Profit by Menu Item")

            profit_chart = px.bar(
                profit_products.sort_values(
                    "Gross_Profit",
                    ascending=True
                ),
                x="Gross_Profit",
                y="item",
                orientation="h",
                title="Which menu items generate the most profit?",
                labels={
                    "Gross_Profit": "Gross Profit (₹)",
                    "item": "Menu Item"
                },
                text_auto=".2s"
            )

            profit_chart.update_layout(
                template="plotly_dark" if st.get_option(
                    "theme.base"
                ) == "dark" else "plotly_white",
                showlegend=False,
                yaxis_title="",
                xaxis_title="Gross Profit (₹)"
            )

            st.plotly_chart(
                profit_chart,
                use_container_width=True
            )
            most_profitable = profit_products.iloc[0]

            st.success(
                f"Highest gross profit: {most_profitable['item']} "
                f"with ₹{most_profitable['Gross_Profit']:,.2f}."
            )

            st.info(
                "Gross profit here deducts the supplied ingredient costs only. "
                "It does not include rent, salaries, utilities, taxes, "
                "delivery fees or other operating expenses."
            )

  
    # SALES PERIOD COMPARISON

    st.divider()
    st.header("Sales Period Comparison")
    st.caption(
        "Compare business performance across two selected periods."
    )

    comparison_df = df.copy()

    comparison_df["order_date"] = pd.to_datetime(
        comparison_df["order_date"]
    )

    available_dates = sorted(
        comparison_df["order_date"].dt.date.unique()
    )

    if len(available_dates) >= 2:

        mid = len(available_dates) // 2

        period1_dates = available_dates[:mid]
        period2_dates = available_dates[mid:]

        period1 = comparison_df[
            comparison_df["order_date"].dt.date.isin(period1_dates)
        ]

        period2 = comparison_df[
            comparison_df["order_date"].dt.date.isin(period2_dates)
        ]

        def calculate_period_metrics(data):
            total_revenue = data["revenue"].sum()
            total_orders = data["order_id"].nunique()

            avg_order_value = (
                total_revenue / total_orders
                if total_orders else 0
            )

            return total_revenue, total_orders, avg_order_value

        revenue1, orders1, average1 = calculate_period_metrics(period1)
        revenue2, orders2, average2 = calculate_period_metrics(period2)

        def percentage_change(old, new):
            if old == 0:
                return None
            return ((new - old) / old) * 100

        revenue_change = percentage_change(revenue1, revenue2)
        orders_change = percentage_change(orders1, orders2)
        average_change = percentage_change(average1, average2)

        st.write(
            f"Comparing {period1_dates[0]} to {period1_dates[-1]} "
            f"against {period2_dates[0]} to {period2_dates[-1]}."
        )

        # FAIR COMPARISON USING DAILY AVERAGES

        days1 = len(period1_dates)
        days2 = len(period2_dates)

        avg_daily_revenue1 = revenue1 / days1
        avg_daily_revenue2 = revenue2 / days2

        avg_daily_orders1 = orders1 / days1
        avg_daily_orders2 = orders2 / days2

        daily_revenue_change = percentage_change(
            avg_daily_revenue1, avg_daily_revenue2
        )

        daily_orders_change = percentage_change(
            avg_daily_orders1, avg_daily_orders2
        )

        def display_change(value):
            if value is None:
                return None
            return f"{value:+.1f}%"

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Average Daily Revenue",
            f"₹{avg_daily_revenue2:,.2f}",
            delta=display_change(daily_revenue_change)
        )

        c2.metric(
            "Average Daily Orders",
            f"{avg_daily_orders2:.1f}",
            delta=display_change(daily_orders_change)
        )

        c3.metric(
            "Average Order Value",
            f"₹{average2:,.2f}",
            delta=display_change(average_change)
        )

        st.caption(
            f"Daily averages compare {days1} earlier days "
            f"with {days2} recent days."
        )

        st.caption(
            f"Total revenue: ₹{revenue1:,.2f} → ₹{revenue2:,.2f} "
            f"({display_change(revenue_change) or 'No baseline'})"
        )

        # MENU ITEM COMPARISON

        st.subheader("Menu item performance comparison")

        menu1 = period1.groupby("item")["revenue"].sum()
        menu2 = period2.groupby("item")["revenue"].sum()

        menu_comparison = pd.concat(
            [menu1, menu2],
            axis=1,
            keys=["Previous Revenue", "Recent Revenue"]
        ).fillna(0)

        menu_comparison["Revenue Change"] = (
            menu_comparison["Recent Revenue"]
            - menu_comparison["Previous Revenue"]
        )

        menu_comparison["Change %"] = (
            menu_comparison["Revenue Change"]
            / menu_comparison["Previous Revenue"].replace(0, float("nan"))
        ) * 100

        menu_comparison = menu_comparison.sort_values(
            "Revenue Change",
            ascending=False
        )

        st.dataframe(
            menu_comparison,
            use_container_width=True
        )

        # AUTOMATIC COMPARISON INSIGHTS

        st.divider()
        st.subheader("Automatic Comparison Insights")

        if daily_revenue_change is not None:

            if daily_revenue_change > 0:
                st.success(
                    f"Average daily revenue increased by "
                    f"{daily_revenue_change:.1f}%."
                )
            elif daily_revenue_change < 0:
                st.warning(
                    f"Average daily revenue decreased by "
                    f"{abs(daily_revenue_change):.1f}%."
                )
            else:
                st.info("Average daily revenue remained unchanged.")

        if daily_orders_change is not None:

            if daily_orders_change > 0:
                st.write(
                    f"**Average daily orders increased by "
                    f"{daily_orders_change:.1f}%.**"
                )
            elif daily_orders_change < 0:
                st.write(
                    f"**Average daily orders decreased by "
                    f"{abs(daily_orders_change):.1f}%.**"
                )

        if average_change is not None:

            if average_change > 0:
                st.write(
                    f"**Average order value increased by "
                    f"{average_change:.1f}%.**"
                )
            elif average_change < 0:
                st.write(
                    f"**Average order value decreased by "
                    f"{abs(average_change):.1f}%.**"
                )

        if (
            daily_revenue_change is not None
            and daily_orders_change is not None
            and average_change is not None
        ):

            if (
                daily_revenue_change > 0
                and daily_orders_change > 0
                and average_change < 0
            ):
                st.info(
                    "Average daily revenue and order volume increased, "
                    "while average spending per order decreased."
                )

            elif daily_revenue_change < 0 and daily_orders_change < 0:
                st.warning(
                    "Average daily revenue and order volume both declined. "
                    "Review sales activity and customer demand."
                )

        if not menu_comparison.empty:

            best_item = menu_comparison.iloc[0]
            worst_item = menu_comparison.iloc[-1]

            st.write(
                f"**Largest positive menu revenue change:** "
                f"{best_item.name} "
                f"(₹{best_item['Revenue Change']:,.2f})."
            )

            st.write(
                f"**Largest negative menu revenue change:** "
                f"{worst_item.name} "
                f"(₹{worst_item['Revenue Change']:,.2f})."
            )

        st.caption(
            "These insights describe observed changes. They do not "
            "establish what caused those changes."
        )

    else:
        st.info(
            "Upload sales data covering at least two different dates "
            "to compare business periods."
        )

    # VENTUREMIND SALES TREND INTELLIGENCE

    st.divider()
    st.header("Sales Trend Intelligence")

    st.caption(
        "Understand daily sales patterns, identify strong days "
        "and monitor unusual revenue fluctuations."
    )

    # DAILY REVENUE ANALYSIS

    daily_sales = (
        df.groupby(df["order_date"].dt.date)["revenue"]
        .sum()
        .reset_index()
    )

    daily_sales.columns = ["Date", "Revenue"]
    daily_sales = daily_sales.sort_values("Date")

    if len(daily_sales) >= 2:

        # BEST AND WORST SALES DAYS

        best_day = daily_sales.loc[
            daily_sales["Revenue"].idxmax()
        ]

        worst_day = daily_sales.loc[
            daily_sales["Revenue"].idxmin()
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "Best Sales Day",
            str(best_day["Date"]),
            f'₹{best_day["Revenue"]:,.2f}'
        )

        col2.metric(
            "Lowest Sales Day",
            str(worst_day["Date"]),
            f'₹{worst_day["Revenue"]:,.2f}'
        )

        # WEEKDAY VS WEEKEND

        daily_sales["Day"] = pd.to_datetime(
            daily_sales["Date"]
        ).dt.day_name()

        daily_sales["Day Type"] = daily_sales["Day"].apply(
            lambda day: "Weekend"
            if day in ["Saturday", "Sunday"]
            else "Weekday"
        )

        day_comparison = (
            daily_sales.groupby("Day Type")["Revenue"]
            .mean()
        )

        st.subheader("Weekday vs Weekend Performance")

        if "Weekday" in day_comparison.index:
            weekday_avg = day_comparison["Weekday"]
        else:
            weekday_avg = None

        if "Weekend" in day_comparison.index:
            weekend_avg = day_comparison["Weekend"]
        else:
            weekend_avg = None

        col1, col2 = st.columns(2)

        col1.metric(
            "Average Weekday Revenue",
            f"₹{weekday_avg:,.2f}"
            if weekday_avg is not None else "No data"
        )

        col2.metric(
            "Average Weekend Revenue",
            f"₹{weekend_avg:,.2f}"
            if weekend_avg is not None else "No data"
        )

        if weekday_avg is not None and weekend_avg is not None:

            if weekend_avg > weekday_avg:
                st.info(
                    "Recorded weekend sales days have higher "
                    "average revenue than recorded weekdays."
                )

            elif weekday_avg > weekend_avg:
                st.info(
                    "Recorded weekdays have higher average revenue "
                    "than recorded weekend days."
                )

            else:
                st.info(
                    "Average weekday and weekend revenue are equal."
                )

        # REVENUE TREND CHART

        st.subheader("Daily Revenue Trend")

        trend_chart = px.line(
            daily_sales,
            x="Date",
            y="Revenue",
            markers=True,
            title="Daily Revenue Over Time"
        )

        trend_chart.update_layout(template="plotly_white")

        st.plotly_chart(
            trend_chart,
            use_container_width=True
        )

        # REVENUE TREND DIRECTION

        st.subheader("Revenue Trend Analysis")

        mid_point = len(daily_sales) // 2

        earlier_avg = daily_sales.iloc[
            :mid_point
        ]["Revenue"].mean()

        recent_avg = daily_sales.iloc[
            mid_point:
        ]["Revenue"].mean()

        if earlier_avg > 0:

            trend_change = (
                (recent_avg - earlier_avg) / earlier_avg
            ) * 100

            if trend_change > 0:
                st.success(
                    f"Average daily revenue increased by "
                    f"{trend_change:.1f}% between the earlier "
                    "and recent portions of the dataset."
                )

            elif trend_change < 0:
                st.warning(
                    f"Average daily revenue decreased by "
                    f"{abs(trend_change):.1f}% between the earlier "
                    "and recent portions of the dataset."
                )

            else:
                st.info(
                    "Average daily revenue remained unchanged "
                    "between the two portions."
                )

        else:
            st.info(
                "A percentage trend comparison is unavailable "
                "because earlier average revenue is zero."
            )

        # UNUSUAL REVENUE FLUCTUATIONS

        st.subheader("Unusual Revenue Fluctuations")

        average_revenue = daily_sales["Revenue"].mean()
        revenue_std = daily_sales["Revenue"].std()

        if len(daily_sales) >= 5 and pd.notna(revenue_std) and revenue_std > 0:

            upper_limit = average_revenue + (2 * revenue_std)
            lower_limit = max(
                0,
                average_revenue - (2 * revenue_std)
            )

            unusual_days = daily_sales[
                (daily_sales["Revenue"] > upper_limit) |
                (daily_sales["Revenue"] < lower_limit)
            ]

            if not unusual_days.empty:

                for _, day in unusual_days.iterrows():

                    if day["Revenue"] > upper_limit:
                        st.warning(
                            f"Unusually high revenue on {day['Date']}: "
                            f"₹{day['Revenue']:,.2f}"
                        )

                    else:
                        st.warning(
                            f"Unusually low revenue on {day['Date']}: "
                            f"₹{day['Revenue']:,.2f}"
                        )

            else:
                st.success(
                    "No unusually high or low revenue days "
                    "were detected."
                )

        else:
            st.info(
                "At least five recorded sales days with measurable "
                "variation are needed to detect unusual fluctuations."
            )

        # DAILY SALES TABLE

        st.subheader("Daily Sales Breakdown")

        st.dataframe(
            daily_sales,
            use_container_width=True
        )

        st.caption(
            "Weekday and weekend averages use dates with recorded sales. "
            "Unusual fluctuations are statistical indicators, not proof "
            "of errors or business problems."
        )

    else:
        st.info(
            "At least two different sales dates are needed "
            "for Sales Trend Intelligence."
        )

    # VENTUREMIND DECISION ENGINE

    st.divider()
    st.header("VENTUREMIND Decision Engine")
    st.caption(
        "Prioritised business findings, supporting evidence "
        "and recommended next actions."
    )

    findings = []

    if revenue > 0:

        # FINDING 1: REVENUE LEADER
        top_item = products.iloc[0]
        top_share = top_item["Revenue"] / revenue * 100

        findings.append({
            "priority": 2,
            "level": "OPPORTUNITY",
            "title": "Your revenue leader",
            "evidence": (
                f"{top_item['item']} generated "
                f"₹{top_item['Revenue']:,.2f}, "
                f"representing {top_share:.1f}% of revenue."
            ),
            "action": (
                "Review whether this item could be featured "
                "more prominently on your menu."
            ),
            "limitation": (
                "High revenue does not automatically mean "
                "high profitability."
            )
        })

        # FINDING 2: REVENUE CONCENTRATION
        top_three_share = (
            products.head(3)["Revenue"].sum() / revenue
        ) * 100

        if top_three_share > 60:
            findings.append({
                "priority": 1,
                "level": "NEEDS ATTENTION",
                "title": "Revenue concentration",
                "evidence": (
                    f"Your top three menu items account for "
                    f"{top_three_share:.1f}% of total revenue."
                ),
                "action": (
                    "Review the performance of other menu items "
                    "and investigate opportunities to diversify sales."
                ),
                "limitation": (
                    "This does not prove that your other items "
                    "are underperforming."
                )
            })

        else:
            findings.append({
                "priority": 3,
                "level": "OBSERVATION",
                "title": "Revenue distribution",
                "evidence": (
                    f"Your top three menu items account for "
                    f"{top_three_share:.1f}% of total revenue."
                ),
                "action": (
                    "Continue monitoring individual menu item "
                    "performance."
                ),
                "limitation": (
                    "Revenue distribution alone does not establish "
                    "whether the menu is profitable."
                )
            })

        # FINDING 3: STRONGEST SALES DAY
        best_day = daily.loc[daily["Revenue"].idxmax()]
        average_daily_revenue = daily["Revenue"].mean()

        findings.append({
            "priority": 2,
            "level": "OPPORTUNITY",
            "title": "Your strongest sales day",
            "evidence": (
                f"{best_day['Date']} recorded "
                f"₹{best_day['Revenue']:,.2f} in revenue. "
                f"Your average recorded daily revenue was "
                f"₹{average_daily_revenue:,.2f}."
            ),
            "action": (
                "Investigate what happened on this day, "
                "including promotions, events or customer demand."
            ),
            "limitation": (
                "The sales data does not identify what caused "
                "the higher revenue."
            )
        })

        # FINDING 4: PROFITABILITY
        if profit_products is not None and not profit_products.empty:

            best_profit_item = profit_products.sort_values(
                "Gross_Profit", ascending=False
            ).iloc[0]

            findings.append({
                "priority": 1,
                "level": "PROFITABILITY INSIGHT",
                "title": "Highest gross profit item",
                "evidence": (
                    f"{best_profit_item['item']} generated "
                    f"₹{best_profit_item['Gross_Profit']:,.2f} "
                    f"in gross profit."
                ),
                "action": (
                    "Review this item's ingredient costs, "
                    "sales volume and menu positioning."
                ),
                "limitation": (
                    "Gross profit deducts supplied ingredient costs "
                    "only, not all operating expenses."
                )
            })

            # FINDING 5: HIGHEST PROFIT MARGIN
            margin_data = profit_products.dropna(
                subset=["Profit_Margin_%"]
            )

            if not margin_data.empty:

                best_margin_item = margin_data.sort_values(
                    "Profit_Margin_%", ascending=False
                ).iloc[0]

                findings.append({
                    "priority": 1,
                    "level": "HIGH-MARGIN OPPORTUNITY",
                    "title": "Highest gross profit margin",
                    "evidence": (
                        f"{best_margin_item['item']} has a gross "
                        f"profit margin of "
                        f"{best_margin_item['Profit_Margin_%']:.2f}%."
                    ),
                    "action": (
                        "Review whether this item could receive "
                        "greater menu visibility while monitoring "
                        "its sales volume and ingredient costs."
                    ),
                    "limitation": (
                        "A high gross profit margin does not "
                        "necessarily mean the item generates "
                        "the highest total gross profit."
                    )
                })

    # DISPLAY PRIORITISED FINDINGS

    findings = sorted(
        findings,
        key=lambda x: x["priority"]
    )

    st.subheader("Your priority findings")

    if revenue <= 0:
        st.warning(
            "Revenue is zero. The Decision Engine cannot "
            "generate meaningful revenue-based findings."
        )

    for number, finding in enumerate(findings, start=1):

        st.markdown(f"### {number}. {finding['title']}")
        st.caption(finding["level"])

        st.markdown("**Supporting evidence**")
        st.write(finding["evidence"])

        st.markdown("**Recommended next action**")
        st.write(finding["action"])

        st.caption(
            "Data limitation: " + finding["limitation"]
        )

        st.divider()

    st.info(
        "VENTUREMIND separates measured business facts from "
        "suggested actions. Recommendations are not guarantees "
        "of increased revenue or profit."
    )


    # AI BUSINESS ANALYST
    st.divider()
    st.header("Ask VENTUREMIND")
    st.caption("Your AI-powered restaurant business analyst.")

    st.write(
        "Ask questions about your sales, menu performance "
        "and business trends."
    )
    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = []
     
    # DISPLAY CHAT HISTORY
    for message in st.session_state.ai_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask something about your restaurant..."
    )

    if question:
        st.session_state.ai_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Analysing your business..."):

                answer = None

                # BUILD BUSINESS CONTEXT
                business_context = f"""
                You are VENTUREMIND, an expert restaurant
                business analyst.

                Analyse ONLY the supplied business data.
                Never invent numbers or claim causation
                without evidence.
                Clearly distinguish facts from suggestions.
                If information is missing, say so.
                Do not claim to know profit because costs
                have not been supplied.

                BUSINESS METRICS:
                Total revenue: ₹{revenue:,.2f}
                Total orders: {orders}
                Items sold: {items}
                Average order value: ₹{average:,.2f}

                MENU PERFORMANCE:
                {products.to_string(index=False)}

                DAILY REVENUE:
                {daily.to_string(index=False)}

                Answer the owner's question clearly.
                Give practical, evidence-based suggestions.
                """
                if profit_products is not None:
                    business_context += f"""

                    PROFITABILITY DATA:
                    {profit_products.to_string(index=False)}

                    Total matched revenue: ₹{total_revenue:,.2f}
                    Total ingredient cost: ₹{total_cost:,.2f}
                    Total gross profit: ₹{total_profit:,.2f}
                    Gross profit margin: {profit_margin:.1f}%

                    Remember: these figures deduct ingredient costs only,
                    not all restaurant operating expenses.
                    """
                recent_history = st.session_state.ai_messages[-9:]

                conversation = "\n".join(
                    f"{m['role']}: {m['content']}"
                    for m in recent_history
                )

                # PREVENT OLD PROFITABILITY DATA FROM BEING REUSED
                if profit_products is None:
                    business_context += """

                    IMPORTANT:
                    No cost file is currently uploaded.
                    Do not provide or repeat any profitability,
                    ingredient cost, gross profit or profit margin
                    figures from previous conversations.
                    State that cost data is unavailable.
                    """

                # RETRY TEMPORARY GEMINI ERRORS
                for attempt in range(3):
                    try:
                        api_key = st.secrets["GEMINI_API_KEY"]

                        client = genai.Client(api_key=api_key)

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=(
                                business_context
                                + "\nCONVERSATION:\n"
                                + conversation
                            )
                        )

                        answer = response.text or (
                            "I couldn't generate a response. "
                            "Please try again."
                        )

                        break
                    except Exception as e:
                        error_message = str(e)

                        if (
                            "503" in error_message
                            or "UNAVAILABLE" in error_message
                        ):
                            if attempt < 2:
                                time.sleep(2 ** attempt)
                            else:
                                answer = (
                                    "VENTUREMIND AI is temporarily "
                                    "experiencing high demand. "
                                    "Your dashboard and business "
                                    "analytics are still available. "
                                    "Please try again shortly."
                                )

                        else:
                            answer = (
                                "VENTUREMIND couldn't complete your "
                                "request. Please check the AI service "
                                "configuration and try again."
                            )
                            break

                st.markdown(answer)

            st.session_state.ai_messages.append({
                "role": "assistant",
                "content": answer
            })

    # CLEAR CONVERSATION
    if st.button("Clear conversation"):
        st.session_state.ai_messages = []
        st.rerun()

    st.success("Analysis complete. Your data has been processed.")

except Exception as e:
    st.error("VENTUREMIND encountered an error:")
    st.exception(e)
