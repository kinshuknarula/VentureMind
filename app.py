import streamlit as st
import pandas as pd
from data_engine import prepare_business_data, load_sales_file, load_cost_file
from analytics import (
    business_metrics, menu_metrics, profitability_metrics,
    daily_sales, period_comparison, trend_metrics
)
from decisions import build_findings, run_simulator
from ai_engine import answer_business_question

st.set_page_config(page_title="VENTUREMIND", page_icon="📊", layout="wide")
from pathlib import Path

logo_path = Path(__file__).parent / "venturemind_logo.png"

st.markdown("""
<style>
.vm-header {
    display: flex;
    align-items: center;
    gap: 22px;
    width: 100%;
    overflow: visible;
}
.vm-logo img {
    width: 110px;
    height: 110px;
    object-fit: contain;
}
.vm-title {
    font-size: 38px;
    font-weight: 850;
    line-height: 1.2;
    white-space: nowrap;
    overflow: visible;
}
</style>
""", unsafe_allow_html=True)

left, right = st.columns([1, 5], vertical_alignment="center")

with left:
    if logo_path.exists():
        st.image(str(logo_path), width=110)

with right:
    st.markdown(
        '<div class="vm-title">VENTUREMIND</div>',
        unsafe_allow_html=True
    )
    st.caption("Made by Kinshuk Narula | Grade 9")
st.markdown("""
<style>
:root {
    --vm-purple: #7965E8;
    --vm-navy: #17213B;
    --vm-border: rgba(130, 140, 170, 0.20);
}

.block-container {
    padding-top: 2.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
    overflow: visible;
}

.stApp {
    background: linear-gradient(
        145deg,
        rgba(121, 101, 232, 0.045),
        transparent 38%
    );
}

.vm-brand {
    font-size: 2rem;
    font-weight: 850;
    letter-spacing: -0.055em;
    color: var(--text-color);
    line-height: 1.3;
}

.vm-sub {
    font-size: 0.92rem;
    opacity: 0.65;
    margin-top: 4px;
}

[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    border: 1px solid var(--vm-border);
    border-radius: 17px;
    padding: 20px;
    transition: transform .2s ease, border-color .2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: var(--vm-purple);
}

div.stButton > button {
    border-radius: 12px;
    min-height: 46px;
    font-weight: 650;
    transition: all .2s ease;
}

div.stButton > button:hover {
    border-color: var(--vm-purple);
    color: var(--vm-purple);
}

.vm-card {
    background: var(--secondary-background-color);
    border: 1px solid var(--vm-border);
    border-radius: 18px;
    padding: 22px;
    min-height: 145px;
    transition: all .2s ease;
}

.vm-card:hover {
    border-color: var(--vm-purple);
    transform: translateY(-3px);
}

.vm-muted {
    opacity: .65;
}
/* HOME DASHBOARD UPGRADE */
.vm-hero {
    background: linear-gradient(120deg, #202B49 0%, #30265A 60%, #422C69 100%);
    border: 1px solid rgba(160, 140, 255, .25);
    border-radius: 22px;
    padding: 30px;
    margin: 10px 0 26px 0;
}
.vm-hero-kicker {
    color: #C5B9FF;
    font-size: .76rem;
    font-weight: 750;
    letter-spacing: .13em;
    text-transform: uppercase;
}
.vm-hero-title {
    color: #FFFFFF;
    font-size: 2.15rem;
    font-weight: 800;
    letter-spacing: -.055em;
    margin: 8px 0;
}
.vm-hero-description {
    color: #D2D5E8;
    font-size: .98rem;
}
.vm-panel {
    background: rgba(110, 100, 160, .09);
    border: 1px solid rgba(150, 140, 190, .20);
    border-radius: 18px;
    padding: 20px;
    min-height: 100%;
}
.vm-feature-card {
    background: var(--secondary-background-color);
    border: 1px solid var(--vm-border);
    border-radius: 17px;
    padding: 18px;
    min-height: 135px;
    transition: transform .2s ease, border-color .2s ease;
}
.vm-feature-card:hover {
    transform: translateY(-3px);
    border-color: var(--vm-purple);
}
.vm-feature-icon {
    font-size: 1.45rem;
}
.vm-feature-title {
    font-size: 1.05rem;
    font-weight: 750;
    margin-top: 9px;
}
.vm-feature-description {
    font-size: .85rem;
    opacity: .68;
    margin-top: 5px;
}
h1, h2, h3 {
    letter-spacing: -0.035em;
}

[data-testid="stPopover"] {
    z-index: 999;
}

[data-testid="stExpander"] {
    border: 1px solid var(--vm-border);
    border-radius: 14px;
}

</style>
""", unsafe_allow_html=True)


PAGES = [
    ("Home", "🏠"),
    ("Business Health Report", "📄"),
    ("Sales Analytics", "📈"),
    ("Menu Intelligence", "🍽️"),
    ("Profitability", "💰"),
    ("Decision Centre", "🧠"),
    ("Decision Simulator", "🎛️"),
    ("Data Quality", "🛡️"),
    ("AI Analyst", "✨"),
]

def init_state():
    defaults = {
        "active_page": "Home",
        "sales_bytes": None,
        "cost_bytes": None,
        "sales_name": None,
        "cost_name": None,
        "ai_messages": [],
        "last_upload_signature": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

# Header and persistent upload entry point
head_l, head_r = st.columns([5, 2])
with head_l:
    st.markdown(
    '<div class="vm-sub">Your business data. Your next big decision.</div>',
    unsafe_allow_html=True
)
with head_r:
    with st.popover("⬆️ Upload Data", use_container_width=True):
        st.markdown("**Sales data**")
        sales_upload = st.file_uploader(
            "CSV or Excel file", type=["csv", "xlsx"], key="sales_uploader"
        )
        st.markdown("**Optional ingredient-cost data**")
        cost_upload = st.file_uploader(
            "CSV file", type=["csv"], key="cost_uploader"
        )
        st.caption("Sales columns: order_date, order_id, item, quantity, unit_price. Cost columns: item, unit_cost.")
        if st.button("Apply uploaded files", type="primary", use_container_width=True):
            st.session_state.sales_bytes = sales_upload.getvalue() if sales_upload else None
            st.session_state.cost_bytes = cost_upload.getvalue() if cost_upload else None
            st.session_state.sales_name = sales_upload.name if sales_upload else None
            st.session_state.cost_name = cost_upload.name if cost_upload else None
            st.session_state.ai_messages = []
            st.rerun()

st.divider()

# Top navigation with grouped labels, all navigation actions are real.

# NAVIGATION — TWO ROWS FOR FULL LABELS

for row_start in range(0, len(PAGES), 4):
    nav_cols = st.columns(4)

    for col, (page_name, icon) in zip(
        nav_cols, PAGES[row_start:row_start + 4]
    ):
        with col:
            if st.button(
                f"{icon}  {page_name}",
                key=f"nav_{page_name}",
                use_container_width=True,
                type=(
                    "primary"
                    if st.session_state.active_page == page_name
                    else "secondary"
                )
            ):
                st.session_state.active_page = page_name
                st.rerun()

st.divider()


# Read uploaded bytes on every rerun; no file uploader object is relied on after submit.
sales_df = None
cost_df = None
prepared = None
if not st.session_state.sales_bytes:
    st.session_state.business_context = None
if st.session_state.sales_bytes:
    try:
        sales_df = load_sales_file(
            st.session_state.sales_bytes, st.session_state.sales_name or "sales.csv"
        )
        if st.session_state.cost_bytes:
            cost_df = load_cost_file(st.session_state.cost_bytes)
        prepared = prepare_business_data(sales_df, cost_df)
        st.session_state.business_context = prepared
    except Exception as exc:
        st.session_state.business_context = None
        st.error(f"Could not process the uploaded files: {exc}")

# Floating-style assistant entry point on all pages, implemented as a compact popover.
with st.popover("✨ Ask VENTUREMIND", use_container_width=False):
    st.caption("Quick question about the currently uploaded business data.")
    quick_question = st.text_input("Your question", key="quick_ai_question")
    if st.button("Ask", key="quick_ai_ask", type="primary"):
        if not quick_question.strip():
            st.warning("Enter a question first.")
        else:
            if st.session_state.get("business_context") is None:
                st.warning("Upload valid sales data first.")
            else:
                with st.spinner("Analysing your business..."):
                    response = answer_business_question(
                        quick_question, st.session_state.business_context
                    )
                st.write(response)


page = st.session_state.active_page

if prepared is None:
    st.info("Upload a sales CSV or Excel file using the button above to unlock your business workspaces.")
    st.markdown("### Your business command centre")
    st.write("VENTUREMIND turns everyday sales records into clearer business decisions.")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="vm-card"><h3>📊 Understand</h3><p>Track revenue, orders, menu performance and trends.</p></div>', unsafe_allow_html=True)
    c2.markdown('<div class="vm-card"><h3>💡 Decide</h3><p>Find meaningful opportunities with evidence and limitations.</p></div>', unsafe_allow_html=True)
    c3.markdown('<div class="vm-card"><h3>✨ Ask</h3><p>Explore your business data with an AI analyst.</p></div>', unsafe_allow_html=True)
    st.caption("Privacy: uploaded business data is processed in this app. If you use Gemini AI, relevant business summaries are sent to Google's Gemini API. Do not upload personal or sensitive customer information.")
    st.stop()

df = prepared["df"]
quality = prepared["quality"]
products = menu_metrics(df)
metrics = business_metrics(df)
profit = profitability_metrics(df, prepared["cost_available"])
daily = daily_sales(df)
comparison = period_comparison(df)
trends = trend_metrics(df, daily)



# HOME WORKSPACE
if page == "Home":

    # HERO SECTION
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · BUSINESS INTELLIGENCE</div>
        <div class="vm-hero-title">Your business, at a glance.</div>
        <div class="vm-hero-description">
            Understand performance, discover opportunities and make
            smarter decisions using your sales data.
        </div>
    </div>
    """, unsafe_allow_html=True)
        # SIMPLE MODE
    st.markdown("")

    simple_mode = st.toggle(
        "🌱 Simple Mode — Easy-to-understand business insights",
        key="simple_mode",
        help="Switch to a simpler view designed for business owners who want clear, straightforward insights."
    )

    if simple_mode:

        st.markdown("""
        <div class="vm-panel">
            <h3>Welcome to your business overview!</h3>
            <p>
                Here is a simple explanation of how your business
                is performing, without complicated analytics.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Your business in simple numbers")

        a, b, c = st.columns(3)

        with a:
            st.metric("💰 Money earned", f"₹{metrics['revenue']:,.0f}")

        with b:
            st.metric("🧾 Orders received", f"{metrics['orders']:,}")

        with c:
            st.metric("📦 Items sold", f"{metrics['items']:,.0f}")

        st.divider()

        # SIMPLE BUSINESS EXPLANATION
        st.markdown("### 💡 What does this mean?")

        st.info(
            f"Your business generated ₹{metrics['revenue']:,.0f} "
            f"in sales across {metrics['orders']:,} orders. "
            f"On average, each order was worth ₹{metrics['aov']:,.0f}."
        )

        # MENU INSIGHT
        st.markdown("### 🍽️ Your most popular product")

        if not products.empty:
            best_item = products.sort_values(
                "Quantity_Sold", ascending=False
            ).iloc[0]

            st.success(
                f"**{best_item['item']}** is your bestseller, "
                f"with {best_item['Quantity_Sold']:,.0f} units sold."
            )
        else:
            st.info("Upload sales records to discover your bestsellers.")

        # DATA HEALTH
        st.markdown("### 🛡️ Is your data reliable?")

        st.metric(
            "Data quality",
            f"{quality['score']:.1f}%",
            quality["status"]
        )

        st.progress(max(0, min(1, quality["score"] / 100)))

        st.caption(
            f"{quality['valid_rows']:,} valid records were retained "
            f"and {quality['removed_rows']:,} records were removed "
            f"during data cleaning."
        )

        # PROFITABILITY
        st.markdown("### 💰 Are you making a gross profit?")

        if profit["available"]:
            st.success(
                f"Your estimated gross profit is "
                f"₹{profit['gross_profit']:,.0f}, with a gross margin "
                f"of {profit['margin']:.1f}%."
            )
            st.caption(
                "This calculation uses supplied ingredient costs only. "
                "It does not include rent, salaries, taxes or other expenses."
            )
        else:
            st.info(
                "We need your ingredient-cost information to calculate "
                "gross profit. Your sales revenue alone cannot tell us "
                "how much money your business keeps."
            )

        st.divider()

        # SIMPLE NEXT STEPS
        st.markdown("### 🚀 What would you like to do next?")

        simple_col1, simple_col2 = st.columns(2)

        with simple_col1:
            if st.button("📊 Understand my sales", use_container_width=True):
                st.session_state.active_page = "Sales Analytics"
                st.rerun()

            if st.button("🍽️ Improve my menu", use_container_width=True):
                st.session_state.active_page = "Menu Intelligence"
                st.rerun()

        with simple_col2:
            if st.button("🧠 Get business recommendations", use_container_width=True):
                st.session_state.active_page = "Decision Centre"
                st.rerun()

            if st.button("✨ Ask the AI Analyst", use_container_width=True):
                st.session_state.active_page = "AI Analyst"
                st.rerun()

        st.caption(
            "Simple Mode uses the same verified sales data as the main "
            "VENTUREMIND dashboard. It simplifies the presentation, "
            "not the underlying calculations."
        )

        st.stop()

    # BUSINESS METRICS
    st.markdown("### Your business overview")

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric("💰 Total revenue", f"₹{metrics['revenue']:,.2f}")
    with m2:
        st.metric("🧾 Total orders", f"{metrics['orders']:,}")
    with m3:
        st.metric("📦 Items sold", f"{metrics['items']:,.0f}")
    with m4:
        st.metric("🛍️ Average order", f"₹{metrics['aov']:,.2f}")

    st.markdown("")

   
# REVENUE CHART + BUSINESS PULSE
    left, right = st.columns([1.65, 1])

    with left:
        with st.container(border=True):
            st.markdown("### 📈 Revenue performance")
            st.caption("Explore how your sales revenue changes over time.")

            if not daily.empty:
                import plotly.graph_objects as go

                fig = go.Figure()

                fig.add_trace(go.Scatter(
                    x=daily["Date"],
                    y=daily["Revenue"],
                    mode="lines+markers",
                    name="Revenue",
                    line=dict(color="#9885FF", width=3),
                    marker=dict(size=7, color="#B8A9FF"),
                    fill="tozeroy",
                    fillcolor="rgba(152,133,255,0.13)",
                    hovertemplate=(
                        "<b>%{x|%d %b %Y}</b><br>"
                        "Revenue: ₹%{y:,.2f}"
                        "<extra></extra>"
                    )
                ))

                fig.update_layout(
                    template="plotly_dark",
                    height=330,
                    margin=dict(l=5, r=5, t=15, b=5),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    showlegend=False,
                    hovermode="x unified",
                    xaxis_title=None,
                    yaxis_title="Revenue (₹)",
                    font=dict(color="#C8CBE0"),
                )

                fig.update_xaxes(showgrid=False, zeroline=False)
                fig.update_yaxes(
                    gridcolor="rgba(160,160,190,0.12)",
                    zeroline=False
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )
            else:
                st.info("No daily sales records available yet.")

    with right:
        with st.container(border=True):
            st.markdown("### ⚡ Business Pulse")
            st.caption("A deeper look at your business performance.")

            # DATA HEALTH
            st.markdown("#### 🛡️ Data health")

            st.metric(
                "Data quality score",
                f"{quality['score']:.1f}%",
                quality["status"]
            )

            st.progress(quality["score"] / 100)

            health_col1, health_col2 = st.columns(2)
            health_col1.metric("Valid records", f"{quality['valid_rows']:,}")
            health_col2.metric("Removed records", f"{quality['removed_rows']:,}")

            st.divider()

            # MENU PERFORMANCE
            st.markdown("#### 🏆 Menu performance")

            if not products.empty:
                revenue_leader = products.iloc[0]
                best_units = products.sort_values(
                    "Quantity_Sold", ascending=False
                ).iloc[0]

                st.write("**Top revenue-generating item**")
                st.subheader(str(revenue_leader["item"]))
                st.write(f"₹{revenue_leader['Revenue']:,.2f} revenue")

                st.write("**Most popular item**")
                st.subheader(str(best_units["item"]))
                st.write(f"{best_units['Quantity_Sold']:,.0f} units sold")
            else:
                st.info("No menu performance data available.")

            st.divider()

            # SALES TRENDS
            st.markdown("#### 📈 Sales trends")

            if trends.get("best_day") is not None:
                best_day = trends["best_day"]
                worst_day = trends["worst_day"]

                st.write("**Strongest sales day**")
                st.write(
                    f"{pd.to_datetime(best_day['Date']).strftime('%d %b %Y')} "
                    f"— ₹{best_day['Revenue']:,.2f}"
                )

                st.write("**Lowest sales day**")
                st.write(
                    f"{pd.to_datetime(worst_day['Date']).strftime('%d %b %Y')} "
                    f"— ₹{worst_day['Revenue']:,.2f}"
                )

                trend_col1, trend_col2 = st.columns(2)
                trend_col1.metric(
                    "Weekday average", f"₹{trends['weekday_avg']:,.2f}"
                )
                trend_col2.metric(
                    "Weekend average", f"₹{trends['weekend_avg']:,.2f}"
                )
            else:
                st.info("More sales dates are needed for trend insights.")

            st.divider()

            # PROFITABILITY
            st.markdown("#### 💰 Profitability")

            if profit["available"]:
                profit_col1, profit_col2 = st.columns(2)
                profit_col1.metric(
                    "Gross profit", f"₹{profit['gross_profit']:,.2f}"
                )
                profit_col2.metric(
                    "Gross margin", f"{profit['margin']:.1f}%"
                )
                st.caption("Based on supplied ingredient costs only.")
            else:
                st.info(
                    "Upload ingredient-cost data to unlock "
                    "gross profit and margin insights."
                )

    # QUICK INSIGHTS
    st.markdown("")
    st.markdown("### 💡 Your business highlights")

    insight_cols = st.columns(3)

    with insight_cols[0]:
        with st.container(border=True):
            st.markdown("#### 📊 Sales")
            st.write(
                "Explore revenue trends, compare periods and "
                "understand your sales performance."
            )
            if st.button("Explore sales →", key="home_sales", use_container_width=True):
                st.session_state.active_page = "Sales Analytics"
                st.rerun()

    with insight_cols[1]:
        with st.container(border=True):
            st.markdown("#### 🍽️ Menu")
            st.write(
                "Discover your bestsellers, revenue leaders "
                "and menu items worth reviewing."
            )
            if st.button("Explore menu →", key="home_menu", use_container_width=True):
                st.session_state.active_page = "Menu Intelligence"
                st.rerun()

    with insight_cols[2]:
        with st.container(border=True):
            st.markdown("#### 🧠 Decisions")
            st.write(
                "Turn your business data into evidence-based "
                "findings and recommended actions."
            )
            if st.button("View decisions →", key="home_decisions", use_container_width=True):
                st.session_state.active_page = "Decision Centre"
                st.rerun()

    # WORKSPACE EXPLORER
    st.markdown("")
    st.markdown("### 🚀 Explore VENTUREMIND")
    st.caption("Choose a workspace to explore a different part of your business.")

    cards = [
        ("Profitability", "💰", "Understand ingredient costs and gross margins."),
        ("Decision Simulator", "🎛️", "Test hypothetical business changes."),
        ("Data Quality", "🛡️", "Inspect the quality of your sales records."),
        ("AI Analyst", "✨", "Ask questions and explore your business data."),
    ]

    for start in range(0, len(cards), 2):
        cols = st.columns(2)

        for col, (name, icon, description) in zip(cols, cards[start:start + 2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"### {icon} {name}")
                    st.write(description)

                    if st.button(
                        f"Open {name} →",
                        key=f"home_workspace_{name}",
                        use_container_width=True
                    ):
                        st.session_state.active_page = name
                        st.rerun()

    # PRIVACY NOTE
    st.markdown("")
    st.caption(
        "VENTUREMIND provides decision support based on uploaded records. "
        "Gross profit uses supplied ingredient costs only. "
        "AI questions may send relevant business summaries to Google's Gemini API."
    )



elif page == "Sales Analytics":

    # HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · BUSINESS INTELLIGENCE</div>
        <div class="vm-hero-title">Sales Analytics</div>
        <div class="vm-hero-description">
            Understand your revenue, track sales patterns and compare performance.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # KEY METRICS
    st.markdown("### 📊 Sales performance")

    a, b, c, d = st.columns(4)

    a.metric("💰 Total revenue", f"₹{metrics['revenue']:,.2f}")
    b.metric("🧾 Total orders", f"{metrics['orders']:,}")
    c.metric("📦 Items sold", f"{metrics['items']:,.0f}")
    d.metric("🛍️ Average order", f"₹{metrics['aov']:,.2f}")

    st.markdown("")

    # REVENUE CHART
    with st.container(border=True):
        st.markdown("### 📈 Revenue over time")
        st.caption("Explore your daily revenue performance.")

        if not daily.empty:
            import plotly.graph_objects as go

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=daily["Date"],
                y=daily["Revenue"],
                mode="lines+markers",
                name="Daily revenue",
                line=dict(color="#9885FF", width=3),
                marker=dict(size=7, color="#B8A9FF"),
                fill="tozeroy",
                fillcolor="rgba(152,133,255,0.12)",
                hovertemplate=(
                    "<b>%{x|%d %b %Y}</b><br>"
                    "Revenue: ₹%{y:,.2f}"
                    "<extra></extra>"
                )
            ))

            fig.update_layout(
                template="plotly_dark",
                height=390,
                margin=dict(l=10, r=10, t=20, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                hovermode="x unified",
                yaxis_title="Revenue (₹)",
                xaxis_title=None,
                font=dict(color="#C8CBE0")
            )

            fig.update_xaxes(
                showgrid=False,
                rangeslider_visible=True
            )

            fig.update_yaxes(
                gridcolor="rgba(160,160,190,0.12)",
                zeroline=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )
        else:
            st.info("No daily sales records available.")

    st.markdown("")

    # PERIOD COMPARISON
    with st.container(border=True):
        st.markdown("### ⚖️ Sales period comparison")
        st.caption(
            "Compare the earlier and more recent parts of your sales history."
        )

        if comparison:
            x, y, z = st.columns(3)

            x.metric(
                "Earlier daily revenue",
                f"₹{comparison['avg_daily_revenue_1']:,.2f}"
            )

            y.metric(
                "Recent daily revenue",
                f"₹{comparison['avg_daily_revenue_2']:,.2f}",
                f"{comparison['daily_revenue_change']:+.1f}%"
                if comparison["daily_revenue_change"] is not None
                else None
            )

            z.metric(
                "Recent average order",
                f"₹{comparison['aov_2']:,.2f}"
            )

            st.divider()

            st.markdown("**Menu item changes between periods**")

            st.dataframe(
                comparison["menu_comparison"],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info(
                "At least two distinct sales dates are needed "
                "for period comparison."
            )

    st.markdown("")

    # SALES TREND HIGHLIGHTS
    with st.container(border=True):
        st.markdown("### 🔎 Sales trend highlights")

        if trends.get("best_day") is not None:
            best_day = trends["best_day"]
            worst_day = trends["worst_day"]

            t1, t2 = st.columns(2)

            t1.metric(
                "🏆 Strongest sales day",
                pd.to_datetime(best_day["Date"]).strftime("%d %b %Y"),
                f"₹{best_day['Revenue']:,.2f}"
            )

            t2.metric(
                "📉 Lowest sales day",
                pd.to_datetime(worst_day["Date"]).strftime("%d %b %Y"),
                f"₹{worst_day['Revenue']:,.2f}"
            )

            st.divider()

            st.markdown("**Weekday vs weekend performance**")

            w1, w2 = st.columns(2)

            w1.metric(
                "Weekday average",
                f"₹{trends['weekday_avg']:,.2f}"
            )

            w2.metric(
                "Weekend average",
                f"₹{trends['weekend_avg']:,.2f}"
            )

        else:
            st.info("More sales dates are needed for trend insights.")



elif page == "Menu Intelligence":
    st.title("Menu Intelligence")
    st.caption("Understand what sells, what earns revenue and which menu items deserve attention.")

    if products.empty:
        st.info("No menu items are available.")
    else:
        # PREPARE MENU DATA
        menu = products.copy().sort_values("Revenue", ascending=False)
        best_units = menu.loc[menu["Quantity_Sold"].idxmax()]
        revenue_leader = menu.iloc[0]
        low_units = menu.loc[menu["Quantity_Sold"].idxmin()]

        total_menu_revenue = menu["Revenue"].sum()
        top_three_share = (
            menu.head(3)["Revenue"].sum() / total_menu_revenue * 100
            if total_menu_revenue else 0
        )

        # HEADER METRICS
        st.markdown("### 🏆 Menu Leaders")

        a, b, c = st.columns(3)

        a.metric(
            "Bestseller",
            str(best_units["item"]),
            f"{best_units['Quantity_Sold']:,.0f} units sold"
        )

        b.metric(
            "Revenue leader",
            str(revenue_leader["item"]),
            f"₹{revenue_leader['Revenue']:,.2f}"
        )

        c.metric(
            "Lowest sales volume",
            str(low_units["item"]),
            f"{low_units['Quantity_Sold']:,.0f} units sold"
        )

        st.divider()

        # REVENUE BREAKDOWN
        st.markdown("### 📊 Menu Revenue Breakdown")
        st.caption("See which items contribute most to your recorded sales.")

        import plotly.express as px

        revenue_chart = px.bar(
            menu.head(10).sort_values("Revenue", ascending=True),
            x="Revenue",
            y="item",
            orientation="h",
            text_auto=".2s",
            labels={
                "Revenue": "Revenue (₹)",
                "item": "Menu item"
            }
        )

        revenue_chart.update_layout(
            template="plotly_dark",
            showlegend=False,
            yaxis_title="",
            xaxis_title="Revenue (₹)"
        )

        st.plotly_chart(
            revenue_chart,
            use_container_width=True
        )

        st.caption(
            f"Your top three menu items contribute "
            f"{top_three_share:.1f}% of total menu revenue."
        )

        st.divider()

        # PERFORMANCE MATRIX
        st.markdown("### 🔎 Menu Performance Matrix")
        st.caption(
            "Compare sales volume with revenue. "
            "Each point represents one menu item."
        )

        matrix = px.scatter(
            menu,
            x="Quantity_Sold",
            y="Revenue",
            hover_name="item",
            size="Revenue",
            labels={
                "Quantity_Sold": "Units sold",
                "Revenue": "Revenue (₹)"
            }
        )

        matrix.update_layout(
            template="plotly_dark",
            xaxis_title="Units sold",
            yaxis_title="Revenue (₹)"
        )

        st.plotly_chart(
            matrix,
            use_container_width=True
        )

        st.divider()

        # ITEMS TO REVIEW
        st.markdown("### ⚠️ Items Worth Reviewing")
        st.caption(
            "These are signals for investigation, not automatic instructions "
            "to remove an item."
        )

        avg_q = menu["Quantity_Sold"].mean()
        avg_r = menu["Revenue"].mean()

        low_volume = menu[
            menu["Quantity_Sold"] < avg_q * 0.5
        ]

        high_revenue_low_volume = menu[
            (menu["Revenue"] > avg_r) &
            (menu["Quantity_Sold"] < avg_q)
        ]

        left, right = st.columns(2)

        with left:
            st.markdown("**Lower-volume items**")

            if low_volume.empty:
                st.success("No items fall below the current low-volume threshold.")
            else:
                for _, item in low_volume.iterrows():
                    st.warning(
                        f"{item['item']} — "
                        f"{item['Quantity_Sold']:,.0f} units sold"
                    )

        with right:
            st.markdown("**High revenue, below-average volume**")

            if high_revenue_low_volume.empty:
                st.info("No items currently match this pattern.")
            else:
                for _, item in high_revenue_low_volume.iterrows():
                    st.info(
                        f"{item['item']} — "
                        f"₹{item['Revenue']:,.2f} revenue"
                    )

        st.divider()

       
        # PROFITABILITY INSIGHT
        st.markdown("### 💰 Menu Profitability")

        if "unit_cost" not in df.columns:
            st.info(
                "Upload a cost CSV containing item and unit_cost "
                "to unlock item-level gross profit insights."
            )

        else:
            analysed_df = df.dropna(subset=["unit_cost"]).copy()

            if analysed_df.empty:
                st.warning(
                    "No sales items matched the supplied cost data. "
                    "Check that item names match in both files."
                )

            else:
                menu_profit = (
                    analysed_df.groupby("item")
                    .agg(
                        Revenue=("revenue", "sum"),
                        Ingredient_Cost=("total_cost", "sum"),
                        Gross_Profit=("gross_profit", "sum"),
                        Quantity_Sold=("quantity", "sum")
                    )
                    .reset_index()
                )

                menu_profit["Profit_Margin_%"] = (
                    menu_profit["Gross_Profit"]
                    / menu_profit["Revenue"].replace(0, float("nan"))
                    * 100
                )

                menu_profit = menu_profit.sort_values(
                    "Gross_Profit",
                    ascending=False
                )

                profit_leader = menu_profit.iloc[0]

                overall_margin = (
                    menu_profit["Gross_Profit"].sum()
                    / menu_profit["Revenue"].sum() * 100
                    if menu_profit["Revenue"].sum() else 0
                )

                p1, p2 = st.columns(2)

                p1.metric(
                    "Highest gross profit",
                    str(profit_leader["item"]),
                    f"₹{profit_leader['Gross_Profit']:,.2f}"
                )

                p2.metric(
                    "Overall gross margin",
                    f"{overall_margin:.1f}%"
                )

                st.dataframe(
                    menu_profit,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Gross profit deducts supplied ingredient costs only. "
                    "It is not net profit and excludes other operating expenses."
                )


        # FULL MENU TABLE
        st.markdown("### 📋 Complete Menu Performance")

        st.dataframe(
            menu,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "All insights are based on the uploaded sales period. "
            "Low sales volume alone does not prove that an item is unprofitable."
        )



elif page == "Profitability":

    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · FINANCIAL INTELLIGENCE</div>
        <div class="vm-hero-title">Understand your profitability.</div>
        <div class="vm-hero-subtitle">
            See how much your menu earns after ingredient costs
            and identify where margins deserve attention.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("Gross profit uses supplied ingredient costs only.")

    if not profit["available"]:
        st.info(
            "Upload a cost CSV with item and unit_cost columns "
            "to unlock profitability analysis."
        )

    elif profit["matched"].empty:
        st.warning("No sales items matched the supplied cost file.")

    else:
        import plotly.express as px

        products_profit = profit["products"].copy()

        # FINANCIAL OVERVIEW
        st.subheader("Financial overview")

        a, b, c, d = st.columns(4)

        a.metric(
            "Matched revenue",
            f"₹{profit['revenue']:,.2f}"
        )

        b.metric(
            "Ingredient cost",
            f"₹{profit['cost']:,.2f}"
        )

        c.metric(
            "Gross profit",
            f"₹{profit['gross_profit']:,.2f}"
        )

        d.metric(
            "Gross margin",
            f"{profit['margin']:.1f}%"
        )

        st.divider()

        # PROFIT CHART
        st.subheader("Profit contribution by item")

        profit_chart = products_profit.sort_values(
            "Gross_Profit", ascending=True
        )

        fig = px.bar(
            profit_chart,
            x="Gross_Profit",
            y="item",
            orientation="h",
            text_auto=".2s",
            title="Gross profit generated by each menu item"
        )

        fig.update_layout(
            template="plotly_dark",
            height=420,
            xaxis_title="Gross profit (₹)",
            yaxis_title="",
            margin=dict(l=10, r=20, t=55, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

        # PROFITABILITY LEADERS
        st.subheader("Profitability leaders")

        most_profitable = products_profit.loc[
            products_profit["Gross_Profit"].idxmax()
        ]

        least_profitable = products_profit.loc[
            products_profit["Gross_Profit"].idxmin()
        ]

        x, y = st.columns(2)

        with x:
            st.markdown("#### 🏆 Highest gross profit")
            st.metric(
                str(most_profitable["item"]),
                f"₹{most_profitable['Gross_Profit']:,.2f}"
            )

        with y:
            st.markdown("#### ⚠️ Lowest gross profit")
            st.metric(
                str(least_profitable["item"]),
                f"₹{least_profitable['Gross_Profit']:,.2f}"
            )

        st.divider()

        # MARGIN ANALYSIS
        st.subheader("Gross margin analysis")

        margin_chart = products_profit.sort_values(
            "Profit_Margin_%", ascending=True
        )

        margin_fig = px.bar(
            margin_chart,
            x="Profit_Margin_%",
            y="item",
            orientation="h",
            text_auto=".1f",
            title="Gross margin by menu item"
        )

        margin_fig.update_layout(
            template="plotly_dark",
            height=420,
            xaxis_title="Gross margin (%)",
            yaxis_title="",
            margin=dict(l=10, r=20, t=55, b=10)
        )

        st.plotly_chart(
            margin_fig,
            use_container_width=True
        )

        # FULL TABLE
        st.subheader("Detailed profitability")

        st.dataframe(
            products_profit.sort_values(
                "Gross_Profit", ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Gross profit is calculated after supplied ingredient costs. "
            "It is not net profit and excludes rent, salaries, utilities, "
            "taxes, delivery fees and other operating expenses."
        )



elif page == "Decision Centre":

    import plotly.express as px

    # PAGE HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · DECISION INTELLIGENCE</div>
        <div class="vm-hero-title">Your next move starts here.</div>
        <div class="vm-hero-subtitle">
            Turn business performance into clear, evidence-backed decisions.
            Explore your opportunities, understand risks and prioritise action.
        </div>
    </div>
    """, unsafe_allow_html=True)

    findings = build_findings(df, products, profit, daily)

    if not findings:
        st.info("More sales records are needed to generate useful findings.")

    else:

        # PREPARE FINDINGS
        levels = sorted(set(
            str(item.get("level", "Unclassified"))
            for item in findings
        ))

        # SESSION STATE FOR REVIEW TRACKING
        if "decision_reviewed" not in st.session_state:
            st.session_state.decision_reviewed = []

        total = len(findings)
        reviewed = len(st.session_state.decision_reviewed)
        remaining = max(total - reviewed, 0)

        # EXECUTIVE BRIEFING
        st.subheader("Executive briefing")

        a, b, c = st.columns(3)

        a.metric("Insights identified", total)
        b.metric("Reviewed", reviewed)
        c.metric("Awaiting review", remaining)

        st.progress(reviewed / total if total else 0)

        st.divider()

        # PRIORITY FILTER
        st.subheader("Explore business priorities")

        selected_level = st.selectbox(
            "Filter by priority",
            ["All priorities"] + levels
        )

        filtered_findings = [
            item for item in findings
            if selected_level == "All priorities"
            or str(item.get("level", "Unclassified")) == selected_level
        ]

        st.caption(
            f"Showing {len(filtered_findings)} of {total} business findings."
        )

        # FINDING CARDS
        for index, item in enumerate(filtered_findings):

            title = str(item.get("title", "Business finding"))
            level = str(item.get("level", "Unclassified"))
            evidence = str(item.get("evidence", "No supporting evidence provided."))
            action = str(item.get("action", "No recommendation provided."))
            limitation = str(item.get("limitation", "No additional limitation provided."))

            original_index = findings.index(item)
            review_key = str(original_index)
            is_reviewed = review_key in st.session_state.decision_reviewed

            with st.container(border=True):

                left, right = st.columns([5, 1])

                with left:
                    st.markdown(f"#### {title}")

                with right:
                    st.markdown(f"**{level}**")

                st.write(evidence)

                with st.expander("Explore this finding"):

                    st.markdown("##### Recommended next step")
                    st.success(action)

                    st.markdown("##### Important limitation")
                    st.caption(limitation)

                    st.divider()

                    if is_reviewed:
                        st.success("Marked as reviewed.")
                    else:
                        if st.button(
                            "✓ Mark as reviewed",
                            key=f"review_{original_index}",
                            use_container_width=True
                        ):
                            st.session_state.decision_reviewed.append(review_key)
                            st.rerun()

        st.divider()

        # DECISION SPOTLIGHT
        st.subheader("Decision spotlight")
        st.caption("Dive deeper into one finding at a time.")

        spotlight_options = [
            str(i) + " · " + str(item.get("title", "Business finding"))
            for i, item in enumerate(findings)
        ]

        selected_spotlight = st.selectbox(
            "Choose a finding to investigate",
            range(len(findings)),
            format_func=lambda i: spotlight_options[i],
            key="decision_spotlight"
        )

        spotlight = findings[selected_spotlight]

        st.markdown("### " + str(spotlight.get("title", "Business finding")))

        st.info(
            str(spotlight.get("evidence", "No supporting evidence provided."))
        )

        st.markdown("#### Suggested business action")
        st.success(
            str(spotlight.get("action", "No recommendation provided."))
        )

        st.markdown("#### What to keep in mind")
        st.caption(
            str(spotlight.get("limitation", "No additional limitation provided."))
        )

        st.divider()

        # REVIEW SUMMARY
        st.subheader("Your review progress")

        reviewed = len(st.session_state.decision_reviewed)
        remaining = max(total - reviewed, 0)

        p1, p2 = st.columns(2)

        p1.metric("Reviewed findings", reviewed)
        p2.metric("Remaining findings", remaining)

        if remaining == 0:
            st.success("You've reviewed every finding. Your decision review is complete!")
        else:
            st.info(
                f"You have {remaining} findings left to review."
            )

        # LIMITATIONS
        st.caption(
            "VENTUREMIND recommendations are data-driven decision support, "
            "not guaranteed outcomes. Review the evidence and limitations "
            "before making business decisions."
        )



elif page == "Decision Simulator":

    import plotly.express as px
    import pandas as pd

    # HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · SCENARIO LAB</div>
        <div class="vm-hero-title">What if you changed the game?</div>
        <div class="vm-hero-subtitle">
            Experiment with pricing, sales volume and ingredient costs.
            See how hypothetical decisions could affect your business.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("All results are estimates based on your uploaded sales data, not predictions.")

    item_names = products["item"].astype(str).tolist()

    if not item_names:
        st.info("No menu items available. Upload a sales report first.")

    else:

        # ITEM SELECTION
        st.subheader("01 · Choose your scenario")

        selected = st.selectbox(
            "Select a menu item to simulate",
            item_names,
            key="sim_selected_item"
        )

        selected_row = products[
            products["item"].astype(str) == selected
        ].iloc[0]

        current_revenue = float(selected_row["Revenue"])
        current_units = float(selected_row["Quantity_Sold"])

        current_price = (
            current_revenue / current_units
            if current_units else 0
        )

        # COST LOOKUP
        current_cost = None

        if profit["available"] and not profit["products"].empty:

            match = profit["products"][
                profit["products"]["item"].astype(str) == selected
            ]

            if not match.empty:
                current_cost = (
                    float(match.iloc[0]["Ingredient_Cost"])
                    / max(float(match.iloc[0]["Quantity_Sold"]), 1)
                )

        st.divider()

        # SCENARIO CONTROLS
        st.subheader("02 · Adjust your business variables")

        left, right = st.columns(2)

        with left:

            st.markdown("#### 💰 Pricing strategy")

            price_change = st.slider(
                "Price adjustment",
                -30, 50, 5, 1,
                format="%d%%",
                key="sim_price"
            )

            st.caption(
                f"Estimated new selling price: "
                f"₹{current_price * (1 + price_change / 100):,.2f}"
            )

            st.markdown("#### 📈 Sales volume")

            volume_change = st.slider(
                "Unit-volume adjustment",
                -50, 100, 0, 1,
                format="%d%%",
                key="sim_volume"
            )

        with right:

            st.markdown("#### 🧾 Ingredient costs")

            cost_change = st.slider(
                "Unit-cost adjustment",
                -30, 50, 0, 1,
                format="%d%%",
                key="sim_cost"
            )

            if current_cost is None:
                st.info(
                    "Upload matching ingredient costs to simulate gross profit."
                )
            else:
                st.caption(
                    f"Current estimated unit ingredient cost: "
                    f"₹{current_cost:,.2f}"
                )

            st.markdown("#### ⚡ Quick scenarios")

            preset = st.selectbox(
                "Choose a starting scenario",
                [
                    "Custom scenario",
                    "Price increase",
                    "Sales growth",
                    "Cost reduction",
                    "Combined improvement"
                ],
                key="sim_preset"
            )

            presets = {
                "Price increase": (10, 0, 0),
                "Sales growth": (0, 20, 0),
                "Cost reduction": (0, 0, -10),
                "Combined improvement": (5, 15, -5)
            }

            if preset != "Custom scenario":

                if st.button(
                    "Apply scenario",
                    use_container_width=True
                ):
                    p, v, c = presets[preset]

                    st.session_state.sim_price = p
                    st.session_state.sim_volume = v
                    st.session_state.sim_cost = c

                    st.rerun()

        st.divider()

        # RUN SIMULATION
        result = run_simulator(
            current_revenue,
            current_units,
            price_change,
            volume_change,
            cost_change,
            current_cost
        )

        # RESULTS
        st.subheader("03 · Simulation results")

        a, b, c = st.columns(3)

        a.metric(
            "Estimated revenue",
            f"₹{result['revenue']:,.2f}",
            f"{result['revenue_change']:+.1f}%"
        )

        b.metric(
            "Estimated gross profit",
            "Unavailable" if result["gross_profit"] is None
            else f"₹{result['gross_profit']:,.2f}"
        )

        c.metric(
            "Estimated units",
            f"{result['units']:,.1f}"
        )

        # BEFORE VS AFTER
        st.markdown("#### Before vs. simulated scenario")

        comparison = pd.DataFrame({
            "Scenario": ["Current", "Simulated"],
            "Revenue": [current_revenue, result["revenue"]],
            "Units": [current_units, result["units"]]
        })

        comparison_long = comparison.melt(
            id_vars="Scenario",
            var_name="Metric",
            value_name="Value"
        )

        fig = px.bar(
            comparison_long,
            x="Metric",
            y="Value",
            color="Scenario",
            barmode="group",
            text_auto=".2s",
            title="Current performance vs. simulated performance"
        )

        fig.update_layout(
            template="plotly_dark",
            height=380,
            margin=dict(l=10, r=10, t=55, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

        # IMPACT SUMMARY
        st.markdown("#### Scenario impact")

        revenue_difference = result["revenue"] - current_revenue
        units_difference = result["units"] - current_units

        x, y = st.columns(2)

        x.metric(
            "Revenue difference",
            f"₹{revenue_difference:+,.2f}"
        )

        y.metric(
            "Unit difference",
            f"{units_difference:+,.1f}"
        )

        # INTERPRETATION
        st.subheader("04 · Understand the outcome")

        if revenue_difference > 0:
            st.success(
                "The simulated scenario produces higher estimated revenue "
                "than the current baseline."
            )
        elif revenue_difference < 0:
            st.warning(
                "The simulated scenario produces lower estimated revenue "
                "than the current baseline."
            )
        else:
            st.info(
                "The simulated scenario produces the same estimated revenue "
                "as the current baseline."
            )

        st.write("**Simulation assumptions**")
        st.write(result["assumptions"])

        if current_cost is None:
            st.info(
                "Gross-profit simulation requires a matching ingredient-cost record."
            )

        st.caption(
            "This simulator assumes the selected percentage changes apply "
            "to the selected item. It does not model customer price sensitivity, "
            "competitor reactions, capacity constraints or changes in demand "
            "caused by pricing. Results are hypothetical, not forecasts."
        )



elif page == "Data Quality":

    import plotly.express as px
    import pandas as pd

    # HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · DATA TRUST CENTRE</div>
        <div class="vm-hero-title">Trust your business data.</div>
        <div class="vm-hero-subtitle">
            Every useful business decision starts with reliable data.
            Explore how your uploaded records performed during validation.
        </div>
    </div>
    """, unsafe_allow_html=True)

    score = float(quality["score"])
    valid_rows = int(quality["valid_rows"])
    removed_rows = int(quality["removed_rows"])
    total_rows = int(quality["total_rows"])
    findings_data = quality["findings"]

    # DATA HEALTH OVERVIEW
    st.subheader("01 · Data health overview")

    left, right = st.columns([1, 2])

    with left:
        st.metric("Overall quality score", f"{score:.1f}%")
        st.progress(max(0.0, min(score / 100, 1.0)))

        if score >= 95:
            st.success("Excellent data quality")
        elif score >= 80:
            st.info("Good data quality")
        else:
            st.warning("Data quality needs attention")

    with right:
        a, b = st.columns(2)

        a.metric("Valid records", f"{valid_rows:,}")
        b.metric("Removed records", f"{removed_rows:,}")

        st.metric("Total uploaded records", f"{total_rows:,}")

    st.divider()

    # VALIDATION FINDINGS
    st.subheader("02 · Validation findings")

    finding_rows = []

    for label, count in findings_data.items():
        finding_rows.append({
            "Validation check": str(label),
            "Issues found": int(count),
            "Status": "Passed" if int(count) == 0 else "Needs attention"
        })

    findings_df = pd.DataFrame(finding_rows)

    if not findings_df.empty:

        passed = int((findings_df["Issues found"] == 0).sum())
        flagged = len(findings_df) - passed

        a, b = st.columns(2)

        a.metric("Checks passed", passed)
        b.metric("Checks with findings", flagged)

        with st.expander("Explore individual validation checks", expanded=True):

            for _, row in findings_df.iterrows():

                if row["Issues found"] == 0:
                    st.success(
                        f"✓ {row['Validation check']}: No issues found"
                    )
                else:
                    st.warning(
                        f"⚠ {row['Validation check']}: "
                        f"{row['Issues found']:,} issue(s) found"
                    )

        # VISUAL BREAKDOWN
        st.markdown("#### Validation breakdown")

        flagged_findings = findings_df[
            findings_df["Issues found"] > 0
        ].copy()

        if flagged_findings.empty:
            st.success(
                "All validation checks passed. No issues were identified."
            )

        else:
            flagged_findings = flagged_findings.sort_values(
                "Issues found", ascending=True
            )

            fig = px.bar(
                flagged_findings,
                x="Issues found",
                y="Validation check",
                orientation="h",
                text="Issues found",
                title="Issues identified by validation check"
            )

            fig.update_layout(
                template="plotly_dark",
                height=max(300, len(flagged_findings) * 65),
                xaxis_title="Number of issues",
                yaxis_title="",
                showlegend=False,
                margin=dict(l=10, r=25, t=55, b=10)
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            st.plotly_chart(fig, use_container_width=True)


        fig = px.bar(
            findings_df,
            x="Validation check",
            y="Issues found",
            color="Status",
            text="Issues found",
            title="Issues identified across validation checks"
        )

        fig.update_layout(
            template="plotly_dark",
            height=380,
            xaxis_title="",
            yaxis_title="Number of issues",
            margin=dict(l=10, r=10, t=55, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No validation findings are available.")

    st.divider()

    # CLEANING SUMMARY
    st.subheader("03 · Data cleaning summary")

    retained_percentage = (
        valid_rows / total_rows * 100
        if total_rows > 0 else 0
    )

    removed_percentage = (
        removed_rows / total_rows * 100
        if total_rows > 0 else 0
    )

    a, b = st.columns(2)

    a.metric("Records retained", f"{retained_percentage:.1f}%")
    b.metric("Records removed", f"{removed_percentage:.1f}%")

    cleaning_chart = pd.DataFrame({
        "Record type": ["Retained", "Removed"],
        "Records": [valid_rows, removed_rows]
    })

    cleaning_fig = px.pie(
        cleaning_chart,
        names="Record type",
        values="Records",
        hole=0.65,
        title="Uploaded record distribution"
    )

    cleaning_fig.update_layout(
        template="plotly_dark",
        height=350,
        margin=dict(l=10, r=10, t=55, b=10)
    )

    st.plotly_chart(cleaning_fig, use_container_width=True)

    st.info(
        f"VENTUREMIND retained {valid_rows:,} of "
        f"{total_rows:,} uploaded records and removed "
        f"{removed_rows:,} records during data cleaning."
    )

    st.divider()

    # RELIABILITY REPORT
    st.subheader("04 · Data reliability report")

    if score >= 95:
        reliability = "High"
        explanation = (
            "The uploaded dataset achieved a high validation score. "
            "The checks performed found relatively few data-quality issues."
        )
    elif score >= 80:
        reliability = "Moderate"
        explanation = (
            "The dataset is usable, but some validation findings deserve "
            "review before relying on every analysis."
        )
    else:
        reliability = "Needs review"
        explanation = (
            "Several data-quality issues were identified. Review the "
            "validation findings before relying heavily on the results."
        )

    st.markdown(f"### {reliability} data reliability")
    st.write(explanation)

    st.caption(
        "Important: A quality score measures the checks implemented by "
        "VENTUREMIND. It does not guarantee that uploaded business records "
        "are complete, accurate or representative of actual transactions. "
        "Issue counts may overlap when a record has multiple problems."
    )


elif page == "Business Health Report":

    from io import BytesIO
    from xml.sax.saxutils import escape
    from datetime import datetime

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer,
        Table, TableStyle, HRFlowable
    )

    # REPORT HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · BUSINESS INTELLIGENCE</div>
        <div class="vm-hero-title">Your Business Health Report.</div>
        <div class="vm-hero-description">
            A clear, evidence-based summary of your business performance,
            opportunities and areas worth reviewing.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # BUILD FINDINGS USING EXISTING DECISION ENGINE
    findings = build_findings(df, products, profit, daily)

    # REPORT PERIOD
    if not daily.empty:
        first_date = pd.to_datetime(daily["Date"]).min()
        last_date = pd.to_datetime(daily["Date"]).max()
        report_period = (
            f"{first_date.strftime('%d %b %Y')} – "
            f"{last_date.strftime('%d %b %Y')}"
        )
    else:
        report_period = "Not available"

    # DERIVE MENU LEADERS
    if not products.empty:
        revenue_leader = products.sort_values(
            "Revenue", ascending=False
        ).iloc[0]

        bestseller = products.sort_values(
            "Quantity_Sold", ascending=False
        ).iloc[0]

        lowest_seller = products.sort_values(
            "Quantity_Sold", ascending=True
        ).iloc[0]
    else:
        revenue_leader = None
        bestseller = None
        lowest_seller = None

    # REPORT OVERVIEW
    st.markdown("### 01 · Business snapshot")
    st.caption(f"Sales period: {report_period}")

    a, b, c, d = st.columns(4)

    a.metric("Total revenue", f"₹{metrics['revenue']:,.2f}")
    b.metric("Orders", f"{metrics['orders']:,}")
    c.metric("Items sold", f"{metrics['items']:,.0f}")
    d.metric("Average order", f"₹{metrics['aov']:,.2f}")

    st.divider()

    # SALES HEALTH
    st.markdown("### 02 · Sales performance")

    if trends.get("best_day") is not None:

        best_day = trends["best_day"]
        worst_day = trends["worst_day"]

        x, y = st.columns(2)

        x.metric(
            "Strongest sales day",
            pd.to_datetime(best_day["Date"]).strftime("%d %b %Y"),
            f"₹{best_day['Revenue']:,.2f}"
        )

        y.metric(
            "Lowest sales day",
            pd.to_datetime(worst_day["Date"]).strftime("%d %b %Y"),
            f"₹{worst_day['Revenue']:,.2f}"
        )

        st.write(
            f"Average weekday revenue: **₹{trends['weekday_avg']:,.2f}**"
        )

        st.write(
            f"Average weekend revenue: **₹{trends['weekend_avg']:,.2f}**"
        )

    else:
        st.info("More sales dates are needed to assess sales trends.")

    st.divider()

    # MENU HEALTH
    st.markdown("### 03 · Menu performance")

    if revenue_leader is not None:

        x, y, z = st.columns(3)

        x.metric(
            "Revenue leader",
            str(revenue_leader["item"]),
            f"₹{revenue_leader['Revenue']:,.2f}"
        )

        y.metric(
            "Bestseller",
            str(bestseller["item"]),
            f"{bestseller['Quantity_Sold']:,.0f} units"
        )

        z.metric(
            "Lowest sales volume",
            str(lowest_seller["item"]),
            f"{lowest_seller['Quantity_Sold']:,.0f} units"
        )

        st.caption(
            "Low sales volume is a signal to investigate, "
            "not proof that an item should be removed."
        )

    else:
        st.info("Menu insights are unavailable.")

    st.divider()

    # PROFITABILITY
    st.markdown("### 04 · Profitability")

    if profit["available"]:

        x, y = st.columns(2)

        x.metric(
            "Estimated gross profit",
            f"₹{profit['gross_profit']:,.2f}"
        )

        y.metric(
            "Gross margin",
            f"{profit['margin']:.1f}%"
        )

        st.caption(
            "Based on supplied ingredient costs only. "
            "This is not net profit and excludes other operating expenses."
        )

    else:
        st.info(
            "Profitability cannot be calculated because matching "
            "ingredient-cost data has not been supplied."
        )

    st.divider()

    # DATA RELIABILITY
    st.markdown("### 05 · Data reliability")

    x, y, z = st.columns(3)

    x.metric("Quality score", f"{quality['score']:.1f}%")
    y.metric("Valid records", f"{quality['valid_rows']:,}")
    z.metric("Removed records", f"{quality['removed_rows']:,}")

    st.progress(max(0, min(1, quality["score"] / 100)))

    st.caption(
        "The quality score reflects the validation checks performed "
        "by VENTUREMIND. It does not guarantee that every source record "
        "is complete or accurate."
    )

    st.divider()

    # RECOMMENDATIONS
    st.markdown("### 06 · Your business priorities")

    if findings:

        for index, item in enumerate(findings[:3], start=1):

            with st.container(border=True):

                st.markdown(
                    f"#### {index}. {item.get('title', 'Business finding')}"
                )

                st.caption(
                    f"Priority: {item.get('level', 'Unclassified')}"
                )

                st.write(
                    item.get(
                        "evidence",
                        "No supporting evidence available."
                    )
                )

                st.success(
                    "Suggested action: " + str(
                        item.get("action", "Review this finding.")
                    )
                )

                st.caption(
                    "Limitation: " + str(
                        item.get(
                            "limitation",
                            "No additional limitation provided."
                        )
                    )
                )

    else:
        st.info(
            "More sales records are needed to generate business priorities."
        )

    st.divider()

    # DOWNLOAD REPORT
    st.markdown("### 07 · Download your report")

    st.write(
        "Download a printable PDF containing your business snapshot, "
        "sales performance, menu insights, profitability, data quality "
        "and recommended priorities."
    )

    # CREATE PDF IN MEMORY
    def make_health_report():

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm
        )

        styles = getSampleStyleSheet()

        styles.add(ParagraphStyle(
            name="VMTitle",
            parent=styles["Title"],
            fontSize=23,
            leading=28,
            textColor=colors.HexColor("#30265A"),
            alignment=TA_LEFT,
            spaceAfter=8
        ))

        styles.add(ParagraphStyle(
            name="VMSection",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#51418A"),
            spaceBefore=13,
            spaceAfter=7
        ))

        styles.add(ParagraphStyle(
            name="VMBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            spaceAfter=5
        ))

        styles.add(ParagraphStyle(
            name="VMSmall",
            parent=styles["BodyText"],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#555555")
        ))

        story = []

        def para(value, style="VMBody"):
            return Paragraph(escape(str(value)), styles[style])

        def add_section(title):
            story.append(Paragraph(title, styles["VMSection"]))

        def add_table(rows):

            table = Table(
                rows,
                colWidths=[65 * mm, 95 * mm],
                repeatRows=1
            )

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#30265A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEADING", (0, 0), (-1, -1), 13),
                ("BACKGROUND", (0, 1), (-1, -1),
                 colors.HexColor("#F4F2FA")),
                ("GRID", (0, 0), (-1, -1), 0.4,
                 colors.HexColor("#DDD9EA")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))

            story.append(table)
            story.append(Spacer(1, 7))

        # TITLE
        story.append(Paragraph(
            "VENTUREMIND",
            styles["VMTitle"]
        ))

        story.append(Paragraph(
            "Business Health Report",
            styles["Heading2"]
        ))

        story.append(para(
            f"Report period: {report_period}"
        ))

        story.append(para(
            f"Generated: {datetime.now().strftime('%d %B %Y')}"
        ))

        story.append(HRFlowable(
            width="100%",
            color=colors.HexColor("#7965E8"),
            thickness=1.2,
            spaceBefore=8,
            spaceAfter=8
        ))

        # BUSINESS SNAPSHOT
        add_section("01. Business snapshot")

        add_table([
            ["Metric", "Result"],
            ["Total revenue", f"INR {metrics['revenue']:,.2f}"],
            ["Orders", f"{metrics['orders']:,}"],
            ["Items sold", f"{metrics['items']:,.0f}"],
            ["Average order value", f"INR {metrics['aov']:,.2f}"],
        ])

        # SALES
        add_section("02. Sales performance")

        if trends.get("best_day") is not None:

            add_table([
                ["Sales indicator", "Result"],
                [
                    "Strongest sales day",
                    pd.to_datetime(
                        trends["best_day"]["Date"]
                    ).strftime("%d %b %Y")
                    + f" — INR {trends['best_day']['Revenue']:,.2f}"
                ],
                [
                    "Lowest sales day",
                    pd.to_datetime(
                        trends["worst_day"]["Date"]
                    ).strftime("%d %b %Y")
                    + f" — INR {trends['worst_day']['Revenue']:,.2f}"
                ],
                [
                    "Weekday average",
                    f"INR {trends['weekday_avg']:,.2f}"
                ],
                [
                    "Weekend average",
                    f"INR {trends['weekend_avg']:,.2f}"
                ],
            ])

        else:
            story.append(para(
                "There are not enough sales dates for trend analysis."
            ))

        # MENU
        add_section("03. Menu performance")

        if revenue_leader is not None:

            add_table([
                ["Menu indicator", "Result"],
                [
                    "Revenue leader",
                    f"{revenue_leader['item']} — "
                    f"INR {revenue_leader['Revenue']:,.2f}"
                ],
                [
                    "Bestseller",
                    f"{bestseller['item']} — "
                    f"{bestseller['Quantity_Sold']:,.0f} units"
                ],
                [
                    "Lowest sales volume",
                    f"{lowest_seller['item']} — "
                    f"{lowest_seller['Quantity_Sold']:,.0f} units"
                ],
            ])

        else:
            story.append(para("Menu data unavailable."))

        # PROFIT
        add_section("04. Profitability")

        if profit["available"]:

            add_table([
                ["Financial indicator", "Result"],
                [
                    "Gross profit",
                    f"INR {profit['gross_profit']:,.2f}"
                ],
                [
                    "Gross margin",
                    f"{profit['margin']:.1f}%"
                ],
            ])

            story.append(para(
                "Gross profit uses supplied ingredient costs only. "
                "It is not net profit and excludes rent, salaries, "
                "utilities, taxes and other operating expenses.",
                "VMSmall"
            ))

        else:
            story.append(para(
                "Profitability unavailable: matching ingredient-cost "
                "data was not supplied."
            ))

        # DATA QUALITY
        add_section("05. Data reliability")

        add_table([
            ["Validation indicator", "Result"],
            ["Data quality score", f"{quality['score']:.1f}%"],
            ["Valid records", f"{quality['valid_rows']:,}"],
            ["Removed records", f"{quality['removed_rows']:,}"],
            ["Total uploaded records", f"{quality['total_rows']:,}"],
        ])

        # RECOMMENDATIONS
        add_section("06. Business priorities")

        if findings:

            for index, item in enumerate(findings[:3], start=1):

                story.append(Paragraph(
                    f"{index}. {escape(str(item.get('title', 'Business finding')))}",
                    styles["Heading3"]
                ))

                story.append(para(
                    "Priority: " + str(
                        item.get("level", "Unclassified")
                    )
                ))

                story.append(para(
                    "Evidence: " + str(
                        item.get("evidence", "Not available")
                    )
                ))

                story.append(para(
                    "Suggested action: " + str(
                        item.get("action", "Review this finding.")
                    )
                ))

                story.append(para(
                    "Limitation: " + str(
                        item.get("limitation", "Not specified")
                    ),
                    "VMSmall"
                ))

                story.append(Spacer(1, 7))

        else:
            story.append(para(
                "More records are needed to generate business priorities."
            ))

        # DISCLAIMER
        add_section("Important information")

        story.append(para(
            "This report is based on the sales records uploaded to "
            "VENTUREMIND. Findings and recommendations are decision "
            "support, not guaranteed outcomes or professional financial "
            "advice. Verify important decisions against your original "
            "records and business context."
        ))

        story.append(para(
            "Gross profit calculations use supplied ingredient costs only. "
            "No net profit calculation is provided."
        ))

        doc.build(story)

        return buffer.getvalue()

    try:

        pdf_bytes = make_health_report()

        st.download_button(
            label="📄 Download Business Health Report (PDF)",
            data=pdf_bytes,
            file_name="VENTUREMIND_Business_Health_Report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

        st.success("Your report is ready to download.")

    except Exception as e:

        st.error(
            "The PDF could not be generated. "
            "Please check the app logs for details."
        )

elif page == "AI Analyst":

    # PAGE HEADER
    st.markdown("""
    <div class="vm-hero">
        <div class="vm-hero-kicker">VENTUREMIND · GEMINI AI INTELLIGENCE</div>
        <div class="vm-hero-title">Meet your business analyst.</div>
        <div class="vm-hero-subtitle">
            Ask questions, uncover opportunities and understand your
            business performance through intelligent data analysis.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # CHAT STATE
    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = []

    if "ai_pending_prompt" not in st.session_state:
        st.session_state.ai_pending_prompt = None

    # BUSINESS CONTEXT
    st.subheader("Your business context")

    menu_revenue = (
        float(products["Revenue"].sum())
        if not products.empty else 0
    )

    menu_count = len(products)

    a, b, c = st.columns(3)

    a.metric("Menu revenue", f"₹{menu_revenue:,.2f}")
    b.metric("Menu items analysed", f"{menu_count:,}")

    if profit["available"]:
        c.metric(
            "Gross profit",
            f"₹{profit['gross_profit']:,.2f}"
        )
    else:
        c.metric("Gross profit", "Unavailable")

    st.divider()

    # CHAT HEADER
    chat_left, chat_right = st.columns([5, 1])

    with chat_left:
        st.subheader("AI Business Analyst")
        st.caption("Powered by Gemini · Answers based on your uploaded business data")

    with chat_right:
        if st.button("＋ New chat", use_container_width=True):
            st.session_state.ai_messages = []
            st.session_state.ai_pending_prompt = None
            st.rerun()

    # WELCOME SCREEN
    if not st.session_state.ai_messages:

        st.markdown("""
        <div class="vm-panel">
            <h3>What would you like to understand today?</h3>
            <p>
                Your business data contains valuable insights.
                Ask a question and let VENTUREMIND help you explore them.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Suggested questions")

        suggestions = [
            "Which menu item generates the most revenue?",
            "What are my biggest business opportunities?",
            "Explain my sales trends.",
            "Which items have the best gross profit?",
            "What should I focus on improving?",
            "Summarise my business performance."
        ]

        for i in range(0, len(suggestions), 2):

            left, right = st.columns(2)

            with left:
                if st.button(
                    suggestions[i],
                    key=f"ai_suggestion_{i}",
                    use_container_width=True
                ):
                    st.session_state.ai_pending_prompt = suggestions[i]
                    st.rerun()

            if i + 1 < len(suggestions):
                with right:
                    if st.button(
                        suggestions[i + 1],
                        key=f"ai_suggestion_{i+1}",
                        use_container_width=True
                    ):
                        st.session_state.ai_pending_prompt = suggestions[i + 1]
                        st.rerun()

    # CONVERSATION HISTORY
    else:

        for index, msg in enumerate(st.session_state.ai_messages):

            with st.chat_message(msg["role"]):

                st.markdown(msg["content"])

    # CHAT INPUT
    prompt = st.chat_input(
        "Ask anything about your business...",
        key="ai_chat_input"
    )

    # SUGGESTED PROMPT HANDLING
    if st.session_state.ai_pending_prompt:
        prompt = st.session_state.ai_pending_prompt
        st.session_state.ai_pending_prompt = None

    # PROCESS QUESTION
    if prompt:

        st.session_state.ai_messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("VENTUREMIND is analysing your business data..."):

                try:
                    response = answer_business_question(prompt, prepared)

                except Exception as e:
                    response = (
                        "I couldn't complete that analysis. "
                        "Please try again. Technical details: "
                        + str(e)
                    )

            st.markdown(response)

        st.session_state.ai_messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    # CHAT FOOTER
    st.caption(
        "AI-generated business analysis may contain errors. "
        "Verify important findings against your original business records."
    )
st.divider()
st.caption("VENTUREMIND · Made by Kinshuk Narula | Grade 9")
