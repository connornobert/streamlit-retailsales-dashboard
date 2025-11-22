
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Executive Summary (Replica)", layout="wide")

# ---------- LOAD DATA ----------
DATA_PATH = Path(__file__).parent / "data" / "sample_sales_data.csv"
df = pd.read_csv(DATA_PATH)

# Basic derived fields
weekly = (
    df.groupby("week_label")
    .agg(
        units_target=("units_target", "sum"),
        units_actual=("units_actual", "sum"),
        revenue_target=("revenue_target", "sum"),
        revenue_actual=("revenue_actual", "sum"),
    )
    .reset_index()
)

weekly["units_pct_to_target"] = weekly["units_actual"] / weekly["units_target"] * 100
weekly["revenue_pct_to_target"] = weekly["revenue_actual"] / weekly["revenue_target"] * 100

# Region & tier summaries for "RSA trainings" style charts
region_summary = (
    df.groupby("region")
    .agg(units=("units_actual", "sum"))
    .reset_index()
)
# Fake a "training goal" as 5% of units and actual around 80–110% of that
region_summary["training_goal"] = np.round(region_summary["units"] * 0.05).astype(int)
region_summary["training_actual"] = (
    region_summary["training_goal"] * np.random.uniform(0.8, 1.1, len(region_summary))
).astype(int)

tier_summary = (
    df.groupby("store_tier")
    .agg(units=("units_actual", "sum"))
    .reset_index()
)
tier_summary["training_goal"] = np.round(tier_summary["units"] * 0.05).astype(int)
tier_summary["training_actual"] = (
    tier_summary["training_goal"] * np.random.uniform(0.75, 1.15, len(tier_summary))
).astype(int)

# Device type breakout
device_summary = (
    df.groupby("device_type")
    .agg(
        units_target=("units_target", "sum"),
        units_actual=("units_actual", "sum"),
        revenue_target=("revenue_target", "sum"),
        revenue_actual=("revenue_actual", "sum"),
    )
    .reset_index()
)
device_summary["units_pct"] = (
    device_summary["units_actual"] / device_summary["units_target"] * 100
)
device_summary["revenue_pct"] = (
    device_summary["revenue_actual"] / device_summary["revenue_target"] * 100
)

# ---------- TOP HEADER ----------
st.markdown("### Executive Summary Dashboard (Replica Layout)")

st.markdown("#### Device Type Breakout")
top_cols = st.columns(len(device_summary))
for col, (_, row) in zip(top_cols, device_summary.iterrows()):
    with col:
        st.markdown(f"**{row['device_type']}**")
        st.metric("Units % to Target", f"{row['units_pct']:.1f}%")
        st.metric("Revenue % to Target", f"{row['revenue_pct']:.1f}%")

st.markdown("---")

# ---------- KPI ROW ----------
st.markdown("#### Overall Performance | All Devices")

total_units_actual = int(weekly["units_actual"].sum())
total_units_target = int(weekly["units_target"].sum())
total_revenue_actual = weekly["revenue_actual"].sum()
total_revenue_target = weekly["revenue_target"].sum()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Units Actual", f"{total_units_actual:,}")
    st.metric("Units Target", f"{total_units_target:,}")

with col2:
    units_pct = total_units_actual / total_units_target * 100
    st.metric("Units A/R %", f"{units_pct:.1f}%")

with col3:
    st.metric("Revenue Actual", f"${total_revenue_actual:,.0f}")
    st.metric("Revenue Target", f"${total_revenue_target:,.0f}")

with col4:
    rev_pct = total_revenue_actual / total_revenue_target * 100
    st.metric("Revenue A/R %", f"{rev_pct:.1f}%")

st.markdown("---")

# ---------- AREA + LINE CHARTS ----------
st.markdown("#### Weekly Trend – Units vs Target")

area_fig = px.area(
    weekly,
    x="week_label",
    y=["units_target", "units_actual"],
    labels={"value": "Units", "variable": ""},
    title="Overall Units – Target vs Actual",
)
st.plotly_chart(area_fig, use_container_width=True)

col_left, col_right = st.columns(2)

with col_left:
    line_units = px.line(
        weekly,
        x="week_label",
        y="units_actual",
        markers=True,
        title="Weekly Units Actual",
    )
    st.plotly_chart(line_units, use_container_width=True)

with col_right:
    line_rev = px.line(
        weekly,
        x="week_label",
        y="revenue_actual",
        markers=True,
        title="Weekly Revenue Actual",
    )
    st.plotly_chart(line_rev, use_container_width=True)

st.markdown("---")

# ---------- RSA / TRAINING STYLE BARS ----------
st.markdown("#### RSA Trainings – Goal vs Actual (Region & Store Tier)")

col_r, col_t = st.columns(2)

with col_r:
    fig_region = px.bar(
        region_summary,
        x="region",
        y=["training_goal", "training_actual"],
        barmode="group",
        title="Goal vs Actual – by Region",
        labels={"value": "Count", "region": "Region", "variable": ""},
    )
    st.plotly_chart(fig_region, use_container_width=True)

with col_t:
    fig_tier = px.bar(
        tier_summary,
        x="store_tier",
        y=["training_goal", "training_actual"],
        barmode="group",
        title="Goal vs Actual – by Store Tier",
        labels={"value": "Count", "store_tier": "Tier", "variable": ""},
    )
    st.plotly_chart(fig_tier, use_container_width=True)

st.markdown(
    "_This page is designed to roughly mirror the executive summary layout from a "
    "static dashboard, using fully synthetic demo data._"
)
