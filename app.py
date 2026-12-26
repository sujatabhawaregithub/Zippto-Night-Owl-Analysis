
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def normalize_columns(df):
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    return df


def load_csv(filename):
    path = DATA / filename
    if not path.exists():
        st.error(f"Missing file: {filename}")
        st.stop()

    return normalize_columns(pd.read_csv(path))


def find_column(df, possibilities):
    for name in possibilities:
        if name in df.columns:
            return name
    return None


def money(value):
    if pd.isna(value):
        return "N/A"
    return f"₹{value:,.2f}"


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():
    return {
        "orders": load_csv("m2_delivered_orders.csv"),
        "day_night": load_csv("m2_day_night_summary.csv"),
        "city_time": load_csv("m2_city_time_summary.csv"),
        "hourly": load_csv("m2_hourly_summary.csv")
    }


data = load_data()

orders = data["orders"].copy()
day_night = data["day_night"].copy()
city_time = data["city_time"].copy()
hourly = data["hourly"].copy()

experiment = pd.read_csv(DATA /"experiment_users_m4.csv")
orders = orders.merge(experiment[["customer_id","experiment_group"]],on = "customer_id", how="left")


# =========================================================
# IDENTIFY IMPORTANT COLUMNS
# =========================================================

city_col = find_column(orders, ["clean_city", "city"])
band_col = find_column(
    orders,
    ["time_band_since_launch", "time_band"]
)
date_col = find_column(
    orders,
    ["created_at_ist", "created_at"]
)
gmv_col = find_column(orders, ["gmv"])
customer_col = find_column(orders, ["customer_id"])
hour_col = find_column(orders, ["hour"])

summary_band_col = find_column(
    day_night, ["time_band", "time_band_since_launch"]
)
city_summary_col = find_column(city_time, ["clean_city", "city"])
city_band_col = find_column(
    city_time, ["time_band", "time_band_since_launch"]
)

orders_col = find_column(day_night, ["orders"])
revenue_col = find_column(day_night, ["net_revenue"])
cm_col = find_column(
    day_night,
    ["final_contribution_margin"]
)
cm_order_col = find_column(
    day_night,
    ["final_cm_per_order"]
)

if not all([gmv_col, summary_band_col, orders_col, cm_col]):
    st.error("Required M2 columns are missing. Please check the exported CSV files.")
    st.write("Day/night columns:", day_night.columns.tolist())
    st.write("Order columns:", orders.columns.tolist())
    st.stop()


# =========================================================
# HEADER
# =========================================================

st.title("🌙 Zippto Night Owl Analytics")
st.caption(
    "Late-night order performance | Unit economics | "
    "City comparison | Delivery operations"
)

st.divider()


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.header("Dashboard Filters")

if city_col:
    cities = ["All"] + sorted(
        orders[city_col].dropna().astype(str).unique().tolist()
    )
else:
    cities = ["All"]

selected_city = st.sidebar.selectbox("City", cities)

bands = ["All", "Day", "Night"]
selected_band = st.sidebar.selectbox("Time Band", bands)

if date_col:
    orders[date_col] = pd.to_datetime(
        orders[date_col], errors="coerce"
    )
    orders["dashboard_week"] = (
        orders[date_col].dt.strftime("%Y-W%U")
    )
    weeks = ["All"] + sorted(
        orders["dashboard_week"].dropna().unique().tolist()
    )
else:
    weeks = ["All"]

selected_week = st.sidebar.selectbox("Week", weeks)

experiment_groups = ["A11"]+sorted(orders["experiment_group"].dropna().unique().tolist())

selected_group=st.sidebar.selectbox("Experiment Group",experiment_groups)



# =========================================================
# FILTER ORDER-LEVEL DATA
# =========================================================

filtered = orders.copy()

if selected_city != "All" and city_col:
    filtered = filtered[
        filtered[city_col].astype(str) == selected_city
    ]

if selected_band != "All" and band_col:
    filtered = filtered[
        filtered[band_col].astype(str).str.lower()
        == selected_band.lower()
    ]

if selected_week != "All" and "dashboard_week" in filtered.columns:
    filtered = filtered[
        filtered["dashboard_week"] == selected_week
    ]

if selected_group != "A11":
    filtered = filtered[filtered["experiment_group"]==selected_group]

# =========================================================
# FILTER VALIDATED M2 SUMMARY DATA
# =========================================================

profit = day_night.copy()

if selected_band != "All":
    profit = profit[
        profit[summary_band_col].astype(str).str.lower()
        == selected_band.lower()
    ]

if selected_city != "All" and city_summary_col and city_band_col:
    profit = city_time[
        city_time[city_summary_col].astype(str) == selected_city
    ]

    if selected_band != "All":
        profit = profit[
            profit[city_band_col].astype(str).str.lower()
            == selected_band.lower()
        ]

# Profitability summaries are since-launch M2 results.
# The week filter applies to order-level demand metrics only.


# =========================================================
# BUSINESS OVERVIEW
# =========================================================

st.subheader("1. Business Overview")

total_orders = len(filtered)
total_gmv = filtered[gmv_col].sum()
aov = filtered[gmv_col].mean() if total_orders else 0

total_cm = profit[cm_col].sum() if not profit.empty else 0

if cm_order_col and not profit.empty:
    total_cm_per_order = (
        profit[cm_col].sum() / profit[orders_col].sum()
        if profit[orders_col].sum() else 0
    )
else:
    total_cm_per_order = 0

k1, k2, k3, k4 = st.columns(4)

k1.metric("Delivered Orders", f"{total_orders:,}")
k2.metric("Gross Merchandise Value", money(total_gmv))
k3.metric("Average Order Value", money(aov))
k4.metric("Contribution Margin / Order", money(total_cm_per_order))

st.caption(
    "Order count and AOV use delivered-order rows, consistent with M2. "
    "Contribution margin uses validated M2 summary results."
)

st.divider()


# =========================================================
# DAY VS NIGHT PERFORMANCE
# =========================================================

st.subheader("2. Day vs Night Performance")

if selected_city == "All":
    band_summary = day_night.copy()
else:
    band_summary = city_time[
        city_time[city_summary_col].astype(str) == selected_city
    ].copy()

if selected_band != "All":
    band_summary = band_summary[
        band_summary[
            summary_band_col if selected_city == "All"
            else city_band_col
        ].astype(str).str.lower() == selected_band.lower()
    ]

if not band_summary.empty:
    display_cols = [
        c for c in [
            summary_band_col if selected_city == "All" else city_band_col,
            orders_col,
            revenue_col,
            cm_col,
            cm_order_col
        ] if c and c in band_summary.columns
    ]

    st.dataframe(
        band_summary[display_cols],
        use_container_width=True,
        hide_index=True
    )

    if cm_order_col:
        chart_band = (
            summary_band_col if selected_city == "All"
            else city_band_col
        )

        fig = px.bar(
            band_summary,
            x=chart_band,
            y=cm_order_col,
            color=chart_band,
            title="Final Contribution Margin per Order",
            labels={
                chart_band: "Time Band",
                cm_order_col: "CM per Order (₹)"
            },
            text_auto=".2f"
        )

        fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================================================
# CITY PERFORMANCE
# =========================================================

st.subheader("3. City-wise Profitability")

if city_summary_col and city_band_col:
    city_filtered = city_time.copy()

    if selected_band != "All":
        city_filtered = city_filtered[
            city_filtered[city_band_col].astype(str).str.lower()
            == selected_band.lower()
        ]

    city_chart = (
        city_filtered.groupby(city_summary_col, as_index=False)
        .agg({
            orders_col: "sum",
            cm_col: "sum"
        })
    )

    city_chart["cm_per_order"] = (
        city_chart[cm_col] / city_chart[orders_col]
    )

    fig = px.bar(
        city_chart,
        x=city_summary_col,
        y="cm_per_order",
        color="cm_per_order",
        title="Contribution Margin per Order by City",
        labels={
            city_summary_col: "City",
            "cm_per_order": "CM per Order (₹)"
        },
        text_auto=".2f"
    )

    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_chart,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# =========================================================
# HOURLY PERFORMANCE
# =========================================================

st.subheader("4. Hourly Performance")

hour_col_summary = find_column(hourly, ["hour"])
hour_cm_col = find_column(
    hourly,
    ["final_cm_per_order", "cm_per_order"]
)
hour_orders_col = find_column(hourly, ["orders"])

if hour_col_summary and hour_cm_col:
    hourly_chart = hourly.copy()

    if selected_band == "Night":
        hourly_chart = hourly_chart[
            hourly_chart[hour_col_summary].between(0, 3)
        ]
    elif selected_band == "Day":
        hourly_chart = hourly_chart[
            ~hourly_chart[hour_col_summary].between(0, 3)
        ]

    fig = px.line(
        hourly_chart,
        x=hour_col_summary,
        y=hour_cm_col,
        markers=True,
        title="Contribution Margin per Order by Hour",
        labels={
            hour_col_summary: "Hour (IST)",
            hour_cm_col: "CM per Order (₹)"
        }
    )

    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================================================
# CUSTOMER AND DELIVERY METRICS
# =========================================================

st.subheader("5. Customer and Delivery Performance")

c1, c2 = st.columns(2)

with c1:
    if customer_col and band_col:
        customer_orders = filtered.groupby(customer_col).size()
        repeat_customers = (customer_orders >= 2).sum()
        total_customers = len(customer_orders)

        repeat_rate = (
            repeat_customers / total_customers * 100
            if total_customers else 0
        )

        st.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
    else:
        st.info("Customer repeat data is unavailable.")

with c2:
    promised_col = find_column(filtered, ["promised_minutes"])
    delivered_col = find_column(filtered, ["delivered_minutes"])

    if promised_col and delivered_col:
        valid = filtered[
            filtered[promised_col].notna()
            & filtered[delivered_col].notna()
        ]

        on_time = (
            valid[delivered_col] <= valid[promised_col]
        ).mean() * 100 if len(valid) else 0

        st.metric("On-time Delivery Rate", f"{on_time:.2f}%")
    else:
        st.info("Delivery timing data is unavailable.")

st.divider()


# =========================================================
# WEEKLY ORDER TREND
# =========================================================

st.subheader("6. Weekly Order Trend")

if date_col and not filtered.empty:
    weekly = (
        filtered.groupby("dashboard_week")
        .size()
        .reset_index(name="orders")
    )

    fig = px.line(
        weekly,
        x="dashboard_week",
        y="orders",
        markers=True,
        title="Delivered Orders by Week"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================================================
# FINAL BUSINESS INSIGHT
# =========================================================

st.subheader("7. Key Business Insight")

st.markdown("""
- Day orders generate positive contribution margin.
- Night orders have negative contribution margin after rider,
  packaging, store and refund costs.
- Night profitability differs considerably across cities.
- Increasing late-night order volume alone does not guarantee
  improved profitability.
""")

st.warning(
    "Business implication: Improve late-night unit economics "
    "before expanding blanket free-delivery promotions."
)

st.divider()


# =========================================================
# DATA PREVIEW
# =========================================================

with st.expander("View filtered delivered-order data"):
    st.dataframe(filtered.head(100), use_container_width=True)

st.caption("Zippto Night Owl | Data Analytics Dashboard")
