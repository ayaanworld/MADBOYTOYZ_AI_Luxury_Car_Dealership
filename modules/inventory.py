"""
MADBOYTOYZ - Inventory Management Module
Add, edit, delete, search and filter dealership vehicles.
"""

import streamlit as st
import pandas as pd
import sys, os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, page_header, LUXURY_BRANDS, FUEL_TYPES,
                            TRANSMISSION_TYPES, CONDITION_OPTIONS,
                            AVAILABILITY_OPTIONS, load_combined_dataset, get_luxury_df)
from database.db import (add_vehicle, get_all_vehicles, update_vehicle,
                          delete_vehicle, get_vehicle_by_id)


def render():
    page_header("🚗 Car Inventory Management",
                "Manage your luxury vehicle inventory — add, edit, search and filter")

    tab1, tab2, tab3 = st.tabs(["📋 View & Search Inventory",
                                  "➕ Add New Vehicle",
                                  "📥 Import from Dataset"])

    with tab1:
        _view_inventory()

    with tab2:
        _add_vehicle_form()

    with tab3:
        _import_from_dataset()


# ── View & Search ─────────────────────────────────────────────────────────────

def _view_inventory():
    vehicles = get_all_vehicles()
    if not vehicles:
        st.info("No vehicles in inventory. Add vehicles using the 'Add New Vehicle' tab.")
        return

    df = pd.DataFrame(vehicles)

    # ── Filters ───────────────────────────────────────────────────────────────
    with st.expander("🔍 Search & Filter", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            search_text = st.text_input("Search (Brand / Model / ID)", "")
        with c2:
            brand_opts = ["All"] + sorted(df["brand"].unique().tolist())
            sel_brand = st.selectbox("Filter by Brand", brand_opts)
        with c3:
            city_opts = ["All"] + sorted(df["city"].dropna().unique().tolist())
            sel_city = st.selectbox("Filter by City", city_opts)

        c1, c2, c3 = st.columns(3)
        with c1:
            avail_opts = ["All"] + AVAILABILITY_OPTIONS
            sel_avail = st.selectbox("Availability", avail_opts)
        with c2:
            fuel_opts = ["All"] + FUEL_TYPES
            sel_fuel = st.selectbox("Fuel Type", fuel_opts)
        with c3:
            if df["year"].notna().any():
                yr_min, yr_max = int(df["year"].min()), int(df["year"].max())
                # Guard: slider crashes if min == max (e.g. single-year inventory)
                if yr_min == yr_max:
                    yr_range = (yr_min, yr_max)
                    st.caption(f"All vehicles: year {yr_min}")
                else:
                    yr_range = st.slider("Year Range", yr_min, yr_max,
                                         (yr_min, yr_max))
            else:
                yr_range = (1990, 2026)

    # Apply filters
    fdf = df.copy()
    if search_text:
        mask = (fdf["brand"].str.contains(search_text, case=False, na=False) |
                fdf["model_name"].str.contains(search_text, case=False, na=False) |
                fdf["vehicle_id"].astype(str).str.contains(search_text, na=False))
        fdf = fdf[mask]
    if sel_brand != "All":
        fdf = fdf[fdf["brand"] == sel_brand]
    if sel_city != "All":
        fdf = fdf[fdf["city"] == sel_city]
    if sel_avail != "All":
        fdf = fdf[fdf["availability"] == sel_avail]
    if sel_fuel != "All":
        fdf = fdf[fdf["fuel_type"] == sel_fuel]
    if "year" in fdf.columns and fdf["year"].notna().any():
        fdf = fdf[(fdf["year"] >= yr_range[0]) & (fdf["year"] <= yr_range[1])]

    st.markdown(f"**Showing {len(fdf)} of {len(df)} vehicles**")

    # Display table
    display_cols = ["vehicle_id", "brand", "model_name", "year", "fuel_type",
                    "city", "kms_driven", "selling_price", "availability", "condition_"]
    available_cols = [c for c in display_cols if c in fdf.columns]
    display_df = fdf[available_cols].copy()
    display_df.columns = [c.replace("_", " ").title() for c in display_df.columns]
    st.dataframe(display_df, width='stretch', hide_index=True)

    # ── Edit / Delete ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### ✏️ Edit or Delete a Vehicle")
    if not fdf.empty:
        vid_options = fdf["vehicle_id"].tolist()
        sel_vid = st.selectbox("Select Vehicle ID", vid_options,
                               format_func=lambda x: f"ID {x} — {fdf[fdf['vehicle_id']==x]['brand'].values[0]} {fdf[fdf['vehicle_id']==x]['model_name'].values[0]}")
        if sel_vid:
            v = get_vehicle_by_id(sel_vid)
            if v:
                _edit_vehicle_form(v)


def _edit_vehicle_form(v: dict):
    with st.form(f"edit_form_{v['vehicle_id']}"):
        st.markdown(f"**Editing: {v['brand']} {v['model_name']} (ID: {v['vehicle_id']})**")
        c1, c2 = st.columns(2)
        with c1:
            brand = st.text_input("Brand", v.get("brand", ""))
            model = st.text_input("Model Name", v.get("model_name", ""))
            full_model = st.text_input("Full Model Name", v.get("full_model_name", ""))
            year = st.number_input("Year", 1990, 2026, int(v.get("year") or 2020))
            purchase_price = st.number_input("Purchase Price (₹)", 0.0, 1e9,
                                              float(v.get("purchase_price") or 0), step=10000.0)
        with c2:
            selling_price = st.number_input("Selling Price (₹)", 0.0, 1e9,
                                             float(v.get("selling_price") or 0), step=10000.0)
            kms = st.number_input("Kilometres Driven", 0.0, 1e6,
                                   float(v.get("kms_driven") or 0))
            fuel = st.selectbox("Fuel Type", FUEL_TYPES,
                                 index=FUEL_TYPES.index(v.get("fuel_type")) if v.get("fuel_type") in FUEL_TYPES else 0)
            city = st.text_input("City", v.get("city", ""))
            availability = st.selectbox("Availability", AVAILABILITY_OPTIONS,
                                         index=AVAILABILITY_OPTIONS.index(v.get("availability")) if v.get("availability") in AVAILABILITY_OPTIONS else 0)
        c1, c2, c3 = st.columns(3)
        with c1:
            condition = st.selectbox("Condition", CONDITION_OPTIONS,
                                      index=CONDITION_OPTIONS.index(v.get("condition_")) if v.get("condition_") in CONDITION_OPTIONS else 2)
        with c2:
            transmission = st.selectbox("Transmission", TRANSMISSION_TYPES,
                                         index=TRANSMISSION_TYPES.index(v.get("transmission")) if v.get("transmission") in TRANSMISSION_TYPES else 0)
        with c3:
            exterior_colour = st.text_input("Exterior Colour", v.get("exterior_colour", ""))

        image_url = st.text_input("Image URL", v.get("image_url", ""))

        col_save, col_del = st.columns(2)
        with col_save:
            save_btn = st.form_submit_button("💾 Save Changes", width='stretch')
        with col_del:
            del_btn = st.form_submit_button("🗑️ Delete Vehicle", width='stretch')

        if save_btn:
            update_vehicle(v["vehicle_id"], {
                "brand": brand, "model_name": model, "full_model_name": full_model,
                "year": year, "purchase_price": purchase_price,
                "selling_price": selling_price, "kms_driven": kms,
                "fuel_type": fuel, "city": city, "condition_": condition,
                "transmission": transmission, "exterior_colour": exterior_colour,
                "availability": availability, "image_url": image_url
            })
            st.success(f"✅ Vehicle ID {v['vehicle_id']} updated successfully.")
            st.rerun()

        if del_btn:
            delete_vehicle(v["vehicle_id"])
            st.success(f"🗑️ Vehicle ID {v['vehicle_id']} deleted.")
            st.rerun()


# ── Add Vehicle Form ──────────────────────────────────────────────────────────

def _add_vehicle_form():
    st.markdown("#### ➕ Add New Vehicle to Inventory")
    with st.form("add_vehicle_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            _extra_brands = ["Toyota", "Honda", "Hyundai", "Maruti Suzuki", "Tata",
                             "Kia", "Mahindra", "Volkswagen", "Skoda", "Ford",
                             "Jeep", "Nissan", "Renault", "MG"]
            _all_brands = sorted(set(LUXURY_BRANDS + _extra_brands))
            brand = st.selectbox("Brand *", [""] + _all_brands)
            model = st.text_input("Model Name *")
            full_model = st.text_input("Full Model Name")
            year = st.number_input("Manufacturing Year *", 1990, 2026, 2020)
            purchase_price = st.number_input("Purchase Price (₹) *", 0.0, 1e9,
                                              500000.0, step=10000.0)
        with c2:
            selling_price = st.number_input("Selling Price (₹) *", 0.0, 1e9,
                                             600000.0, step=10000.0)
            kms = st.number_input("Kilometres Driven", 0.0, 1e6, 0.0)
            fuel = st.selectbox("Fuel Type *", FUEL_TYPES)
            city = st.text_input("City *")
            availability = st.selectbox("Availability", AVAILABILITY_OPTIONS)

        c1, c2, c3 = st.columns(3)
        with c1:
            condition = st.selectbox("Vehicle Condition", CONDITION_OPTIONS, index=2)
        with c2:
            transmission = st.selectbox("Transmission", TRANSMISSION_TYPES)
        with c3:
            exterior_colour = st.text_input("Exterior Colour")

        image_url = st.text_input("Image URL (optional)")

        submitted = st.form_submit_button("➕ Add Vehicle to Inventory", width='stretch')
        if submitted:
            if not brand or not model or not city:
                st.error("❌ Brand, Model Name and City are required.")
            else:
                vid = add_vehicle({
                    "brand": brand, "model_name": model, "full_model_name": full_model,
                    "year": year, "purchase_price": purchase_price,
                    "selling_price": selling_price, "kms_driven": kms,
                    "fuel_type": fuel, "city": city, "condition_": condition,
                    "transmission": transmission, "exterior_colour": exterior_colour,
                    "availability": availability, "image_url": image_url,
                    "source": "Manual"
                })
                st.success(f"✅ Vehicle added successfully! Vehicle ID: {vid}")


# ── Import from Dataset ───────────────────────────────────────────────────────

def _import_from_dataset():
    st.markdown("#### 📥 Import Luxury Cars from Kaggle Dataset")
    st.info("""
    **Note:** This imports selected records from the Kaggle dataset into the dealership inventory.
    - Each imported vehicle will be marked as source = 'Kaggle Import'
    - You must review and set selling prices and vehicle details after import.
    - This does **not** auto-mark all Kaggle records as owned by the dealership.
    """)

    df = load_combined_dataset()
    if df.empty:
        st.error("Dataset not found.")
        return

    ldf = get_luxury_df(df)
    if ldf.empty:
        st.warning("No luxury brand records found in dataset.")
        return

    st.markdown(f"**Found {len(ldf):,} luxury car records in dataset**")

    # Filters
    c1, c2, c3 = st.columns(3)
    with c1:
        brand_opts = ["All"] + sorted(ldf["brand"].unique().tolist())
        sel_brand = st.selectbox("Filter Brand", brand_opts, key="imp_brand")
    with c2:
        city_opts = ["All"] + sorted(ldf["city"].unique().tolist())
        sel_city = st.selectbox("Filter City", city_opts, key="imp_city")
    with c3:
        max_price = st.number_input("Max Price Filter (₹)", 0, 100_000_000,
                                     10_000_000, step=500000)

    fdf = ldf.copy()
    if sel_brand != "All":
        fdf = fdf[fdf["brand"] == sel_brand]
    if sel_city != "All":
        fdf = fdf[fdf["city"] == sel_city]
    fdf = fdf[fdf["price"] <= max_price]

    st.markdown(f"**Filtered: {len(fdf):,} records**")
    st.dataframe(fdf.head(50), width='stretch', hide_index=True)

    if len(fdf) > 0:
        n_import = st.number_input("How many records to import (max 50)?",
                                    1, min(50, len(fdf)), min(10, len(fdf)))
        if st.button("📥 Import Selected Records", width='stretch'):
            import_df = fdf.head(int(n_import))
            imported = 0
            for _, row in import_df.iterrows():
                try:
                    add_vehicle({
                        "brand": str(row.get("brand", "")),
                        "model_name": str(row.get("model_name", "")),
                        "full_model_name": str(row.get("full_model_name", "")),
                        "year": int(row.get("year", 2020)),
                        "purchase_price": float(row.get("price", 0)),
                        "selling_price": float(row.get("price", 0)) * 1.10,
                        "kms_driven": float(row.get("kms_driven", 0)),
                        "fuel_type": str(row.get("fuel_type", "Petrol")),
                        "city": str(row.get("city", "")),
                        "condition_": "Good",
                        "transmission": "Manual",
                        "exterior_colour": "Not Specified",
                        "availability": "Available",
                        "image_url": "",
                        "source": "Kaggle Import"
                    })
                    imported += 1
                except Exception as e:
                    st.warning(f"Skipped one record: {e}")
            st.success(f"✅ Imported {imported} vehicles into dealership inventory.")
            st.info("💡 Please update Purchase Price, Selling Price and other details for imported records.")
