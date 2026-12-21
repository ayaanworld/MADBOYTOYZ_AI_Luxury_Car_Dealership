"""
MADBOYTOYZ - Dashboard Module
Main luxury dashboard with KPIs and charts.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (load_combined_dataset, get_luxury_df, format_inr,
                            format_kms, page_header, LUXURY_BRANDS)
from utils.visualizations import (bar_chart, pie_chart, line_chart,
                                   histogram_chart, horizontal_bar_chart,
                                   grouped_bar_chart)
from database.db import (get_inventory_count, get_customer_count, get_sales_count,
                          get_total_inventory_value, get_pending_enquiries_count,
                          get_total_profit, get_all_sales, get_all_vehicles)


def render():
    page_header("🏎️ MADBOYTOYZ Luxury Dashboard",
                "Real-time dealership intelligence & market analytics")

    df = load_combined_dataset()
    ldf = get_luxury_df(df) if not df.empty else pd.DataFrame()

    # ── KPI Row 1: Dataset Stats ───────────────────────────────────────────────
    st.markdown('<div class="section-header">📊 Kaggle Dataset Overview</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Cars in Dataset", f"{len(df):,}" if not df.empty else "0")
    with c2:
        st.metric("Total Luxury Cars", f"{len(ldf):,}" if not ldf.empty else "0")
    with c3:
        lux_brands_found = ldf["brand"].nunique() if not ldf.empty else 0
        st.metric("Luxury Brands Found", str(lux_brands_found))
    with c4:
        cities = df["city"].nunique() if not df.empty else 0
        st.metric("Cities Covered", str(cities))

    # ── KPI Row 2: Business Stats ──────────────────────────────────────────────
    st.markdown('<div class="section-header">🏢 Dealership Business Metrics</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Dealership Inventory", f"{get_inventory_count():,}")
    with c2:
        st.metric("Total Customers", f"{get_customer_count():,}")
    with c3:
        st.metric("Total Sales Recorded", f"{get_sales_count():,}")
    with c4:
        st.metric("Pending Enquiries", f"{get_pending_enquiries_count():,}")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        inv_val = get_total_inventory_value()
        st.metric("Inventory Value", format_inr(inv_val))
    with c2:
        profit = get_total_profit()
        st.metric("Total Gross Profit", format_inr(profit))
    with c3:
        vehicles = get_all_vehicles()
        avail = sum(1 for v in vehicles if v.get("availability") == "Available")
        st.metric("Available Vehicles", str(avail))
    with c4:
        sold_v = sum(1 for v in vehicles if v.get("availability") == "Sold")
        st.metric("Sold Vehicles", str(sold_v))

    if df.empty:
        st.warning("⚠️ Dataset not loaded. Please upload the dataset in Dataset Management.")
        return

    # ── Charts Row 1 ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">📈 Dataset Analytics</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        if not ldf.empty:
            brand_counts = ldf["brand"].value_counts().head(12)
            fig = bar_chart(brand_counts.index.tolist(), brand_counts.values.tolist(),
                            title="Luxury Cars by Brand", xlabel="Brand", ylabel="Count")
            st.plotly_chart(fig, width='stretch')

    with col2:
        city_counts = df["city"].value_counts().head(10)
        fig = bar_chart(city_counts.index.tolist(), city_counts.values.tolist(),
                        title="All Cars by City", xlabel="City", ylabel="Count")
        st.plotly_chart(fig, width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        year_counts = df["year"].value_counts().sort_index()
        fig = line_chart(year_counts.index.tolist(), year_counts.values.tolist(),
                         title="Cars by Manufacturing Year", xlabel="Year", ylabel="Count")
        st.plotly_chart(fig, width='stretch')

    with col2:
        fuel_counts = df["fuel_type"].value_counts()
        fig = pie_chart(fuel_counts.index.tolist(), fuel_counts.values.tolist(),
                        title="Fuel Type Distribution")
        st.plotly_chart(fig, width='stretch')

    # ── Charts Row 2 ──────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        if not ldf.empty:
            avg_price = ldf.groupby("brand")["price"].median().sort_values(ascending=False)
            fig = horizontal_bar_chart(avg_price.index.tolist(),
                                       avg_price.values.tolist(),
                                       title="Median Resale Price by Luxury Brand",
                                       xlabel="Median Price (₹)")
            st.plotly_chart(fig, width='stretch')

    with col2:
        fig = histogram_chart(df["price"].clip(upper=5_000_000),
                              title="Price Distribution (Clipped ₹50L)",
                              xlabel="Price (₹)", nbins=60)
        st.plotly_chart(fig, width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        fig = histogram_chart(df["kms_driven"].clip(upper=200_000),
                              title="Kilometres Driven Distribution",
                              xlabel="Kilometres Driven", nbins=50)
        st.plotly_chart(fig, width='stretch')

    with col2:
        # Dealership inventory status
        all_v = get_all_vehicles()
        if all_v:
            status_counts = pd.Series([v.get("availability", "Unknown") for v in all_v]).value_counts()
            fig = pie_chart(status_counts.index.tolist(), status_counts.values.tolist(),
                            title="Dealership Inventory Status")
        else:
            # Avoid pie chart crash with all-zero values
            fig = bar_chart(["Available", "Sold", "Reserved"],
                            [0, 0, 0],
                            title="Dealership Inventory Status (No Records Yet)",
                            xlabel="Status", ylabel="Count")
        st.plotly_chart(fig, width='stretch')

    # ── Sales trend ───────────────────────────────────────────────────────────
    sales_data = get_all_sales()
    if sales_data:
        st.markdown('<div class="section-header">💰 Sales Performance</div>', unsafe_allow_html=True)
        sales_df = pd.DataFrame(sales_data)
        sales_df["sale_date"] = pd.to_datetime(sales_df["sale_date"], errors="coerce")
        sales_df["month"] = sales_df["sale_date"].dt.to_period("M").astype(str)
        monthly = sales_df.groupby("month").agg(
            count=("sale_id", "count"),
            revenue=("selling_price", "sum"),
            profit=("gross_profit", "sum")
        ).reset_index()
        col1, col2 = st.columns(2)
        with col1:
            fig = bar_chart(monthly["month"].tolist(), monthly["count"].tolist(),
                            title="Monthly Sales Count", xlabel="Month", ylabel="Sales")
            st.plotly_chart(fig, width='stretch')
        with col2:
            fig = bar_chart(monthly["month"].tolist(),
                            (monthly["profit"] / 1e5).tolist(),
                            title="Monthly Gross Profit (₹ Lakhs)",
                            xlabel="Month", ylabel="Profit (L)")
            st.plotly_chart(fig, width='stretch')
    else:
        st.info("💡 No sales records yet. Record sales in the Sales Management module.")
