"""
MADBOYTOYZ - Model Training (Build 2 — corrected)
Trains 4 regression models inside full sklearn Pipelines.
Each pipeline = preprocessor (OHE + passthrough) + regressor.
The best-performing pipeline is saved as a single .pkl file.

Key changes from Build 1:
- Each model wrapped in Pipeline(preprocessor, regressor)
- Preprocessing fitted only on X_train (no data leakage)
- Pipeline.predict() used for evaluation — same transform as training
- Complete pipeline (not just the model) saved via save_pipeline()
- Feature importances extracted correctly after OHE
- brand_counts saved alongside pipeline for prediction-time warnings
"""

import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
import joblib

MODEL_DIR          = os.path.join(os.path.dirname(__file__), "..", "models")
BEST_MODEL_PATH    = os.path.join(MODEL_DIR, "best_model.pkl")   # legacy — still written
MODEL_RESULTS_PATH = os.path.join(MODEL_DIR, "model_results.pkl")


def _make_pipeline(preprocessor, regressor) -> Pipeline:
    return Pipeline([("preprocessor", preprocessor), ("regressor", regressor)])


def _evaluate(pipeline: Pipeline, X_test: pd.DataFrame, y_test: np.ndarray) -> dict:
    preds = pipeline.predict(X_test)
    mae   = mean_absolute_error(y_test, preds)
    rmse  = np.sqrt(mean_squared_error(y_test, preds))
    r2    = r2_score(y_test, preds)
    return {"MAE": mae, "RMSE": rmse, "R2": r2}


def _get_feature_importances(pipeline: Pipeline, feature_names: list):
    """
    Safely extract feature importances from a fitted pipeline.
    Returns a dict mapping original feature name → importance, or None.
    """
    regressor = pipeline.named_steps.get("regressor")
    if regressor is None or not hasattr(regressor, "feature_importances_"):
        return None

    preprocessor = pipeline.named_steps.get("preprocessor")
    if preprocessor is None:
        return None

    try:
        ohe_feature_names = preprocessor.get_feature_names_out()
        importances = regressor.feature_importances_

        # Sum importances back to original feature groups
        # CAT_COLS are transformed by OHE, NUM_COLS are passthrough
        from ml.preprocessing import CAT_COLS, NUM_COLS
        result = {}
        for feat in NUM_COLS:
            # find index in ohe_feature_names matching "num__<feat>"
            idxs = [i for i, n in enumerate(ohe_feature_names) if n == f"num__{feat}"]
            result[feat] = float(np.sum(importances[idxs])) if idxs else 0.0
        for feat in CAT_COLS:
            idxs = [i for i, n in enumerate(ohe_feature_names) if n.startswith(f"cat__{feat}_")]
            result[feat] = float(np.sum(importances[idxs])) if idxs else 0.0
        return result
    except Exception:
        return None


def train_all_models(X_df: pd.DataFrame, y: np.ndarray, brand_counts: dict):
    """
    Train 4 pipelines on X_df, y.
    Returns (best_pipeline, summary_dict, best_name).

    summary_dict keys:
      "Linear Regression" | "Decision Tree" | "Random Forest" | "Gradient Boosting"
        → {MAE, RMSE, R2}
      "_best"              → name of best model
      "_feature_importances" → dict or None
      "_brand_counts"      → {brand: count}
    """
    os.makedirs(MODEL_DIR, exist_ok=True)

    from ml.preprocessing import build_pipeline, save_pipeline

    X_train, X_test, y_train, y_test = train_test_split(
        X_df, y, test_size=0.2, random_state=42
    )

    regressors = {
        "Linear Regression":  LinearRegression(),
        "Decision Tree":      DecisionTreeRegressor(max_depth=10, random_state=42),
        "Random Forest":      RandomForestRegressor(n_estimators=100, max_depth=12,
                                                     random_state=42, n_jobs=-1),
        "Gradient Boosting":  GradientBoostingRegressor(n_estimators=150,
                                                         learning_rate=0.1,
                                                         max_depth=6,
                                                         random_state=42),
    }

    results = {}
    pipelines = {}

    for name, regressor in regressors.items():
        preprocessor = build_pipeline()          # fresh preprocessor per model
        pipe = _make_pipeline(preprocessor, regressor)
        pipe.fit(X_train, y_train)
        metrics = _evaluate(pipe, X_test, y_test)
        results[name] = metrics
        pipelines[name] = pipe

    # Select best by R²
    best_name = max(results, key=lambda k: results[k]["R2"])
    best_pipeline = pipelines[best_name]

    # Save best pipeline (complete: preprocessor + regressor)
    save_pipeline(best_pipeline, brand_counts)
    joblib.dump(best_pipeline, BEST_MODEL_PATH)   # legacy path

    # Feature importances for best model
    fi = _get_feature_importances(best_pipeline, list(X_df.columns))

    # Summary
    summary = {name: dict(v) for name, v in results.items()}
    summary["_best"]                 = best_name
    summary["_feature_importances"]  = fi
    summary["_brand_counts"]         = brand_counts
    joblib.dump(summary, MODEL_RESULTS_PATH)

    return best_pipeline, summary, best_name


def load_best_model():
    """Load legacy best_model.pkl — returns None if missing."""
    if not os.path.exists(BEST_MODEL_PATH):
        return None
    return joblib.load(BEST_MODEL_PATH)


def load_model_results() -> dict:
    if not os.path.exists(MODEL_RESULTS_PATH):
        return {}
    return joblib.load(MODEL_RESULTS_PATH)


def model_is_trained() -> bool:
    from ml.preprocessing import PIPELINE_PATH
    return os.path.exists(PIPELINE_PATH)
