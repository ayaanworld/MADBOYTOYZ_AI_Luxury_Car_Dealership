"""
MADBOYTOYZ - Sales Management Module
Record, track and analyze dealership sales.
"""

import streamlit as st
import pandas as pd
import sys, os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import format_inr, page_header, PAYMENT_STATUSES
from utils.visualizations import bar_chart, line_chart, pie_chart
from database.db import (record_sale, get_all_sales, get_all_customers,
                          get_available_vehicles, get_total_profit,
                          get_sales_count)


def render():
    page_header("💰 Sales Management",
                "Record and track luxury car sales transactions")

    tab1, tab2, tab3 = st.tabs(["📋 Sales History", "➕ Record New Sale", "📈 Sales Analytics"])

    with tab1:
        _view_sales()
    with tab2:
        _record_sale_form()
    with tab3:
        _sales_analytics()


def _view_sales():
    sales = get_all_sales()

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Sales", str(get_sales_count()))
    with c2:
        total_rev = sum(s.get("selling_price", 0) or 0 for s in sales)
        st.metric("Total Revenue", format_inr(total_rev))
    with c3:
        st.metric("Total Gross Profit", format_inr(get_total_profit()))
    with c4:
        avg_profit = (get_total_profit() / max(get_sales_count(), 1))
        st.metric("Avg Profit/Sale", format_inr(avg_profit))

    if not sales:
        st.info("No sales recorded yet.")
        return

    df = pd.DataFrame(sales)
    display_cols = ["sale_id", "vehicle_name", "customer_name", "sale_date",
                    "purchase_cost", "selling_price", "gross_profit", "payment_status"]
    avail = [c for c in display_cols if c in df.columns]
    disp = df[avail].copy()
    for col in ["purchase_cost", "selling_price", "gross_profit"]:
        if col in disp.columns:
            disp[col] = disp[col].apply(lambda x: format_inr(x) if pd.notna(x) else "N/A")
    disp.columns = [c.replace("_", " ").title() for c in disp.columns]
    st.dataframe(disp, width='stretch', hide_index=True)


def _record_sale_form():
    st.markdown("#### ➕ Record New Vehicle Sale")

    vehicles = get_available_vehicles()
    customers = get_all_customers()

    if not vehicles:
        st.warning("⚠️ No available vehicles in inventory. Add or import vehicles first.")
        return
    if not customers:
        st.warning("⚠️ No customers registered. Add a customer first.")
        return

    with st.form("sale_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            veh_opts = {v["vehicle_id"]:
                f"{v['brand']} {v['model_name']} (ID:{v['vehicle_id']}) — {format_inr(v.get('selling_price',0))}"
                for v in vehicles}
            vid = st.selectbox("Vehicle *", list(veh_opts.keys()),
                                format_func=lambda x: veh_opts[x])
            # Pre-fill prices from selected vehicle
            sel_veh = next((v for v in vehicles if v["vehicle_id"] == vid), {})
            purchase_cost = st.number_input(
                "Purchase Cost (₹) *",
                0.0, 1e9,
                float(sel_veh.get("purchase_price") or sel_veh.get("selling_price") or 0),
                step=10000.0
            )
            sale_date = st.date_input("Sale Date", value=date.today())
        with c2:
            cust_opts = {c["customer_id"]:
                f"{c['full_name']} (ID:{c['customer_id']})"
                for c in customers}
            cid = st.selectbox("Customer *", list(cust_opts.keys()),
                                format_func=lambda x: cust_opts[x])
            selling_price = st.number_input(
                "Selling Price (₹) *",
                0.0, 1e9,
                float(sel_veh.get("selling_price") or 0),
                step=10000.0
            )
            payment_status = st.selectbox("Payment Status", PAYMENT_STATUSES)
            notes = st.text_area("Notes")

        # Live profit preview
        estimated_profit = selling_price - purchase_cost
        profit_color = "#00cc66" if estimated_profit >= 0 else "#cc0000"
        st.markdown(f"""
        <div style="background:#111; border:1px solid #333; border-radius:8px; padding:12px; margin:8px 0;">
            <strong>Estimated Gross Profit:</strong>
            <span style="font-size:1.2rem; font-weight:700; color:{profit_color};">
                {format_inr(estimated_profit)}
            </span>
        </div>
        """, unsafe_allow_html=True)

        submitted = st.form_submit_button("💰 Record Sale", width='stretch')
        if submitted:
            if purchase_cost <= 0 or selling_price <= 0:
                st.error("❌ Both purchase cost and selling price must be greater than zero.")
            else:
                sid = record_sale({
                    "vehicle_id": vid,
                    "customer_id": cid,
                    "sale_date": str(sale_date),
                    "purchase_cost": purchase_cost,
                    "selling_price": selling_price,
                    "payment_status": payment_status,
                    "notes": notes
                })
                st.success(f"✅ Sale recorded! Sale ID: {sid} | Profit: {format_inr(estimated_profit)}")
                st.rerun()


def _sales_analytics():
    sales = get_all_sales()
    if not sales:
        st.info("No sales data available for analytics.")
        return

    df = pd.DataFrame(sales)
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")
    df["month"] = df["sale_date"].dt.to_period("M").astype(str)
    df["year_col"] = df["sale_date"].dt.year

    st.markdown("#### 📊 Sales Performance Analytics")

    # Monthly sales
    monthly = df.groupby("month").agg(
        count=("sale_id", "count"),
        revenue=("selling_price", "sum"),
        profit=("gross_profit", "sum")
    ).reset_index().sort_values("month")

    col1, col2 = st.columns(2)
    with col1:
        fig = line_chart(monthly["month"].tolist(), monthly["count"].tolist(),
                         title="Monthly Sales Volume", xlabel="Month", ylabel="Sales Count")
        st.plotly_chart(fig, width='stretch')
    with col2:
        fig = bar_chart(monthly["month"].tolist(),
                        (monthly["profit"] / 1e5).tolist(),
                        title="Monthly Gross Profit (₹ Lakhs)",
                        xlabel="Month", ylabel="Profit (L)")
        st.plotly_chart(fig, width='stretch')

    # Brand-wise analysis
    if "brand" in df.columns:
        brand_sales = df.groupby("brand").agg(
            count=("sale_id", "count"),
            profit=("gross_profit", "sum")
        ).reset_index().sort_values("count", ascending=False)
        col1, col2 = st.columns(2)
        with col1:
            fig = bar_chart(brand_sales["brand"].tolist(),
                            brand_sales["count"].tolist(),
                            title="Sales by Brand", xlabel="Brand")
            st.plotly_chart(fig, width='stretch')
        with col2:
            fig = bar_chart(brand_sales["brand"].tolist(),
                            (brand_sales["profit"] / 1e5).tolist(),
                            title="Profit by Brand (₹ Lakhs)", xlabel="Brand")
            st.plotly_chart(fig, width='stretch')

    # Payment status
    pay_counts = df["payment_status"].value_counts()
    col1, col2 = st.columns(2)
    with col1:
        fig = pie_chart(pay_counts.index.tolist(), pay_counts.values.tolist(),
                        title="Payment Status Distribution")
        st.plotly_chart(fig, width='stretch')
    with col2:
        profit_dist = df.groupby("month")["gross_profit"].sum() / 1e5
        # Convert index to str to avoid Period-object label issues
        fig = bar_chart([str(m) for m in profit_dist.index],
                        profit_dist.values.tolist(),
                        title="Cumulative Profit by Month (₹ Lakhs)")
        st.plotly_chart(fig, width='stretch')
