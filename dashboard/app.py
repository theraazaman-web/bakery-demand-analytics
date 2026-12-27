"""Bread Basket Analytics — Streamlit & Plotly interactive demand dashboard."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import compute_full_summary  # noqa: E402
from src.data_cleaning import WEEKDAY_ORDER, run_cleaning_pipeline  # noqa: E402
from src.download_data import download_breadbasket_csv  # noqa: E402

st.set_page_config(
    page_title="Bread Basket Analytics",
    page_icon="🥐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apple-inspired warm white, charcoal & subtle caramel styling
st.markdown(
    """
    <style>
      .stApp {
        background-color: #FAF7F2;
        color: #2B2A29;
      }
      [data-testid="stSidebar"] {
        background-color: #F4EFE6;
        border-right: 1px solid #E6DEC8;
      }
      .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E8E0D4;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(43, 42, 41, 0.04);
      }
      .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #7A7067;
        margin-bottom: 6px;
      }
      .kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #2B2A29;
        line-height: 1.15;
      }
      .kpi-sub {
        font-size: 0.78rem;
        color: #8C7E74;
        margin-top: 4px;
      }
      .insight-card {
        background: #FFFFFF;
        border-left: 4px solid #C67D3B;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        border-top: 1px solid #EAE3D8;
        border-right: 1px solid #EAE3D8;
        border-bottom: 1px solid #EAE3D8;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_cleaned_data() -> pd.DataFrame:
    raw_path = PROJECT_ROOT / "data" / "raw" / "BreadBasket_DMS.csv"
    processed_path = PROJECT_ROOT / "data" / "processed" / "cleaned_transactions.csv"
    if not processed_path.exists():
        if not raw_path.exists():
            download_breadbasket_csv(destination=raw_path)
        run_cleaning_pipeline(raw_path, processed_path)

    df = pd.read_csv(processed_path)
    df["weekday"] = pd.Categorical(df["weekday"], categories=WEEKDAY_ORDER, ordered=True)
    return df


df = load_cleaned_data()

# Sidebar Filters
st.sidebar.markdown("### Filters")
min_date = pd.to_datetime(df["date"]).min().date()
max_date = pd.to_datetime(df["date"]).max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

all_products = sorted(df["Item"].dropna().unique().tolist())
selected_products = st.sidebar.multiselect(
    "Products (leave empty for all)",
    options=all_products,
    default=[],
)

selected_weekdays = st.sidebar.multiselect(
    "Weekdays (leave empty for all)",
    options=WEEKDAY_ORDER,
    default=[],
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Source: The Bread Basket (Edinburgh, 2016–2017). "
    "Note: Dataset records item-line demand only; prices, costs, and stock counts are unavailable."
)

# Apply filters consistently
filtered = df.copy()
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_d, end_d = str(date_range[0]), str(date_range[1])
    filtered = filtered[(filtered["date"] >= start_d) & (filtered["date"] <= end_d)]

if selected_products:
    filtered = filtered[filtered["Item"].isin(selected_products)]

if selected_weekdays:
    filtered = filtered[filtered["weekday"].isin(selected_weekdays)]

# Header
st.markdown(
    "<p style='font-size:0.75rem;font-weight:700;letter-spacing:0.08em;color:#C67D3B;margin-bottom:2px;'>RETAIL INTELLIGENCE / DEMAND OVERVIEW</p>",
    unsafe_allow_html=True,
)
st.title("Bread Basket Analytics")
st.caption(
    f"Recorded item-line demand from {filtered['date'].min() if not filtered.empty else '—'} "
    f"to {filtered['date'].max() if not filtered.empty else '—'} · "
    "Demand-based metrics only (no revenue or inventory stock data in source CSV)."
)

if filtered.empty:
    st.warning("No transactions match your current filter selection. Adjust the date range, products, or weekdays.")
    st.stop()

summary = compute_full_summary(filtered)
kpis = summary["kpis"]

# KPI Row
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>Total Items</div>"
        f"<div class='kpi-value'>{kpis['total_items']:,}</div>"
        f"<div class='kpi-sub'>Proxy unit demand</div></div>",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>Transactions</div>"
        f"<div class='kpi-value'>{kpis['unique_transactions']:,}</div>"
        f"<div class='kpi-sub'>Distinct baskets</div></div>",
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>Products</div>"
        f"<div class='kpi-value'>{kpis['unique_products']:,}</div>"
        f"<div class='kpi-sub'>Unique SKUs</div></div>",
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>Avg. Basket Size</div>"
        f"<div class='kpi-value'>{kpis['avg_basket_size']:.2f}</div>"
        f"<div class='kpi-sub'>Items per transaction</div></div>",
        unsafe_allow_html=True,
    )
with c5:
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>Peak-Hour Share</div>"
        f"<div class='kpi-value'>{kpis['peak_10_14_share_pct']:.2f}%</div>"
        f"<div class='kpi-sub'>10:00–14:59 window</div></div>",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

tab_overview, tab_products, tab_time, tab_abc, tab_insights = st.tabs(
    ["Overview", "Product Analytics", "Time Analysis", "ABC Prioritization", "Business Insights"]
)

with tab_overview:
    left, right = st.columns(2)
    with left:
        top10 = summary["item_sales"].head(10).sort_values("units", ascending=True)
        fig_top = px.bar(
            top10,
            x="units",
            y="item",
            orientation="h",
            title="Top 10 Best-Selling Products",
            color_discrete_sequence=["#C67D3B"],
            text="units",
        )
        fig_top.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font_color="#2B2A29",
            yaxis_title="",
            xaxis_title="Recorded Item Units",
            margin=dict(l=10, r=20, t=48, b=20),
        )
        st.plotly_chart(fig_top, width="stretch")

    with right:
        hourly = summary["hourly"]
        hourly["band"] = hourly["hour"].map(
            lambda h: "Peak (10:00–14:59)" if h in (10, 11, 12, 13, 14) else "Off-Peak"
        )
        fig_hr = px.bar(
            hourly,
            x="hour",
            y="units",
            color="band",
            color_discrete_map={"Peak (10:00–14:59)": "#C67D3B", "Off-Peak": "#9E9187"},
            title="Hourly Demand Distribution",
        )
        fig_hr.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font_color="#2B2A29",
            xaxis_title="Hour of Day",
            yaxis_title="Recorded Units",
            legend_title="",
            margin=dict(l=10, r=20, t=48, b=20),
        )
        st.plotly_chart(fig_hr, width="stretch")

    st.download_button(
        label="Export Filtered Transactions CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_bakery_transactions.csv",
        mime="text/csv",
    )

with tab_products:
    c_left, c_right = st.columns([1.2, 1])
    with c_left:
        st.subheader("Product Demand Ranking")
        st.dataframe(
            summary["item_sales"].style.format({"share_pct": "{:.2f}%"}),
            width="stretch",
            height=400,
        )
    with c_right:
        st.subheader("Top Co-Purchased Product Pairs")
        if summary["pairs"].empty:
            st.info("Not enough multi-item transactions under current filters to compute pairs.")
        else:
            st.dataframe(
                summary["pairs"].style.format({"support_pct": "{:.2f}%"}),
                width="stretch",
                height=400,
            )

    b_col1, b_col2 = st.columns(2)
    with b_col1:
        fig_basket = px.bar(
            summary["baskets"].head(10),
            x="basket_size",
            y="transaction_count",
            title="Basket Size Distribution",
            color_discrete_sequence=["#2B2A29"],
        )
        fig_basket.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            xaxis_title="Items per Transaction",
            yaxis_title="Transactions",
        )
        st.plotly_chart(fig_basket, width="stretch")

    with b_col2:
        bottom10 = summary["item_sales"].tail(10)
        st.subheader("Lowest-Demand Products (Bottom 10)")
        st.dataframe(
            bottom10[["rank", "item", "units", "share_pct"]].style.format({"share_pct": "{:.3f}%"}),
            width="stretch",
        )

with tab_time:
    t1, t2 = st.columns(2)
    with t1:
        wd = summary["weekday"]
        fig_wd = px.bar(
            wd,
            x="weekday",
            y="avg_units_per_date",
            title="Average Demand per Recorded Date by Weekday",
            color_discrete_sequence=["#2B2A29"],
            hover_data=["units", "recorded_dates"],
        )
        fig_wd.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            xaxis_title="Weekday",
            yaxis_title="Avg. Units / Recorded Date",
        )
        st.plotly_chart(fig_wd, width="stretch")

    with t2:
        mon = summary["monthly"]
        fig_mon = px.line(
            mon,
            x="month",
            y="units",
            markers=True,
            title="Monthly Recorded Demand",
            color_discrete_sequence=["#C67D3B"],
            hover_data=["recorded_days", "is_partial_month"],
        )
        fig_mon.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            xaxis_title="Month",
            yaxis_title="Recorded Units",
        )
        st.plotly_chart(fig_mon, width="stretch")

    fig_hm = px.imshow(
        summary["heatmap"],
        color_continuous_scale="YlOrBr",
        title="Hour-by-Weekday Demand Heatmap",
        labels=dict(x="Hour of Day", y="Weekday", color="Units"),
    )
    fig_hm.update_layout(paper_bgcolor="#FFFFFF", font_color="#2B2A29")
    st.plotly_chart(fig_hm, width="stretch")

    st.subheader("Weekday vs. Weekend Summary")
    st.dataframe(
        summary["weekend_summary"].style.format({"avg_units_per_date": "{:.2f}"}),
        width="stretch",
    )

with tab_abc:
    abc_df = summary["abc"]
    st.info(
        "ABC classification is computed strictly on **unrounded cumulative item demand** "
        "(A: ≤ 80%, B: > 80%–95%, C: > 95%). Because the dataset contains no prices or costs, "
        "this reflects unit demand rather than inventory value or margin."
    )

    a_cnt = kpis["abc_a_count"]
    b_cnt = kpis["abc_b_count"]
    c_cnt = kpis["abc_c_count"]
    m1, m2, m3 = st.columns(3)
    m1.metric("A-Class Products (≤ 80% demand)", f"{a_cnt}")
    m2.metric("B-Class Products (80%–95%)", f"{b_cnt}")
    m3.metric("C-Class Products (> 95%)", f"{c_cnt}")

    top_abc = abc_df.head(30)
    fig_abc = go.Figure()
    fig_abc.add_trace(
        go.Bar(
            x=top_abc["item"],
            y=top_abc["units"],
            name="Units",
            marker_color=[
                "#C67D3B" if c == "A" else ("#E3B27E" if c == "B" else "#9E9187")
                for c in top_abc["abc_class"]
            ],
        )
    )
    fig_abc.add_trace(
        go.Scatter(
            x=top_abc["item"],
            y=top_abc["cumulative_pct_unrounded"],
            name="Cumulative %",
            yaxis="y2",
            line=dict(color="#2B2A29", width=2),
        )
    )
    fig_abc.update_layout(
        title="Demand ABC Pareto Chart (Top 30 Products)",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        yaxis=dict(title="Units"),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 105]),
        margin=dict(l=20, r=20, t=48, b=80),
    )
    st.plotly_chart(fig_abc, width="stretch")

    st.dataframe(
        abc_df[["rank", "item", "units", "share_pct", "cumulative_pct", "abc_class"]].style.format(
            {"share_pct": "{:.2f}%", "cumulative_pct": "{:.2f}%"}
        ),
        width="stretch",
    )
    st.download_button(
        label="Export ABC Classification CSV",
        data=abc_df.to_csv(index=False).encode("utf-8"),
        file_name="abc_classification.csv",
        mime="text/csv",
    )

with tab_insights:
    top_prod = summary["item_sales"].iloc[0]
    second_prod = summary["item_sales"].iloc[1] if len(summary["item_sales"]) > 1 else None
    peak_wd = summary["weekday"].sort_values("avg_units_per_date", ascending=False).iloc[0]

    st.markdown(
        f"<div class='insight-card'><strong>01 — Core Demand Drivers:</strong> "
        f"<strong>{top_prod['item']}</strong> ({int(top_prod['units']):,} units, {top_prod['share_pct']:.2f}% share)"
        + (
            f" and <strong>{second_prod['item']}</strong> ({int(second_prod['units']):,} units, {second_prod['share_pct']:.2f}% share)"
            if second_prod is not None
            else ""
        )
        + " lead recorded item demand.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='insight-card'><strong>02 — Late-Morning &amp; Midday Peak:</strong> "
        f"Hours 10:00–14:59 account for <strong>{kpis['peak_10_14_units']:,}</strong> items "
        f"(<strong>{kpis['peak_10_14_share_pct']:.2f}%</strong> of filtered demand).</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='insight-card'><strong>03 — Priority Monitoring (ABC):</strong> "
        f"<strong>{kpis['abc_a_count']}</strong> A-class items drive up to 80% of unit demand while "
        f"the highest average daily demand occurs on <strong>{peak_wd['weekday']}</strong> "
        f"({peak_wd['avg_units_per_date']:.1f} units/recorded day).</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='insight-card'><strong>Analytical Limitation:</strong> "
        "This dataset records transaction timestamps and item names only. It does not include prices, "
        "COGS, profit margins, waste logs, or stock-on-hand counts; therefore all findings represent unit demand.</div>",
        unsafe_allow_html=True,
    )
