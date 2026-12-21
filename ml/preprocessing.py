"""
MADBOYTOYZ - ML Preprocessing (Build 2 — corrected)
Uses a full sklearn Pipeline with OneHotEncoder(handle_unknown='ignore')
so that training and prediction share exactly the same transformation.

Key changes from Build 1:
- Replaced manual LabelEncoder loop with ColumnTransformer + Pipeline
- Unseen categories at prediction time map to all-zero OHE vectors (safe)
- Pipeline saved as a single .pkl — no separate encoders file needed
- Brand coverage warnings computed from training data at fit time
"""

import os
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import joblib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import load_combined_dataset, LUXURY_BRANDS, PROCESSED_DIR

PIPELINE_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "pipeline.pkl")
# ENCODER_PATH is obsolete (Build 1 artifact) — kept as a named constant only so
# that any stale import of "ENCODER_PATH" does not raise NameError.
ENCODER_PATH  = os.path.join(os.path.dirname(__file__), "..", "models", "encoders.pkl")

FEATURE_COLS = ["brand", "model_name", "year", "kms_driven", "fuel_type", "city"]
TARGET_COL   = "price"
CAT_COLS     = ["brand", "model_name", "fuel_type", "city"]
NUM_COLS     = ["year", "kms_driven"]

MIN_RECORDS_FOR_RELIABLE_PREDICTION = 20   # per brand


def load_and_prepare(luxury_only: bool = False):
    """
    Load and clean the dataset.
    Returns (df, warning_message).
    Falls back to full dataset when luxury subset is too small.
    """
    df = load_combined_dataset()
    if df.empty:
        return df, "❌ Dataset not found. Place UsedCars_Combined.csv in data/raw/"

    if luxury_only:
        ldf = df[df["brand"].isin(LUXURY_BRANDS)].copy()
        if len(ldf) < 100:
            return df, (
                f"⚠️ Luxury-only subset has only {len(ldf)} records "
                f"(minimum 100 required for reliable ML). "
                f"Using full mixed-market dataset ({len(df):,} records) instead."
            )
        return ldf, f"ℹ️ Training on luxury-only subset ({len(ldf):,} records)."

    return df, f"ℹ️ Training on full mixed-market dataset ({len(df):,} records)."


def build_pipeline() -> Pipeline:
    """
    Build a fresh sklearn preprocessing + placeholder Pipeline.
    The pipeline's preprocessor handles OHE for categoricals
    and passthrough for numerics. The final estimator is added
    by train_model.py.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
            ("num", "passthrough", NUM_COLS),
        ],
        remainder="drop",
    )
    return preprocessor


def prepare_X_y(df: pd.DataFrame):
    """
    Extract clean feature DataFrame and target array from df.
    Returns (X_df, y, brand_counts_dict).
    """
    df = df.copy()

    # Verify columns
    for col in FEATURE_COLS + [TARGET_COL]:
        if col not in df.columns:
            raise ValueError(f"Required column '{col}' not found in dataset.")

    df = df[FEATURE_COLS + [TARGET_COL]].dropna()

    # Remove extreme price outliers (1st–99th percentile)
    q1, q3 = df[TARGET_COL].quantile(0.01), df[TARGET_COL].quantile(0.99)
    df = df[(df[TARGET_COL] >= q1) & (df[TARGET_COL] <= q3)]

    # Clip kms to realistic range
    df["kms_driven"] = df["kms_driven"].clip(0, 500_000)

    # Ensure correct types for categorical columns
    for col in CAT_COLS:
        df[col] = df[col].astype(str).str.strip()

    # Ensure numeric types
    df["year"] = df["year"].astype(float)
    df["kms_driven"] = df["kms_driven"].astype(float)
    df[TARGET_COL] = df[TARGET_COL].astype(float)

    brand_counts = df["brand"].value_counts().to_dict()

    X_df = df[FEATURE_COLS].reset_index(drop=True)
    y    = df[TARGET_COL].values

    return X_df, y, brand_counts


def save_pipeline(pipeline, brand_counts: dict):
    """Save the fitted pipeline + metadata."""
    os.makedirs(os.path.dirname(PIPELINE_PATH), exist_ok=True)
    joblib.dump({"pipeline": pipeline, "brand_counts": brand_counts}, PIPELINE_PATH)


def load_pipeline():
    """
    Load the saved pipeline bundle.
    Returns (pipeline, brand_counts) or (None, {}) if not found.
    """
    if not os.path.exists(PIPELINE_PATH):
        return None, {}
    bundle = joblib.load(PIPELINE_PATH)
    return bundle.get("pipeline"), bundle.get("brand_counts", {})


def build_prediction_input(brand: str, model_name: str, year: int,
                            kms: float, fuel_type: str, city: str) -> pd.DataFrame:
    """
    Build a single-row DataFrame suitable for pipeline.predict().
    Keeps column names and dtypes identical to training data.
    """
    return pd.DataFrame([{
        "brand":      str(brand).strip(),
        "model_name": str(model_name).strip(),
        "year":       float(year),
        "kms_driven": float(np.clip(kms, 0, 500_000)),
        "fuel_type":  str(fuel_type).strip(),
        "city":       str(city).strip(),
    }])


def get_brand_warnings(brand: str, brand_counts: dict) -> list:
    """Return human-readable warnings based on brand coverage."""
    warnings = []
    is_luxury = brand in LUXURY_BRANDS
    count = brand_counts.get(brand, 0)

    if is_luxury:
        if count == 0:
            warnings.append(
                f"⚠️ **{brand}** is not present in the training dataset. "
                f"The prediction is extrapolated from other brands and is highly uncertain."
            )
        elif count < MIN_RECORDS_FOR_RELIABLE_PREDICTION:
            warnings.append(
                f"⚠️ **{brand}** has only **{count}** records in the training dataset "
                f"(minimum {MIN_RECORDS_FOR_RELIABLE_PREDICTION} recommended). "
                f"Prediction uncertainty is high for this brand."
            )
        else:
            warnings.append(
                f"ℹ️ **{brand}** has **{count}** records in training data. "
                f"Prediction is an estimate based on the Indian used-car market."
            )
    elif count == 0:
        warnings.append(
            f"⚠️ **{brand}** was not seen during training. "
            f"The prediction is based on similar cars in the dataset."
        )

    return warnings


# ── Legacy compatibility ──────────────────────────────────────────────────────
# These stubs allow predict.py to remain backward-compatible during migration.

def load_encoders() -> dict:
    """Legacy stub — returns empty dict. Pipeline is used instead."""
    return {}


def save_encoders(encoders: dict):
    """Legacy stub — no-op. Pipeline handles all encoding."""
    pass
