"""
MADBOYTOYZ - Prediction Interface (Build 2 — corrected)
Uses the saved sklearn Pipeline for safe, consistent predictions.

Key changes from Build 1:
- Uses load_pipeline() instead of load_encoders() + load_best_model()
- Builds input as a DataFrame (column names preserved — no index mismatch)
- Unseen brands/models handled by OHE(handle_unknown='ignore') — no silent fallback
- Brand coverage warnings use real brand_counts from training data
- LUXURY_BRANDS imported from utils.helpers (correct location)
"""

import os
import numpy as np
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import LUXURY_BRANDS
from ml.preprocessing import (
    load_pipeline, build_prediction_input,
    get_brand_warnings, FEATURE_COLS
)
from ml.train_model import load_model_results, model_is_trained


def predict_price(brand: str, model_name: str, year: int, kms: float,
                  fuel_type: str, city: str) -> dict:
    """
    Predict the resale price for a vehicle using the saved pipeline.

    Returns dict:
        price            : float | None
        model_used       : str
        metrics          : {MAE, RMSE, R2}
        warnings         : [str]
        is_luxury        : bool
        feature_importances : dict | None
        error            : str | None
    """
    result = {
        "price": None,
        "model_used": None,
        "metrics": {},
        "warnings": [],
        "is_luxury": brand in LUXURY_BRANDS,
        "feature_importances": None,
        "error": None,
    }

    if not model_is_trained():
        result["error"] = (
            "No trained model found. "
            "Go to AI Price Prediction → Train Model tab and click Start Training."
        )
        return result

    pipeline, brand_counts = load_pipeline()
    if pipeline is None:
        result["error"] = "Pipeline file is corrupted or missing. Please retrain."
        return result

    model_results = load_model_results()

    # Brand coverage warnings
    result["warnings"].extend(get_brand_warnings(brand, brand_counts))

    # Build input DataFrame (same column names and dtypes as training)
    try:
        X_input = build_prediction_input(brand, model_name, year, kms, fuel_type, city)
    except Exception as e:
        result["error"] = f"Input construction error: {str(e)}"
        return result

    # Predict
    try:
        predicted = float(pipeline.predict(X_input)[0])
        predicted = max(predicted, 10_000)   # floor at ₹10,000
        result["price"] = predicted
    except Exception as e:
        result["error"] = f"Prediction error: {str(e)}"
        return result

    # Attach model metadata
    best_name = model_results.get("_best", "Unknown")
    result["model_used"] = best_name
    if best_name in model_results:
        m = model_results[best_name]
        result["metrics"] = {
            "MAE":  m.get("MAE"),
            "RMSE": m.get("RMSE"),
            "R2":   m.get("R2"),
        }

    result["feature_importances"] = model_results.get("_feature_importances")

    result["warnings"].append(
        "📋 This prediction is an estimate based on historical Indian used-car market data. "
        "It is not a certified valuation. Actual market price depends on vehicle condition, "
        "documentation, negotiation and current market demand."
    )

    return result
