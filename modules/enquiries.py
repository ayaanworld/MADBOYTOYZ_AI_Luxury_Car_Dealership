"""
MADBOYTOYZ - Enquiries Management Module
Track and manage customer enquiries.
"""

import streamlit as st
import pandas as pd
import sys, os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import page_header, ENQUIRY_STATUSES
from database.db import (add_enquiry, get_all_enquiries, update_enquiry_status,
                          get_all_customers, get_all_vehicles)


def render():
    page_header("📞 Customer Enquiries",
                "Track, follow up and manage all customer enquiries")

    tab1, tab2 = st.tabs(["📋 All Enquiries", "➕ New Enquiry"])

    with tab1:
        _view_enquiries()
    with tab2:
        _add_enquiry_form()


def _view_enquiries():
    enquiries = get_all_enquiries()
    if not enquiries:
        st.info("No enquiries recorded yet.")
        return

    df = pd.DataFrame(enquiries)

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Enquiries", str(len(df)))
    with c2:
        st.metric("Open", str(len(df[df["status"] == "Open"])))
    with c3:
        st.metric("Follow-up Due", str(len(df[df["status"] == "Follow-up"])))
    with c4:
        closed_won = len(df[df["status"] == "Closed - Won"])
        st.metric("Closed Won", str(closed_won))

    # Filter
    with st.expander("🔍 Filter Enquiries", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            search = st.text_input("Search by Customer Name", "")
        with c2:
            status_filter = st.selectbox("Filter by Status",
                                          ["All"] + ENQUIRY_STATUSES)

    fdf = df.copy()
    # full_name may be None if customer was deleted (LEFT JOIN returns NULL)
    if "full_name" in fdf.columns:
        fdf["full_name"] = fdf["full_name"].fillna("(deleted customer)")
    if search:
        fdf = fdf[fdf["full_name"].str.contains(search, case=False, na=False)]
    if status_filter != "All":
        fdf = fdf[fdf["status"] == status_filter]

    display_cols = ["enquiry_id", "full_name", "phone", "vehicle_name",
                    "enquiry_date", "follow_up_date", "status", "notes"]
    avail = [c for c in display_cols if c in fdf.columns]
    disp = fdf[avail].copy()
    disp.columns = [c.replace("_", " ").title() for c in disp.columns]
    st.dataframe(disp, width='stretch', hide_index=True)

    # Update status
    st.markdown("---")
    st.markdown("#### 🔄 Update Enquiry Status")
    if not fdf.empty:
        eid_options = fdf["enquiry_id"].tolist()
        sel_eid = st.selectbox(
            "Select Enquiry",
            eid_options,
            format_func=lambda x: f"ID {x} — {fdf[fdf['enquiry_id']==x]['full_name'].values[0] if 'full_name' in fdf.columns else ''}"
        )
        new_status = st.selectbox("New Status", ENQUIRY_STATUSES)
        if st.button("✅ Update Status"):
            update_enquiry_status(sel_eid, new_status)
            st.success(f"✅ Enquiry {sel_eid} status updated to '{new_status}'")
            st.rerun()


def _add_enquiry_form():
    st.markdown("#### ➕ Record New Enquiry")

    customers = get_all_customers()
    vehicles = get_all_vehicles()

    if not customers:
        st.warning("⚠️ No customers registered. Please add a customer first.")
        return

    with st.form("add_enquiry_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            cust_opts = {c["customer_id"]: f"{c['full_name']} (ID:{c['customer_id']})"
                         for c in customers}
            cid = st.selectbox("Customer *", list(cust_opts.keys()),
                                format_func=lambda x: cust_opts[x])
            enq_date = st.date_input("Enquiry Date", value=date.today())
            follow_up = st.date_input("Follow-up Date",
                                       value=date.today() + timedelta(days=3))
            status = st.selectbox("Enquiry Status", ENQUIRY_STATUSES)
        with c2:
            veh_opts = {0: "— No specific vehicle —"}
            if vehicles:
                for v in vehicles:
                    veh_opts[v["vehicle_id"]] = (
                        f"{v['brand']} {v['model_name']} (ID:{v['vehicle_id']})"
                    )
            vid = st.selectbox("Related Vehicle (optional)", list(veh_opts.keys()),
                                format_func=lambda x: veh_opts[x])
            notes = st.text_area("Notes / Requirements")

        submitted = st.form_submit_button("➕ Record Enquiry", width='stretch')
        if submitted:
            add_enquiry({
                "customer_id": cid,
                "vehicle_id": vid if vid != 0 else None,
                "enquiry_date": str(enq_date),
                "follow_up_date": str(follow_up),
                "status": status,
                "notes": notes
            })
            st.success("✅ Enquiry recorded successfully.")
