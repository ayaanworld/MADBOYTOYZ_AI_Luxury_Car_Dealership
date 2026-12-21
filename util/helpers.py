"""
MADBOYTOYZ - Utility Helpers
Common helper functions used across modules.
"""

import os
import pandas as pd
import numpy as np
import streamlit as st

# ── Brand Config ──────────────────────────────────────────────────────────────

LUXURY_BRANDS = [
    "Mercedes-Benz", "BMW", "Audi", "Bentley", "Porsche",
    "Lamborghini", "Ferrari", "Rolls-Royce", "McLaren",
    "Aston Martin", "Land Rover", "Jaguar", "Maserati",
    "Lexus", "Volvo", "Infiniti"
]

FUEL_TYPES = ["Petrol", "Diesel", "CNG", "Electric", "Hybrid", "LPG"]

TRANSMISSION_TYPES = ["Manual", "Automatic", "AMT", "DCT", "CVT"]

CONDITION_OPTIONS = ["Excellent", "Very Good", "Good", "Fair", "Poor"]

AVAILABILITY_OPTIONS = ["Available", "Reserved", "Sold", "Under Maintenance"]

ENQUIRY_STATUSES = ["Open", "Follow-up", "Test Drive Scheduled", "Negotiation", "Closed - Won", "Closed - Lost"]

PAYMENT_STATUSES = ["Pending", "Partial", "Completed"]

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")


# ── Dataset Loading ───────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_combined_dataset() -> pd.DataFrame:
    """Load and clean the combined used-car dataset."""
    path = os.path.join(RAW_DIR, "UsedCars_Combined.csv")
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path)
    df = _clean_dataset(df)
    return df


def load_raw_dataset(filename: str) -> pd.DataFrame:
    """Load a specific raw CSV file."""
    path = os.path.join(RAW_DIR, filename)
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)


def _clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Standard cleaning pipeline for the Kaggle dataset."""
    # Normalize column names
    df.columns = (df.columns.str.strip().str.lower()
                  .str.replace(" ", "_", regex=False)
                  .str.replace(r"[^\w]", "_", regex=True)
                  .str.replace(r"_+", "_", regex=True)
                  .str.strip("_"))
    # Drop index-like columns
    for drop_col in ["unnamed__0", "unnamed:_0", "unnamed_0", "id"]:
        if drop_col in df.columns:
            df = df.drop(columns=[drop_col])

    # Rename distance column → kms_driven
    dist_col = [c for c in df.columns if "distance" in c or "kms" in c]
    if dist_col and dist_col[0] != "kms_driven":
        df = df.rename(columns={dist_col[0]: "kms_driven"})

    # Fix types
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["kms_driven"] = pd.to_numeric(df["kms_driven"], errors="coerce")

    # Strip string columns BEFORE filtering (avoids whitespace mismatch)
    str_cols = ["brand", "full_model_name", "model_name", "fuel_type", "city"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Drop missing essentials
    df = df.dropna(subset=["price", "year", "brand"])

    # Remove invalid prices
    df = df[df["price"] > 10_000]
    df = df[df["price"] < 500_000_000]

    # Remove invalid years
    current_year = 2026
    df = df[(df["year"] >= 1990) & (df["year"] <= current_year)]

    # Remove negative/NaN kms (fillna with 0 is intentional — some listings omit kms)
    if "kms_driven" in df.columns:
        df["kms_driven"] = df["kms_driven"].fillna(0)
        df = df[df["kms_driven"] >= 0]

    # Remove duplicates
    df = df.drop_duplicates()

    df = df.reset_index(drop=True)
    return df


def get_luxury_df(df: pd.DataFrame) -> pd.DataFrame:
    """Return only luxury brand records. Brand matching is case-insensitive."""
    if df.empty:
        return df
    # Normalise both sides to title-case for robust matching
    luxury_set = {b.strip() for b in LUXURY_BRANDS}
    return df[df["brand"].isin(luxury_set)].reset_index(drop=True)


def get_luxury_brand_coverage(df: pd.DataFrame) -> dict:
    """Return record counts per luxury brand."""
    ldf = get_luxury_df(df)
    if ldf.empty:
        return {}
    return ldf["brand"].value_counts().to_dict()


# ── Formatting ────────────────────────────────────────────────────────────────

def format_inr(amount: float) -> str:
    """Format a number as Indian Rupees with comma notation."""
    if amount is None or (isinstance(amount, float) and np.isnan(amount)):
        return "₹ N/A"
    if amount >= 1_00_00_000:
        return f"₹ {amount/1_00_00_000:.2f} Cr"
    elif amount >= 1_00_000:
        return f"₹ {amount/1_00_000:.2f} L"
    else:
        return f"₹ {amount:,.0f}"


def format_kms(kms: float) -> str:
    if kms is None or (isinstance(kms, float) and np.isnan(kms)):
        return "N/A km"
    return f"{kms:,.0f} km"


# ── CSS Injection ─────────────────────────────────────────────────────────────

def inject_custom_css():
    st.markdown("""
    <style>
    /* ── MADBOYTOYZ Premium Theme ── */
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #111111 50%, #0d0d0d 100%);
        color: #f0f0f0;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0d0d 0%, #111111 100%);
        border-right: 1px solid #2a0a0a;
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #cc0000;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1a1a1a 0%, #1e1e1e 100%);
        border: 1px solid #2a2a2a;
        border-left: 3px solid #cc0000;
        border-radius: 8px;
        padding: 16px;
    }
    [data-testid="stMetricLabel"] {
        color: #888888 !important;
        font-size: 0.75rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Headers */
    h1, h2, h3 {
        color: #ffffff;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 700;
        letter-spacing: 0.03em;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #cc0000, #990000);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 600;
        letter-spacing: 0.05em;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #e60000, #bb0000);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(204, 0, 0, 0.4);
    }

    /* DataFrames */
    [data-testid="stDataFrame"] {
        border: 1px solid #2a2a2a;
        border-radius: 8px;
    }

    /* Select boxes, inputs */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background-color: #1a1a1a !important;
        border-color: #333333 !important;
        color: #f0f0f0 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #111111;
        border-bottom: 2px solid #cc0000;
    }
    .stTabs [data-baseweb="tab"] {
        color: #888888;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        color: #cc0000 !important;
        border-bottom: 2px solid #cc0000 !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a1a1a;
        border: 1px solid #2a2a2a;
        color: #f0f0f0;
    }

    /* Divider */
    hr {
        border-color: #2a2a2a;
    }

    /* Success / Warning / Error */
    .stSuccess { background-color: #0d2b1a; border-left: 4px solid #00cc66; }
    .stWarning { background-color: #2b1f0d; border-left: 4px solid #cc8800; }
    .stError   { background-color: #2b0d0d; border-left: 4px solid #cc0000; }

    /* Card-style containers */
    .luxury-card {
        background: linear-gradient(135deg, #1a1a1a, #1e1e1e);
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 16px;
    }
    .luxury-card:hover {
        border-color: #cc0000;
    }

    /* Brand badge */
    .brand-badge {
        display: inline-block;
        background: #cc0000;
        color: white;
        padding: 2px 10px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    /* Section header */
    .section-header {
        border-left: 4px solid #cc0000;
        padding-left: 12px;
        margin: 20px 0 16px 0;
        font-size: 1.3rem;
        font-weight: 700;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)


def sidebar_logo():
    """Render the MADBOYTOYZ sidebar branding."""
    st.sidebar.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <div style="font-family:'Rajdhani',sans-serif; font-size:1.8rem; font-weight:800;
                    color:#cc0000; letter-spacing:0.1em; line-height:1.1;">
            MADBOYTOYZ
        </div>
        <div style="font-size:0.65rem; color:#888; letter-spacing:0.18em;
                    text-transform:uppercase; margin-top:4px;">
            SUPERCARS FOR RICH LIFESTYLE
        </div>
        <div style="border-bottom:1px solid #2a0a0a; margin-top:14px;"></div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    """Render a standard page header."""
    st.markdown(f"""
    <div style="margin-bottom:24px;">
        <div style="font-family:'Rajdhani',sans-serif; font-size:2rem; font-weight:800;
                    color:#ffffff; letter-spacing:0.04em;">{title}</div>
        {"<div style='color:#888; font-size:0.9rem; margin-top:4px;'>" + subtitle + "</div>" if subtitle else ""}
        <div style="height:3px; background:linear-gradient(90deg, #cc0000, transparent);
                    margin-top:10px; border-radius:2px;"></div>
    </div>
    """, unsafe_allow_html=True)
