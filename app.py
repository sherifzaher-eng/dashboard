"""Executive BI Dashboard - Egypt Retail Sales (BIDM Assignment 3)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "retail_sales.csv"  # relative, no local paths
CURRENCY = "EGP"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def fmt_money(x: float) -> str:
    return f"{CURRENCY} {x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"{CURRENCY} {x:,.0f}"


def pct_delta(cur: float, prev: float):
    return None if prev in (0, None) or pd.isna(prev) else f"{(cur - prev) / abs(prev):+.1%}"


def kpis(d: pd.DataFrame) -> dict:
    rev, prof = d["revenue_egp"].sum(), d["profit_egp"].sum()
    n = d["order_id"].nunique()
    return {"rev": rev, "profit": prof, "margin": prof / rev if rev else 0.0,
            "orders": n, "aov": rev / n if n else 0.0}


df = load_data(DATA_PATH)

# ---------------------------------------------------------------- Sidebar filters
st.sidebar.header("🔎 Filters")
min_d, max_d = df["order_date"].min().date(), df["order_date"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
branches = st.sidebar.multiselect("Branch", sorted(df["branch"].unique()), default=sorted(df["branch"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
segments = st.sidebar.multiselect("Customer segment", sorted(df["segment"].unique()), default=sorted(df["segment"].unique()))
margin_target = st.sidebar.slider("Profit margin target (%)", 5, 40, 20) / 100

if not (isinstance(date_range, tuple) and len(date_range) == 2):
    st.info("Select both a start and an end date to continue.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base = df[df["branch"].isin(branches) & df["category"].isin(categories) & df["segment"].isin(segments)]
cur = base[(base["order_date"] >= start) & (base["order_date"] <= end)]

# Empty-state handling
if cur.empty:
    st.title("📊 Executive Retail BI Dashboard")
    st.warning("No data matches the current filters. Widen the date range or select more branches, categories or segments.")
    st.stop()

# Previous period of equal length, immediately before the selected window
span = end - start
prev = base[(base["order_date"] >= start - span - pd.Timedelta(days=1)) & (base["order_date"] < start)]

# ---------------------------------------------------------------- Header & KPIs
st.title("📊 Executive Retail BI Dashboard")
st.caption(f"{start:%d %b %Y} → {end:%d %b %Y} • {len(cur):,} orders • deltas compare with the previous period of equal length")

k, p = kpis(cur), kpis(prev) if not prev.empty else None
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", fmt_money(k["rev"]), pct_delta(k["rev"], p["rev"]) if p else None)
c2.metric("Profit", fmt_money(k["profit"]), pct_delta(k["profit"], p["profit"]) if p else None)
c3.metric("Profit margin", f"{k['margin']:.1%}", f"{(k['margin'] - margin_target) * 100:+.1f} pp vs target")
c4.metric("Orders", f"{k['orders']:,}", pct_delta(k["orders"], p["orders"]) if p else None)
c5.metric("Avg order value", fmt_money(k["aov"]), pct_delta(k["aov"], p["aov"]) if p else None)

# ---------------------------------------------------------------- Automated insight
by_branch = cur.groupby("branch").agg(rev=("revenue_egp", "sum"), profit=("profit_egp", "sum"))
by_branch["margin"] = by_branch["profit"] / by_branch["rev"]
by_cat = cur.groupby("category").agg(rev=("revenue_egp", "sum"), profit=("profit_egp", "sum"))
by_cat["margin"] = by_cat["profit"] / by_cat["rev"]
top_b, low_m = by_branch["rev"].idxmax(), by_cat["margin"].idxmin()
share = by_branch.loc[top_b, "rev"] / k["rev"]
heavy = cur[cur["discount"] >= 0.20]
heavy_margin = heavy["profit_egp"].sum() / heavy["revenue_egp"].sum() if len(heavy) and heavy["revenue_egp"].sum() else None
insight = (f"**{top_b}** drives {share:.0%} of revenue. **{low_m}** has the thinnest margin "
           f"({by_cat.loc[low_m, 'margin']:.1%}). Overall margin is "
           f"{'above' if k['margin'] >= margin_target else 'below'} the {margin_target:.0%} target.")
if heavy_margin is not None:
    insight += f" Orders discounted 20%+ earn only {heavy_margin:.1%} margin."
st.success("💡 **Automated insight:** " + insight)

# ---------------------------------------------------------------- Visuals
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trend", "🏬 Comparison", "🔗 Relationship", "🧭 Drill-down"])

with tab1:
    m = cur.groupby("month").agg(rev=("revenue_egp", "sum"), profit=("profit_egp", "sum")).reset_index()
    m["margin"] = m["profit"] / m["rev"]
    fig = go.Figure()
    fig.add_bar(x=m["month"], y=m["rev"], name="Revenue", marker_color="#3b82f6")
    fig.add_scatter(x=m["month"], y=m["margin"], name="Margin %", yaxis="y2", mode="lines+markers", line=dict(color="#f59e0b"))
    fig.add_hline(y=margin_target, yref="y2", line_dash="dot", line_color="#ef4444", annotation_text="Target")
    fig.update_layout(title="Monthly revenue and profit margin", yaxis=dict(title=f"Revenue ({CURRENCY})"),
                      yaxis2=dict(title="Margin", overlaying="y", side="right", tickformat=".0%"),
                      legend=dict(orientation="h", y=-0.2), hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    dim = st.radio("Compare by", ["branch", "category", "segment"], horizontal=True)
    g = cur.groupby(dim).agg(rev=("revenue_egp", "sum"), profit=("profit_egp", "sum")).reset_index()
    g["margin"] = g["profit"] / g["rev"]
    g = g.sort_values("rev")
    fig = px.bar(g, x="rev", y=dim, orientation="h", color="margin", color_continuous_scale="RdYlGn",
                 labels={"rev": f"Revenue ({CURRENCY})", "margin": "Margin"}, title=f"Revenue by {dim} (colour = margin)")
    fig.update_coloraxes(colorbar_tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    s = cur.groupby(["branch", "category"]).agg(rev=("revenue_egp", "sum"), profit=("profit_egp", "sum"),
                                                 disc=("discount", "mean"), csat=("csat", "mean")).reset_index()
    s["margin"] = s["profit"] / s["rev"]
    try:
        fig = px.scatter(s, x="disc", y="margin", size="rev", color="category", hover_name="branch",
                         trendline="ols", trendline_scope="overall", trendline_color_override="#94a3b8",
                         labels={"disc": "Average discount", "margin": "Profit margin"},
                         title="Do deeper discounts erode margin? (bubble = revenue, line = OLS fit)")
    except Exception:  # statsmodels missing -> still show scatter
        fig = px.scatter(s, x="disc", y="margin", size="rev", color="category", hover_name="branch")
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    fig = px.treemap(cur, path=[px.Constant("All"), "branch", "category", "segment"], values="revenue_egp",
                     color="profit_egp", color_continuous_scale="RdYlGn", title="Click to drill down: branch → category → segment")
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------- Export
st.divider()
st.download_button("⬇️ Download filtered data (CSV)", cur.drop(columns=["month"]).to_csv(index=False).encode("utf-8"),
                   file_name="filtered_retail_sales.csv", mime="text/csv")
with st.expander("Preview filtered data"):
    st.dataframe(cur.drop(columns=["month"]).head(200), use_container_width=True, hide_index=True)
