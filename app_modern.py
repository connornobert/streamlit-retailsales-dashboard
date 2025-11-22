
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

# Helper function to format numbers
def format_number(value, use_millions=False):
    if use_millions:
        return f"{value/1_000_000:,.0f}M"
    else:
        return f"{value:,.0f}"

st.set_page_config(
    page_title="Retail Performance Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "sample_sales_data.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["week_start"] = pd.to_datetime(df["week_start"])
    return df

df = load_data()

# ---------- SIDEBAR ----------
st.sidebar.title("Filters")

weeks = sorted(df["week_label"].unique())
regions = sorted(df["region"].unique())
tiers = sorted(df["store_tier"].unique())
devices = sorted(df["device_type"].unique())

# Week filter with select all option
all_weeks = st.sidebar.checkbox("All Weeks", value=True)
if all_weeks:
    selected_weeks = weeks
else:
    selected_weeks = st.sidebar.multiselect("Select Weeks", weeks, default=weeks)

# Region filter with select all option
all_regions = st.sidebar.checkbox("All Regions", value=True)
if all_regions:
    selected_regions = regions
else:
    selected_regions = st.sidebar.multiselect("Select Regions", regions, default=regions)

# Store Tier filter with select all option
all_tiers = st.sidebar.checkbox("All Store Tiers", value=True)
if all_tiers:
    selected_tiers = tiers
else:
    selected_tiers = st.sidebar.multiselect("Select Store Tiers", tiers, default=tiers)

# Device Type filter with select all option
all_devices = st.sidebar.checkbox("All Device Types", value=True)
if all_devices:
    selected_devices = devices
else:
    selected_devices = st.sidebar.multiselect("Select Device Types", devices, default=devices)

# Apply filters
filtered = df[df["week_label"].isin(selected_weeks)]
if not all_regions:
    filtered = filtered[filtered["region"].isin(selected_regions)]
else:
    filtered = filtered[filtered["region"].isin(regions)]
if not all_tiers:
    filtered = filtered[filtered["store_tier"].isin(selected_tiers)]
else:
    filtered = filtered[filtered["store_tier"].isin(tiers)]
if not all_devices:
    filtered = filtered[filtered["device_type"].isin(selected_devices)]
else:
    filtered = filtered[filtered["device_type"].isin(devices)]

# ---------- HIGH-LEVEL STATS ----------
st.title("Retail Performance Analytics Dashboard")

st.caption(
    "Fully synthetic demo data showcasing an executive-style sales & training dashboard."
)

agg = (
    filtered.groupby("week_label")
    .agg(
        units_target=("units_target", "sum"),
        units_actual=("units_actual", "sum"),
        revenue_target=("revenue_target", "sum"),
        revenue_actual=("revenue_actual", "sum"),
    )
    .reset_index()
)

if agg.empty:
    st.warning("No data for the current filter selection. Try expanding your filters.")
    st.stop()

# Calculate percentage to target for use in charts
agg["units_pct_to_target"] = agg["units_actual"] / agg["units_target"] * 100
agg["revenue_pct_to_target"] = agg["revenue_actual"] / agg["revenue_target"] * 100

# Calculate all-time totals
total_units_actual = int(agg["units_actual"].sum())
total_units_target = int(agg["units_target"].sum())
total_revenue_actual = agg["revenue_actual"].sum()
total_revenue_target = agg["revenue_target"].sum()
total_units_pct = total_units_actual / total_units_target * 100 if total_units_target else 0
total_rev_pct = total_revenue_actual / total_revenue_target * 100 if total_revenue_target else 0

# All-Time Performance KPIs
st.markdown("#### All-Time Performance")
at_col1, at_col2, at_col3, at_col4, at_col5, at_col6 = st.columns(6)

with at_col1:
    st.metric("Units Actual", f"{total_units_actual:,}")
with at_col2:
    st.metric("Units Target", f"{total_units_target:,}")
with at_col3:
    st.metric("Units % to Target", f"{total_units_pct:.1f}%")
with at_col4:
    st.metric("Revenue Actual", f"${total_revenue_actual / 1_000_000:.2f}M")
with at_col5:
    st.metric("Revenue Target", f"${total_revenue_target / 1_000_000:.2f}M")
with at_col6:
    st.metric("Revenue % to Target", f"{total_rev_pct:.1f}%")

st.markdown("---")

# Split data into current and previous periods for comparison
st.markdown("#### Week-over-Week Performance")

if len(agg) >= 2:
    # Use the last available week as current, second-to-last as previous
    current_period = agg.iloc[-1]
    previous_period = agg.iloc[-2]
    
    current_week = current_period["week_label"]
    previous_week = previous_period["week_label"]
    
    current_units_actual = int(current_period["units_actual"])
    prev_units_actual = int(previous_period["units_actual"])
    current_revenue_actual = current_period["revenue_actual"]
    prev_revenue_actual = previous_period["revenue_actual"]
    
    current_units_target = int(current_period["units_target"])
    prev_units_target = int(previous_period["units_target"])
    current_revenue_target = current_period["revenue_target"]
    prev_revenue_target = previous_period["revenue_target"]
    
    units_actual_delta = current_units_actual - prev_units_actual
    revenue_actual_delta = current_revenue_actual - prev_revenue_actual
    units_target_delta = current_units_target - prev_units_target
    revenue_target_delta = current_revenue_target - prev_revenue_target
    
    units_pct = current_units_actual / current_units_target * 100 if current_units_target else 0
    prev_units_pct = prev_units_actual / prev_units_target * 100 if prev_units_target else 0
    units_pct_delta = units_pct - prev_units_pct
    
    rev_pct = current_revenue_actual / current_revenue_target * 100 if current_revenue_target else 0
    prev_rev_pct = prev_revenue_actual / prev_revenue_target * 100 if prev_revenue_target else 0
    rev_pct_delta = rev_pct - prev_rev_pct
else:
    # Fallback to totals if not enough data for comparison
    current_week = agg.iloc[0]["week_label"] if len(agg) > 0 else "N/A"
    previous_week = None
    current_units_actual = int(agg["units_actual"].sum())
    current_revenue_actual = agg["revenue_actual"].sum()
    current_units_target = int(agg["units_target"].sum())
    current_revenue_target = agg["revenue_target"].sum()
    units_actual_delta = None
    revenue_actual_delta = None
    units_target_delta = None
    revenue_target_delta = None
    units_pct = current_units_actual / current_units_target * 100 if current_units_target else 0
    rev_pct = current_revenue_actual / current_revenue_target * 100 if current_revenue_target else 0
    units_pct_delta = None
    rev_pct_delta = None

wow_col1, wow_col2, wow_col3, wow_col4, wow_col5, wow_col6 = st.columns(6)

with wow_col1:
    st.metric(f"Units Actual ({current_week})", f"{current_units_actual:,}", 
              delta=f"{units_actual_delta:,}" if units_actual_delta is not None else None,
              delta_color="normal")

with wow_col2:
    st.metric(f"Units Target ({current_week})", f"{current_units_target:,}",
              delta=f"{units_target_delta:,}" if units_target_delta is not None else None,
              delta_color="off")

with wow_col3:
    st.metric(f"Units Achievement ({current_week})", f"{units_pct:.1f}%",
              delta=f"{units_pct_delta:.1f}%" if units_pct_delta is not None else None,
              delta_color="normal")

with wow_col4:
    st.metric(f"Revenue Actual ({current_week})", f"${current_revenue_actual:,.0f}",
              delta=f"${revenue_actual_delta:,.0f}" if revenue_actual_delta is not None else None,
              delta_color="normal")

with wow_col5:
    st.metric(f"Revenue Target ({current_week})", f"${current_revenue_target:,.0f}",
              delta=f"${revenue_target_delta:,.0f}" if revenue_target_delta is not None else None,
              delta_color="off")

with wow_col6:
    st.metric(f"Revenue Achievement ({current_week})", f"{rev_pct:.1f}%",
              delta=f"{rev_pct_delta:.1f}%" if rev_pct_delta is not None else None,
              delta_color="normal")

st.markdown("---")

# ---------- TABS ----------
tab_overview, tab_devices, tab_geo, tab_data = st.tabs(
    ["Overview", "Device Mix", "Region & Tier", "Raw Data"]
)

# ----- OVERVIEW TAB -----
with tab_overview:
    # Calculate running totals
    agg_sorted = agg.sort_values("week_label")
    agg_sorted["units_target_cumsum"] = agg_sorted["units_target"].cumsum()
    agg_sorted["units_actual_cumsum"] = agg_sorted["units_actual"].cumsum()
    agg_sorted["revenue_target_cumsum"] = agg_sorted["revenue_target"].cumsum()
    agg_sorted["revenue_actual_cumsum"] = agg_sorted["revenue_actual"].cumsum()
    
    col_rt1, col_rt2 = st.columns(2)
    
    with col_rt1:
        fig_units_rt = px.line(
            agg_sorted,
            x="week_label",
            y=["units_target_cumsum", "units_actual_cumsum"],
            markers=True,
            labels={"value": "Units", "variable": ""},
            title="Units Running Total – Target vs Actual",
            color_discrete_map={"units_target_cumsum": "#9CA3AF", "units_actual_cumsum": "#1E3A8A"}
        )
        # Update legend names
        fig_units_rt.for_each_trace(lambda t: t.update(name="Target" if "target" in t.name else "Actual"))
        
        for trace in fig_units_rt.data:
            if "target" in trace.name.lower():
                trace.text = [format_number(x) for x in agg_sorted["units_target_cumsum"]]
            else:
                trace.text = [format_number(x) for x in agg_sorted["units_actual_cumsum"]]
            trace.textposition = "top center"
            trace.mode = "lines+markers+text"
        st.plotly_chart(fig_units_rt, use_container_width=True)
    
    with col_rt2:
        fig_rev_rt = px.line(
            agg_sorted,
            x="week_label",
            y=["revenue_target_cumsum", "revenue_actual_cumsum"],
            markers=True,
            labels={"value": "Revenue", "variable": ""},
            title="Revenue Running Total – Target vs Actual",
            color_discrete_map={"revenue_target_cumsum": "#9CA3AF", "revenue_actual_cumsum": "#1E3A8A"}
        )
        # Update legend names
        fig_rev_rt.for_each_trace(lambda t: t.update(name="Target" if "target" in t.name else "Actual"))
        
        for trace in fig_rev_rt.data:
            if "target" in trace.name.lower():
                trace.text = [format_number(x, use_millions=True) for x in agg_sorted["revenue_target_cumsum"]]
            else:
                trace.text = [format_number(x, use_millions=True) for x in agg_sorted["revenue_actual_cumsum"]]
            trace.textposition = "top center"
            trace.mode = "lines+markers+text"
        st.plotly_chart(fig_rev_rt, use_container_width=True)

    st.markdown("---")

    st.markdown("#### Weekly Achievement %")

    fig_pct = px.bar(
        agg,
        x="week_label",
        y=["units_pct_to_target", "revenue_pct_to_target"],
        barmode="group",
        labels={"value": "% to Target", "variable": ""},
        title="% to Target by Week",
    )
    for trace in fig_pct.data:
        if trace.name == "units_pct_to_target":
            trace.text = [f"{x:.1f}%" for x in agg["units_pct_to_target"]]
        elif trace.name == "revenue_pct_to_target":
            trace.text = [f"{x:.1f}%" for x in agg["revenue_pct_to_target"]]
        trace.textposition = "outside"
    fig_pct.update_yaxes(rangemode="tozero", automargin=True)
    st.plotly_chart(fig_pct, use_container_width=True)

    col_a, col_b = st.columns(2)

    with col_a:
        # Create combo chart with bars and line
        fig_units = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Add bars for target and actual
        fig_units.add_trace(
            go.Bar(name="Target", x=agg["week_label"], y=agg["units_target"],
                   text=[format_number(x) for x in agg["units_target"]],
                   textposition="outside", marker_color="#9CA3AF"),
            secondary_y=False
        )
        fig_units.add_trace(
            go.Bar(name="Actual", x=agg["week_label"], y=agg["units_actual"],
                   text=[format_number(x) for x in agg["units_actual"]],
                   textposition="outside", marker_color="#1E3A8A"),
            secondary_y=False
        )
        
        # Add line for % to target
        fig_units.add_trace(
            go.Scatter(name="% to Target", x=agg["week_label"], y=agg["units_pct_to_target"],
                      mode="lines+markers+text", line=dict(color="#00CC96", width=2),
                      text=[f"{x:.1f}%" for x in agg["units_pct_to_target"]],
                      textposition="top center", marker=dict(size=8)),
            secondary_y=True
        )
        
        fig_units.update_xaxes(title_text="")
        fig_units.update_yaxes(title_text="Units", secondary_y=False)
        fig_units.update_yaxes(title_text="% to Target", secondary_y=True)
        fig_units.update_layout(title="Units – Target vs Actual with % Achievement", 
                               barmode="group", hovermode="x unified")
        st.plotly_chart(fig_units, use_container_width=True)

    with col_b:
        fig_rev = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Add bars for target and actual
        fig_rev.add_trace(
            go.Bar(name="Target", x=agg["week_label"], y=agg["revenue_target"],
                   text=[format_number(x, use_millions=True) for x in agg["revenue_target"]],
                   textposition="outside", marker_color="#9CA3AF"),
            secondary_y=False
        )
        fig_rev.add_trace(
            go.Bar(name="Actual", x=agg["week_label"], y=agg["revenue_actual"],
                   text=[format_number(x, use_millions=True) for x in agg["revenue_actual"]],
                   textposition="outside", marker_color="#1E3A8A"),
            secondary_y=False
        )
        
        # Add line for % to target
        fig_rev.add_trace(
            go.Scatter(name="% to Target", x=agg["week_label"], y=agg["revenue_pct_to_target"],
                      mode="lines+markers+text", line=dict(color="#00CC96", width=2),
                      text=[f"{x:.1f}%" for x in agg["revenue_pct_to_target"]],
                      textposition="top center", marker=dict(size=8)),
            secondary_y=True
        )
        
        fig_rev.update_xaxes(title_text="")
        fig_rev.update_yaxes(title_text="Revenue", secondary_y=False)
        fig_rev.update_yaxes(title_text="% to Target", secondary_y=True)
        fig_rev.update_layout(title="Revenue – Target vs Actual with % Achievement", 
                             barmode="group", hovermode="x unified")
        st.plotly_chart(fig_rev, use_container_width=True)

    st.markdown("---")

    st.markdown("#### Region & Store Tier Achievement %")

    # Create pivot table for region x store tier performance
    region_tier_group = (
        filtered.groupby(["region", "store_tier"])
        .agg(
            units_target=("units_target", "sum"),
            units_actual=("units_actual", "sum"),
            revenue_target=("revenue_target", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )
    region_tier_group["units_pct_to_target"] = (
        region_tier_group["units_actual"] / region_tier_group["units_target"] * 100
    )
    region_tier_group["revenue_pct_to_target"] = (
        region_tier_group["revenue_actual"] / region_tier_group["revenue_target"] * 100
    )

    # Create pivot tables for heatmap
    units_pivot = region_tier_group.pivot(
        index="store_tier", columns="region", values="units_pct_to_target"
    )
    revenue_pivot = region_tier_group.pivot(
        index="store_tier", columns="region", values="revenue_pct_to_target"
    )

    col_heat1, col_heat2 = st.columns(2)

    with col_heat1:
        # Units heatmap
        fig_units_heat = px.imshow(
            units_pivot,
            labels=dict(x="Region", y="Store Tier", color="% to Target"),
            color_continuous_scale=["#d9534f", "#f0ad4e", "#5cb85c"],
            aspect="auto",
            title="Units % to Target by Region & Store Tier",
            text_auto=".1f",
        )
        fig_units_heat.update_traces(
            text=[[f"{val:.1f}%" for val in row] for row in units_pivot.values],
            texttemplate="%{text}"
        )
        fig_units_heat.update_xaxes(side="bottom")
        st.plotly_chart(fig_units_heat, use_container_width=True)

    with col_heat2:
        # Revenue heatmap
        fig_rev_heat = px.imshow(
            revenue_pivot,
            labels=dict(x="Region", y="Store Tier", color="% to Target"),
            color_continuous_scale=["#d9534f", "#f0ad4e", "#5cb85c"],
            aspect="auto",
            title="Revenue % to Target by Region & Store Tier",
            text_auto=".1f",
        )
        fig_rev_heat.update_traces(
            text=[[f"{val:.1f}%" for val in row] for row in revenue_pivot.values],
            texttemplate="%{text}"
        )
        fig_rev_heat.update_xaxes(side="bottom")
        st.plotly_chart(fig_rev_heat, use_container_width=True)

# ----- DEVICE MIX TAB -----
with tab_devices:
    st.subheader("Device Type Performance")

    dev_group = (
        filtered.groupby("device_type")
        .agg(
            units_target=("units_target", "sum"),
            units_actual=("units_actual", "sum"),
            revenue_target=("revenue_target", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )
    dev_group["units_pct_to_target"] = (
        dev_group["units_actual"] / dev_group["units_target"] * 100
    )
    dev_group["revenue_pct_to_target"] = (
        dev_group["revenue_actual"] / dev_group["revenue_target"] * 100
    )

    c1, c2 = st.columns(2)
    with c1:
        fig_units_dev = px.pie(
            dev_group,
            values="units_actual",
            names="device_type",
            title="Units by Device Type",
        )
        fig_units_dev.update_traces(textposition="inside", textinfo="percent+label+value",
                                     texttemplate="%{label}<br>%{value:,.0f}<br>(%{percent})")
        st.plotly_chart(fig_units_dev, use_container_width=True)

    with c2:
        fig_rev_dev = px.pie(
            dev_group,
            values="revenue_actual",
            names="device_type",
            title="Revenue by Device Type",
        )
        fig_rev_dev.update_traces(textposition="inside", textinfo="percent+label+value",
                                   texttemplate="%{label}<br>%{value:,.0f}<br>(%{percent})")
        st.plotly_chart(fig_rev_dev, use_container_width=True)

    # Line charts for % to Target by Week
    c3, c4 = st.columns(2)
    
    # Group by week and device for % to target
    week_device_pct = (
        filtered.groupby(["week_label", "device_type"])
        .agg(
            units_target=("units_target", "sum"),
            units_actual=("units_actual", "sum"),
            revenue_target=("revenue_target", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )
    week_device_pct["units_pct_to_target"] = (
        week_device_pct["units_actual"] / week_device_pct["units_target"] * 100
    )
    week_device_pct["revenue_pct_to_target"] = (
        week_device_pct["revenue_actual"] / week_device_pct["revenue_target"] * 100
    )
    
    with c3:
        st.markdown("**Units % to Target by Week & Device**")
        st.caption("Hover to see values")
        fig_units_pct_line = px.line(
            week_device_pct,
            x="week_label",
            y="units_pct_to_target",
            color="device_type",
            markers=True,
            labels={"units_pct_to_target": "% to Target", "week_label": "Week"}
        )
        st.plotly_chart(fig_units_pct_line, use_container_width=True)
    
    with c4:
        st.markdown("**Revenue % to Target by Week & Device**")
        st.caption("Hover to see values")
        fig_rev_pct_line = px.line(
            week_device_pct,
            x="week_label",
            y="revenue_pct_to_target",
            color="device_type",
            markers=True,
            labels={"revenue_pct_to_target": "% to Target", "week_label": "Week"}
        )
        st.plotly_chart(fig_rev_pct_line, use_container_width=True)

    st.markdown("#### Device Performance by Week")

    # Group by week and device type
    week_device_group = (
        filtered.groupby(["week_label", "device_type"])
        .agg(
            units_actual=("units_actual", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )

    c3, c4 = st.columns(2)
    with c3:
        fig_units_week_dev = px.bar(
            week_device_group,
            x="week_label",
            y="units_actual",
            color="device_type",
            title="Units by Week & Device Type",
            barmode="stack",
        )
        # Add data labels with comma separator formatting
        for trace in fig_units_week_dev.data:
            device_data = week_device_group[week_device_group["device_type"] == trace.name]
            trace.text = [format_number(val) for val in device_data["units_actual"]]
            trace.textposition = "inside"
        fig_units_week_dev.update_yaxes(rangemode="tozero", automargin=True)
        st.plotly_chart(fig_units_week_dev, use_container_width=True)

    with c4:
        fig_rev_week_dev = px.bar(
            week_device_group,
            x="week_label",
            y="revenue_actual",
            color="device_type",
            title="Revenue by Week & Device Type",
            barmode="stack",
        )
        # Add data labels with millions formatting
        for trace in fig_rev_week_dev.data:
            device_data = week_device_group[week_device_group["device_type"] == trace.name]
            trace.text = [f"{val/1_000_000:.1f}M" for val in device_data["revenue_actual"]]
            trace.textposition = "inside"
        fig_rev_week_dev.update_yaxes(rangemode="tozero", automargin=True)
        st.plotly_chart(fig_rev_week_dev, use_container_width=True)

    st.markdown("##### % to Target by Device Type")
    st.dataframe(
        dev_group[
            [
                "device_type",
                "units_pct_to_target",
                "revenue_pct_to_target",
            ]
        ].style.format({"units_pct_to_target": "{:.1f}%", "revenue_pct_to_target": "{:.1f}%"}),
        use_container_width=True,
    )

# ----- REGION & TIER TAB -----
with tab_geo:
    st.subheader("Region & Store Tier Performance")

    region_group = (
        filtered.groupby("region")
        .agg(
            units_actual=("units_actual", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )

    tier_group = (
        filtered.groupby("store_tier")
        .agg(
            units_actual=("units_actual", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )

    # Group by region and store tier for stacked bars
    region_tier_detail = (
        filtered.groupby(["region", "store_tier"])
        .agg(
            units_actual=("units_actual", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )
    
    # Define ordinal color scheme for store tiers (A=darkest, D=lightest)
    tier_colors = {
        "A": "#1E3A8A",  # Dark navy (highest tier)
        "B": "#3B82F6",  # Medium blue
        "C": "#93C5FD",  # Light blue
        "D": "#DBEAFE"   # Very light blue (lowest tier)
    }
    
    c1, c2 = st.columns(2)
    with c1:
        fig_reg = px.bar(
            region_tier_detail,
            x="region",
            y="units_actual",
            color="store_tier",
            title="Units by Region & Store Tier",
            barmode="stack",
            color_discrete_map=tier_colors,
            category_orders={"store_tier": ["A", "B", "C", "D"]}
        )
        # Add data labels for each segment
        for trace in fig_reg.data:
            tier_data = region_tier_detail[region_tier_detail["store_tier"] == trace.name]
            trace.text = [format_number(val) for val in tier_data["units_actual"]]
            trace.textposition = "inside"
        
        # Add sum totals above each bar
        region_totals = region_tier_detail.groupby("region")["units_actual"].sum().reset_index()
        fig_reg.add_trace(
            go.Scatter(
                x=region_totals["region"],
                y=region_totals["units_actual"],
                mode="text",
                text=[format_number(val) for val in region_totals["units_actual"]],
                textposition="top center",
                textfont=dict(size=12, color="#D1D5DB", family="Arial Black"),
                showlegend=False,
                hoverinfo="skip"
            )
        )
        fig_reg.update_yaxes(rangemode="tozero", automargin=True)
        st.plotly_chart(fig_reg, use_container_width=True)

    with c2:
        fig_reg_rev = px.bar(
            region_tier_detail,
            x="region",
            y="revenue_actual",
            color="store_tier",
            title="Revenue by Region & Store Tier",
            barmode="stack",
            color_discrete_map=tier_colors,
            category_orders={"store_tier": ["A", "B", "C", "D"]}
        )
        # Add data labels for each segment
        for trace in fig_reg_rev.data:
            tier_data = region_tier_detail[region_tier_detail["store_tier"] == trace.name]
            trace.text = [format_number(val, use_millions=True) for val in tier_data["revenue_actual"]]
            trace.textposition = "inside"
        
        # Add sum totals above each bar
        region_rev_totals = region_tier_detail.groupby("region")["revenue_actual"].sum().reset_index()
        fig_reg_rev.add_trace(
            go.Scatter(
                x=region_rev_totals["region"],
                y=region_rev_totals["revenue_actual"],
                mode="text",
                text=[format_number(val, use_millions=True) for val in region_rev_totals["revenue_actual"]],
                textposition="top center",
                textfont=dict(size=12, color="#D1D5DB", family="Arial Black"),
                showlegend=False,
                hoverinfo="skip"
            )
        )
        fig_reg_rev.update_yaxes(rangemode="tozero", automargin=True)
        st.plotly_chart(fig_reg_rev, use_container_width=True)

    # Create heatmaps for Region x Week performance
    week_region_group = (
        filtered.groupby(["week_label", "region"])
        .agg(
            units_target=("units_target", "sum"),
            units_actual=("units_actual", "sum"),
            revenue_target=("revenue_target", "sum"),
            revenue_actual=("revenue_actual", "sum"),
        )
        .reset_index()
    )
    week_region_group["units_pct_to_target"] = (
        week_region_group["units_actual"] / week_region_group["units_target"] * 100
    )
    week_region_group["revenue_pct_to_target"] = (
        week_region_group["revenue_actual"] / week_region_group["revenue_target"] * 100
    )

    # Create pivot tables for heatmap
    units_week_pivot = week_region_group.pivot(
        index="region", columns="week_label", values="units_pct_to_target"
    )
    revenue_week_pivot = week_region_group.pivot(
        index="region", columns="week_label", values="revenue_pct_to_target"
    )

    c3, c4 = st.columns(2)

    with c3:
        # Units heatmap
        fig_units_week_heat = px.imshow(
            units_week_pivot,
            labels=dict(x="Week", y="Region", color="% to Target"),
            color_continuous_scale=["#d9534f", "#f0ad4e", "#5cb85c"],
            aspect="auto",
            title="Units % to Target by Week & Region",
            text_auto=".1f",
        )
        fig_units_week_heat.update_traces(
            text=[[f"{val:.1f}%" for val in row] for row in units_week_pivot.values],
            texttemplate="%{text}"
        )
        fig_units_week_heat.update_xaxes(side="bottom")
        st.plotly_chart(fig_units_week_heat, use_container_width=True)

    with c4:
        # Revenue heatmap
        fig_rev_week_heat = px.imshow(
            revenue_week_pivot,
            labels=dict(x="Week", y="Region", color="% to Target"),
            color_continuous_scale=["#d9534f", "#f0ad4e", "#5cb85c"],
            aspect="auto",
            title="Revenue % to Target by Week & Region",
            text_auto=".1f",
        )
        fig_rev_week_heat.update_traces(
            text=[[f"{val:.1f}%" for val in row] for row in revenue_week_pivot.values],
            texttemplate="%{text}"
        )
        fig_rev_week_heat.update_xaxes(side="bottom")
        st.plotly_chart(fig_rev_week_heat, use_container_width=True)

# ----- RAW DATA TAB -----
with tab_data:
    st.subheader("Underlying Data")
    st.dataframe(filtered, use_container_width=True)
    st.download_button(
        "Download filtered data as CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_sales_data.csv",
        mime="text/csv",
    )

st.markdown(
    "_This dashboard is a portfolio demo built with Streamlit, using fully synthetic retail data._"
)
