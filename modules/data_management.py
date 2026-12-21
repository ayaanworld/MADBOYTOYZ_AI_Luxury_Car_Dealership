"""
MADBOYTOYZ - Dataset Management Module
Upload, preview, validate and export datasets.
"""

import streamlit as st
import pandas as pd
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (page_header, load_combined_dataset, get_luxury_df,
                            LUXURY_BRANDS, RAW_DIR, PROCESSED_DIR)
from database.db import get_all_vehicles, get_all_customers, get_all_sales

REQUIRED_COLS = {"brand", "year", "price", "fuel_type", "city"}


def render():
    page_header("📁 Dataset Management",
                "Import, validate, preview and export your data")

    tab1, tab2, tab3 = st.tabs(["📂 Dataset Overview", "📤 Upload CSV", "📥 Export Data"])

    with tab1:
        _dataset_overview()
    with tab2:
        _upload_csv()
    with tab3:
        _export_data()


# ── Dataset Overview ──────────────────────────────────────────────────────────

def _dataset_overview():
    df = load_combined_dataset()

    if df.empty:
        st.error("❌ Primary dataset (UsedCars_Combined.csv) not found in data/raw/")
        st.info("Please ensure the Kaggle dataset files are placed in `luxury_car_ai/data/raw/`")
        return

    ldf = get_luxury_df(df)

    st.success(f"✅ Dataset loaded successfully: **{len(df):,} records**")

    # Stats grid
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Records", f"{len(df):,}")
    with c2:
        st.metric("Total Brands", str(df["brand"].nunique()))
    with c3:
        st.metric("Cities", str(df["city"].nunique()))
    with c4:
        st.metric("Luxury Records", f"{len(ldf):,}")

    # Columns info
    st.markdown("#### 📋 Dataset Columns")
    col_info = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        missing = int(df[col].isna().sum())
        unique = int(df[col].nunique())
        sample = str(df[col].dropna().iloc[0]) if df[col].notna().any() else "N/A"
        col_info.append({
            "Column": col, "Type": dtype,
            "Missing": missing, "Unique Values": unique,
            "Sample Value": sample[:50]
        })
    st.dataframe(pd.DataFrame(col_info), width='stretch', hide_index=True)

    # Statistical summary
    st.markdown("#### 📊 Numerical Statistics")
    st.dataframe(df.describe().round(2), width='stretch')

    # Missing value report
    missing_report = df.isnull().sum()
    missing_report = missing_report[missing_report > 0]
    if missing_report.empty:
        st.success("✅ No missing values in the dataset after cleaning.")
    else:
        st.warning("⚠️ Missing Values Found:")
        st.dataframe(missing_report.reset_index().rename(
            columns={"index": "Column", 0: "Missing Count"}),
            width='stretch', hide_index=True)

    # Preview
    st.markdown("#### 👁️ Data Preview (First 20 Rows)")
    st.dataframe(df.head(20), width='stretch', hide_index=True)

    # Luxury brand coverage
    st.markdown("#### 🏎️ Luxury Brand Coverage")
    lux_cov = []
    for brand in LUXURY_BRANDS:
        count = len(df[df["brand"] == brand])
        lux_cov.append({
            "Brand": brand,
            "Records": count,
            "In Dataset": "✅" if count > 0 else "❌",
            "Data Quality": ("✅ Good" if count >= 100 else
                             "⚠️ Limited" if count >= 20 else
                             "❌ Very Limited" if count > 0 else "— Not Found")
        })
    st.dataframe(pd.DataFrame(lux_cov), width='stretch', hide_index=True)

    # Download cleaned dataset
    st.markdown("---")
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    st.download_button(
        "⬇️ Download Cleaned Dataset (CSV)",
        data=csv_buffer.getvalue(),
        file_name="madboytoyz_cleaned_dataset.csv",
        mime="text/csv",
        width='stretch'
    )


# ── Upload CSV ────────────────────────────────────────────────────────────────

def _upload_csv():
    st.markdown("#### 📤 Upload New Dataset File")
    st.info("""
    **Supported Format:** CSV with columns:
    `Id / year / brand / full_model_name / model_name / price / distance_travelled(kms) / fuel_type / city`

    - The file will be saved to `data/raw/` for use by the application.
    - The original Kaggle files are **never modified**.
    - Uploaded files are added as separate sources.
    """)

    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])
    if uploaded is None:
        return

    try:
        preview_df = pd.read_csv(uploaded)
        st.markdown("#### 👁️ File Preview")
        st.dataframe(preview_df.head(10), width='stretch', hide_index=True)
        st.markdown(f"**Shape:** {preview_df.shape[0]:,} rows × {preview_df.shape[1]} columns")

        # Column validation
        found_cols = set(preview_df.columns.str.strip().str.lower().str.replace(" ", "_"))
        missing_required = REQUIRED_COLS - found_cols
        if missing_required:
            st.error(f"❌ Missing required columns: `{', '.join(missing_required)}`")
        else:
            st.success("✅ All required columns found.")

        col_check = []
        for col in preview_df.columns:
            col_check.append({
                "Column": col,
                "Dtype": str(preview_df[col].dtype),
                "Non-null": int(preview_df[col].notna().sum()),
                "Unique": int(preview_df[col].nunique())
            })
        st.dataframe(pd.DataFrame(col_check), width='stretch', hide_index=True)

        # Save option
        save_name = st.text_input("Save as filename (in data/raw/)",
                                   value=uploaded.name.replace(" ", "_"))
        if st.button("💾 Save to data/raw/", width='stretch'):
            if not save_name.endswith(".csv"):
                st.error("Filename must end with .csv")
            else:
                save_path = os.path.join(RAW_DIR, save_name)
                uploaded.seek(0)
                with open(save_path, "wb") as f:
                    f.write(uploaded.read())
                st.success(f"✅ File saved to `data/raw/{save_name}`")

    except Exception as e:
        st.error(f"❌ Failed to read file: {str(e)}")


# ── Export Data ───────────────────────────────────────────────────────────────

def _export_data():
    st.markdown("#### 📥 Export Dealership Data")

    exports = {
        "🚗 Inventory": get_all_vehicles,
        "👥 Customers": get_all_customers,
        "💰 Sales": get_all_sales,
    }

    for name, getter in exports.items():
        st.markdown(f"**{name}**")
        try:
            data = getter()
            if not data:
                st.info(f"No {name.split()[-1].lower()} records to export.")
            else:
                edf = pd.DataFrame(data)
                buf = io.StringIO()
                edf.to_csv(buf, index=False)
                st.download_button(
                    f"⬇️ Export {name} ({len(edf):,} records)",
                    data=buf.getvalue(),
                    file_name=f"madboytoyz_{name.split()[-1].lower()}.csv",
                    mime="text/csv",
                    key=f"export_{name}",
                    width='stretch'
                )
        except Exception as e:
            st.error(f"Export error: {e}")

    st.markdown("---")
    st.markdown("#### 📂 Raw Data Files (`data/raw/`)")
    st.caption(
        "The application reads **only** from `data/raw/`. "
        "Root-level CSV files (if present alongside `luxury_car_ai/`) are the original Kaggle downloads "
        "and are not read by the app. `UsedCars_Combined.csv` is the canonical ML training source. "
        "Note: Kaggle spells the city file as `UsedCars_Banglore.csv` (not Bangalore) — this is preserved as-is."
    )
    if os.path.exists(RAW_DIR):
        raw_files = sorted(f for f in os.listdir(RAW_DIR) if f.endswith(".csv"))
        if raw_files:
            for fname in raw_files:
                fpath = os.path.join(RAW_DIR, fname)
                fsize = os.path.getsize(fpath) / 1024
                is_primary = "⭐ **primary**" if fname == "UsedCars_Combined.csv" else ""
                st.markdown(f"- `{fname}` — {fsize:.1f} KB {is_primary}")
        else:
            st.info("No CSV files in data/raw/")
    else:
        st.info("data/raw/ directory not found.")
