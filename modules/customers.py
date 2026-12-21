"""
MADBOYTOYZ - Customer Management Module
CRM for luxury car dealership customers.
"""

import streamlit as st
import pandas as pd
import sys, os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, page_header, LUXURY_BRANDS,
                            ENQUIRY_STATUSES)
from database.db import (add_customer, get_all_customers, update_customer,
                          delete_customer, get_customer_by_id)


def render():
    page_header("👥 Customer Management",
                "Manage your luxury car dealership customer relationships")

    tab1, tab2 = st.tabs(["👥 All Customers", "➕ Add New Customer"])

    with tab1:
        _view_customers()
    with tab2:
        _add_customer_form()


def _view_customers():
    customers = get_all_customers()
    if not customers:
        st.info("No customers yet. Add a new customer using the 'Add New Customer' tab.")
        return

    df = pd.DataFrame(customers)

    # Search & Filter
    with st.expander("🔍 Search & Filter", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            search = st.text_input("Search by Name / Phone / Email", "")
        with c2:
            brand_opts = ["All"] + sorted(LUXURY_BRANDS)
            sel_brand = st.selectbox("Preferred Brand", brand_opts, key="cust_brand")
        with c3:
            status_opts = ["All"] + ENQUIRY_STATUSES
            sel_status = st.selectbox("Enquiry Status", status_opts, key="cust_status")

    fdf = df.copy()
    if search:
        mask = (fdf["full_name"].str.contains(search, case=False, na=False) |
                fdf["phone"].astype(str).str.contains(search, na=False) |
                fdf["email"].astype(str).str.contains(search, case=False, na=False))
        fdf = fdf[mask]
    if sel_brand != "All":
        fdf = fdf[fdf["preferred_brand"] == sel_brand]
    if sel_status != "All":
        fdf = fdf[fdf["enquiry_status"] == sel_status]

    st.markdown(f"**Showing {len(fdf)} of {len(df)} customers**")

    display_cols = ["customer_id", "full_name", "phone", "email", "city",
                    "budget", "preferred_brand", "enquiry_status", "enquiry_date"]
    avail = [c for c in display_cols if c in fdf.columns]
    display_df = fdf[avail].copy()
    if "budget" in display_df.columns:
        display_df["budget"] = display_df["budget"].apply(
            lambda x: format_inr(x) if pd.notna(x) and x > 0 else "Not specified"
        )
    display_df.columns = [c.replace("_", " ").title() for c in display_df.columns]
    st.dataframe(display_df, width='stretch', hide_index=True)

    # Edit / Delete
    st.markdown("---")
    st.markdown("#### ✏️ Edit or Delete Customer")
    if not fdf.empty:
        cid_options = fdf["customer_id"].tolist()
        sel_cid = st.selectbox(
            "Select Customer ID",
            cid_options,
            format_func=lambda x: f"ID {x} — {fdf[fdf['customer_id']==x]['full_name'].values[0]}"
        )
        if sel_cid:
            cust = get_customer_by_id(sel_cid)
            if cust:
                _edit_customer_form(cust)


def _edit_customer_form(c: dict):
    with st.form(f"edit_cust_{c['customer_id']}"):
        st.markdown(f"**Editing: {c['full_name']} (ID: {c['customer_id']})**")
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name *", c.get("full_name", ""))
            phone = st.text_input("Phone", c.get("phone", ""))
            email = st.text_input("Email", c.get("email", ""))
            city = st.text_input("City", c.get("city", ""))
            budget = st.number_input("Budget (₹)", 0.0, 1e9,
                                      float(c.get("budget") or 0), step=100000.0)
        with col2:
            brand_opts = [""] + sorted(LUXURY_BRANDS)
            pb_idx = brand_opts.index(c.get("preferred_brand", "")) if c.get("preferred_brand") in brand_opts else 0
            pref_brand = st.selectbox("Preferred Brand", brand_opts, index=pb_idx)
            pref_model = st.text_input("Preferred Model", c.get("preferred_model", ""))
            st_idx = ENQUIRY_STATUSES.index(c.get("enquiry_status")) if c.get("enquiry_status") in ENQUIRY_STATUSES else 0
            status = st.selectbox("Enquiry Status", ENQUIRY_STATUSES, index=st_idx)
            notes = st.text_area("Notes", c.get("notes", ""))

        col_save, col_del = st.columns(2)
        with col_save:
            save = st.form_submit_button("💾 Save", width='stretch')
        with col_del:
            dlt = st.form_submit_button("🗑️ Delete", width='stretch')

        if save:
            if not full_name:
                st.error("Full name is required.")
            else:
                update_customer(c["customer_id"], {
                    "full_name": full_name, "phone": phone, "email": email,
                    "city": city, "budget": budget, "preferred_brand": pref_brand,
                    "preferred_model": pref_model, "enquiry_status": status, "notes": notes
                })
                st.success("✅ Customer updated.")
                st.rerun()

        if dlt:
            delete_customer(c["customer_id"])
            st.success("🗑️ Customer deleted.")
            st.rerun()


def _add_customer_form():
    st.markdown("#### ➕ Register New Customer")
    with st.form("add_customer_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            full_name = st.text_input("Full Name *")
            phone = st.text_input("Phone Number")
            email = st.text_input("Email Address")
            city = st.text_input("City")
            budget = st.number_input("Budget (₹)", 0.0, 1e9, 2_000_000.0, step=100000.0)
        with c2:
            brand_opts = [""] + sorted(LUXURY_BRANDS)
            pref_brand = st.selectbox("Preferred Brand", brand_opts)
            pref_model = st.text_input("Preferred Model")
            enq_date = st.date_input("Enquiry Date", value=date.today())
            status = st.selectbox("Enquiry Status", ENQUIRY_STATUSES)
            notes = st.text_area("Notes / Requirements")

        submitted = st.form_submit_button("➕ Register Customer", width='stretch')
        if submitted:
            if not full_name:
                st.error("❌ Full name is required.")
            else:
                cid = add_customer({
                    "full_name": full_name, "phone": phone, "email": email,
                    "city": city, "budget": budget, "preferred_brand": pref_brand,
                    "preferred_model": pref_model,
                    "enquiry_date": str(enq_date),
                    "enquiry_status": status, "notes": notes
                })
                st.success(f"✅ Customer registered! Customer ID: {cid}")
