"""
MADBOYTOYZ - Business Analytics Module
Deep analytics on the dataset and dealership business.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, page_header, LUXURY_BRANDS,
                            load_combined_dataset, get_luxury_df)
from utils.visualizations import (bar_chart, pie_chart, line_chart,
                                   histogram_chart, scatter_chart,
                                   horizontal_bar_chart, grouped_bar_chart)
from database.db import get_all_sales, get_all_vehicles, get_all_customers, get_all_enquiries


def render():
    page_header("📊 Business Analytics",
                "Comprehensive luxury market insights and dealership performance analytics")

    tab1, tab2, tab3 = st.tabs(["🏎️ Market Analysis", "🏢 Dealership Analytics", "📉 Trends"])

    with tab1:
        _market_analysis()
    with tab2:
        _dealership_analytics()
    with tab3:
        _trends()


# ── Market Analysis (Kaggle Dataset) ─────────────────────────────────────────

def _market_analysis():
    df = load_combined_dataset()
    if df.empty:
        st.warning("Dataset not loaded.")
        return

    ldf = get_luxury_df(df)

    st.markdown('<div class="section-header">🌍 Luxury Car Market — Dataset Overview</div>',
                unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Dataset Records", f"{len(df):,}")
    with c2:
        st.metric("Luxury Records", f"{len(ldf):,}")
    with c3:
        st.metric("Luxury Brands Found",
                  str(ldf["brand"].nunique() if not ldf.empty else 0))
    with c4:
        avg_lux = ldf["price"].median() if not ldf.empty else 0
        st.metric("Median Luxury Price", format_inr(avg_lux))

    if ldf.empty:
        st.info("No luxury brand records in dataset.")
        return

    col1, col2 = st.columns(2)
    with col1:
        # Brand distribution
        brand_counts = ldf["brand"].value_counts()
        fig = bar_chart(brand_counts.index.tolist(), brand_counts.values.tolist(),
                        title="Luxury Car Listings by Brand",
                        xlabel="Brand", ylabel="Count")
        st.plotly_chart(fig, width='stretch')

    with col2:
        # City-wise luxury listings
        city_counts = ldf["city"].value_counts().head(12)
        fig = bar_chart(city_counts.index.tolist(), city_counts.values.tolist(),
                        title="Luxury Cars by City",
                        xlabel="City", ylabel="Count")
        st.plotly_chart(fig, width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        # Average price by brand
        avg_p = ldf.groupby("brand")["price"].median().sort_values(ascending=False)
        fig = horizontal_bar_chart(avg_p.index.tolist(), avg_p.values.tolist(),
                                    title="Median Resale Price by Luxury Brand (₹)",
                                    xlabel="Median Price (₹)")
        st.plotly_chart(fig, width='stretch')

    with col2:
        # Fuel type distribution for luxury
        fuel_counts = ldf["fuel_type"].value_counts()
        fig = pie_chart(fuel_counts.index.tolist(), fuel_counts.values.tolist(),
                        title="Fuel Type — Luxury Cars")
        st.plotly_chart(fig, width='stretch')

    # Price vs Year scatter
    col1, col2 = st.columns(2)
    with col1:
        year_price = ldf.groupby("year")["price"].median().reset_index()
        fig = line_chart(year_price["year"].tolist(),
                         year_price["price"].tolist(),
                         title="Median Luxury Price by Year",
                         xlabel="Year", ylabel="Median Price (₹)")
        st.plotly_chart(fig, width='stretch')

    with col2:
        # Kms distribution for luxury
        fig = histogram_chart(ldf["kms_driven"].clip(upper=200000),
                              title="Kilometres Driven — Luxury Cars",
                              xlabel="Kilometres", nbins=40)
        st.plotly_chart(fig, width='stretch')

    # Data Quality note
    st.markdown("""
    ---
    **Dataset Quality Notes:**
    - Source: Kaggle — Used Car Data by Sanjeet Singh Naik
    - Luxury brands are identified using a configurable brand list
    - Price outliers removed using 1st–99th percentile filtering
    - Some luxury brands (Bentley, Ferrari, Rolls-Royce, McLaren) may have very few records
    """)

    # Brand data coverage table
    coverage = ldf["brand"].value_counts().reset_index()
    coverage.columns = ["Brand", "Records"]
    coverage["Reliability"] = coverage["Records"].apply(
        lambda x: "✅ Good" if x >= 100 else ("⚠️ Limited" if x >= 20 else "❌ Very Limited")
    )
    st.markdown("#### Luxury Brand Data Coverage")
    st.dataframe(coverage, width='stretch', hide_index=True)


# ── Dealership Analytics ──────────────────────────────────────────────────────

def _dealership_analytics():
    vehicles = get_all_vehicles()
    sales = get_all_sales()
    customers = get_all_customers()
    enquiries = get_all_enquiries()

    st.markdown('<div class="section-header">🏢 Dealership Performance Metrics</div>',
                unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Inventory", str(len(vehicles)))
    with c2:
        avail = sum(1 for v in vehicles if v.get("availability") == "Available")
        st.metric("Available", str(avail))
    with c3:
        sold = sum(1 for v in vehicles if v.get("availability") == "Sold")
        st.metric("Sold", str(sold))
    with c4:
        total_profit = sum(s.get("gross_profit", 0) or 0 for s in sales)
        st.metric("Total Profit", format_inr(total_profit))

    if not vehicles:
        st.info("No dealership inventory yet.")
        return

    vdf = pd.DataFrame(vehicles)

    # Inventory by brand
    if "brand" in vdf.columns:
        col1, col2 = st.columns(2)
        with col1:
            brand_inv = vdf["brand"].value_counts()
            fig = bar_chart(brand_inv.index.tolist(), brand_inv.values.tolist(),
                            title="Inventory by Brand")
            st.plotly_chart(fig, width='stretch')
        with col2:
            avail_counts = vdf["availability"].value_counts()
            fig = pie_chart(avail_counts.index.tolist(), avail_counts.values.tolist(),
                            title="Inventory Status Distribution")
            st.plotly_chart(fig, width='stretch')

    # Customer enquiry funnel
    if enquiries:
        st.markdown("#### 📞 Customer Enquiry Pipeline")
        edf = pd.DataFrame(enquiries)
        status_counts = edf["status"].value_counts()
        stage_order = ["Open", "Follow-up", "Test Drive Scheduled", "Negotiation",
                       "Closed - Won", "Closed - Lost"]
        funnel_data = [(s, status_counts.get(s, 0)) for s in stage_order]
        funnel_df = pd.DataFrame(funnel_data, columns=["Stage", "Count"])
        fig = bar_chart(funnel_df["Stage"].tolist(), funnel_df["Count"].tolist(),
                        title="Enquiry Stage Distribution", xlabel="Stage")
        st.plotly_chart(fig, width='stretch')

        conversion = status_counts.get("Closed - Won", 0) / max(len(edf), 1) * 100
        st.metric("Enquiry → Sale Conversion Rate", f"{conversion:.1f}%")

    # Sales analytics
    if sales:
        st.markdown("#### 💰 Sales Analytics")
        sdf = pd.DataFrame(sales)
        sdf["sale_date"] = pd.to_datetime(sdf["sale_date"], errors="coerce")
        sdf["month"] = sdf["sale_date"].dt.to_period("M").astype(str)

        monthly_profit = sdf.groupby("month")["gross_profit"].sum().reset_index()
        fig = line_chart(monthly_profit["month"].tolist(),
                         (monthly_profit["gross_profit"] / 1e5).tolist(),
                         title="Monthly Gross Profit (₹ Lakhs)",
                         xlabel="Month", ylabel="Profit (L)")
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No sales data yet.")


# ── Trends ────────────────────────────────────────────────────────────────────

def _trends():
    df = load_combined_dataset()
    if df.empty:
        st.warning("Dataset not loaded.")
        return

    ldf = get_luxury_df(df)

    st.markdown('<div class="section-header">📈 Market Trends & Price Analysis</div>',
                unsafe_allow_html=True)

    # Price trend by year
    col1, col2 = st.columns(2)
    with col1:
        yr_p = df.groupby("year")["price"].agg(["median", "mean"]).reset_index()
        yr_p.columns = ["year", "median", "mean"]
        fig = grouped_bar_chart(
            yr_p["year"].tolist(),
            {"Median Price": (yr_p["median"] / 1e5).tolist(),
             "Mean Price": (yr_p["mean"] / 1e5).tolist()},
            title="Price Trends by Year (₹ Lakhs)",
            xlabel="Year", ylabel="Price (L)"
        )
        st.plotly_chart(fig, width='stretch')

    with col2:
        # Vehicle age distribution — use a copy to avoid mutating cached df
        current_year = 2026
        age_series = current_year - df["year"]
        age_counts = age_series.value_counts().sort_index()
        fig = bar_chart(age_counts.index.tolist(), age_counts.values.tolist(),
                        title="Vehicle Age Distribution (Years)",
                        xlabel="Age (Years)")
        st.plotly_chart(fig, width='stretch')

    # Kms vs Price scatter
    col1, col2 = st.columns(2)
    with col1:
        sample = df.sample(min(500, len(df)), random_state=42)
        fig = scatter_chart("kms_driven", "price",
                             df=sample.assign(brand_type=sample["brand"].apply(
                                 lambda b: "Luxury" if b in LUXURY_BRANDS else "Regular"
                             )),
                             color_col="brand_type",
                             title="Price vs Kilometres Driven",
                             xlabel="Kilometres Driven", ylabel="Price (₹)")
        st.plotly_chart(fig, width='stretch')

    with col2:
        if not ldf.empty:
            lux_yr_price = ldf.groupby("year")["price"].median().reset_index()
            fig = line_chart(lux_yr_price["year"].tolist(),
                             lux_yr_price["price"].tolist(),
                             title="Luxury Car Price Trend by Year",
                             xlabel="Year", ylabel="Median Price (₹)")
            st.plotly_chart(fig, width='stretch')

    # Popular luxury brands ranking
    if not ldf.empty:
        st.markdown("#### 🏆 Luxury Brand Market Presence")
        brand_stats = ldf.groupby("brand").agg(
            count=("price", "count"),
            median_price=("price", "median"),
            avg_kms=("kms_driven", "mean")
        ).reset_index().sort_values("count", ascending=False)

        brand_stats["median_price_L"] = (brand_stats["median_price"] / 1e5).round(2)
        brand_stats["avg_kms_K"] = (brand_stats["avg_kms"] / 1000).round(1)
        brand_stats.columns = ["Brand", "Listings", "Median Price (₹)",
                                "Avg Kms", "Median Price (L)", "Avg Kms (K)"]
        st.dataframe(
            brand_stats[["Brand", "Listings", "Median Price (₹)", "Avg Kms"]],
            width='stretch', hide_index=True
        )
