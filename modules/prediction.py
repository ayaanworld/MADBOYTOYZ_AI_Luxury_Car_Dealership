"""
MADBOYTOYZ - AI Price Prediction Module
Train ML models and predict car resale prices.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, page_header, LUXURY_BRANDS, FUEL_TYPES,
                            load_combined_dataset, get_luxury_df)
from utils.visualizations import bar_chart, scatter_chart
from ml.preprocessing import (load_and_prepare, prepare_X_y,
                                save_encoders, load_encoders, FEATURE_COLS)
from ml.train_model import (train_all_models, load_model_results,
                             model_is_trained)
from ml.predict import predict_price


def render():
    page_header("🤖 AI Price Prediction",
                "Machine learning-powered resale price estimation for luxury cars")

    tab1, tab2, tab3 = st.tabs(["🎯 Predict Price", "🏋️ Train Model", "📊 Model Performance"])

    with tab1:
        _predict_tab()
    with tab2:
        _train_tab()
    with tab3:
        _performance_tab()


# ── Prediction Tab ────────────────────────────────────────────────────────────

def _predict_tab():
    st.markdown("#### 🔮 Estimate Car Resale Price")

    if not model_is_trained():
        st.warning("⚠️ No trained model found. Please go to the **Train Model** tab first.")
        return

    df = load_combined_dataset()

    c1, c2 = st.columns(2)
    with c1:
        all_brands = sorted(df["brand"].unique().tolist()) if not df.empty else LUXURY_BRANDS
        brand = st.selectbox("Car Brand *", all_brands)
    with c2:
        if not df.empty and brand:
            models_for_brand = sorted(df[df["brand"] == brand]["model_name"].unique().tolist())
        else:
            models_for_brand = []
        if models_for_brand:
            model_name = st.selectbox("Car Model *", models_for_brand)
        else:
            model_name = st.text_input("Car Model *", placeholder="Type model name")

    c1, c2, c3 = st.columns(3)
    with c1:
        year = st.number_input("Manufacturing Year *", 1995, 2026, 2019)
    with c2:
        kms = st.number_input("Kilometres Driven *", 0, 500000, 25000, step=1000)
    with c3:
        fuel = st.selectbox("Fuel Type *", FUEL_TYPES)

    cities = sorted(df["city"].unique().tolist()) if not df.empty else ["Mumbai", "Delhi", "Bangalore"]
    city = st.selectbox("City *", cities)

    # Brand data coverage info
    if not df.empty and brand:
        brand_count = len(df[df["brand"] == brand])
        is_luxury = brand in LUXURY_BRANDS
        if is_luxury:
            st.markdown(f"""
            <div style="background:#1a1a0a; border:1px solid #554400; border-radius:6px; padding:10px; margin:8px 0;">
                🏎️ <strong style="color:#cc8800;">Luxury Brand Detected:</strong> {brand} 
                has <strong>{brand_count:,}</strong> records in training data.
                {"⚠️ Limited data — prediction uncertainty is higher." if brand_count < 100 else "✅ Reasonable data coverage."}
            </div>
            """, unsafe_allow_html=True)

    if st.button("🔮 Predict Resale Price", width='stretch', type="primary"):
        with st.spinner("Running AI prediction..."):
            result = predict_price(brand, str(model_name), year, float(kms), fuel, city)

        if result.get("error"):
            st.error(f"❌ {result['error']}")
            return

        # Warnings
        for w in result.get("warnings", []):
            if "⚠️" in w:
                st.warning(w)
            else:
                st.info(w)

        # Result card
        price = result["price"]
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#1a0a0a,#200a0a);
                    border:2px solid #cc0000; border-radius:12px;
                    padding:28px; margin:16px 0; text-align:center;">
            <div style="color:#888; font-size:0.85rem; letter-spacing:0.1em; text-transform:uppercase;">
                Estimated Resale Price
            </div>
            <div style="font-family:'Rajdhani',sans-serif; font-size:3rem;
                        font-weight:800; color:#cc0000; margin:8px 0;">
                {format_inr(price)}
            </div>
            <div style="color:#aaa; font-size:0.8rem;">
                {brand} {model_name} · {year} · {kms:,} km · {fuel} · {city}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Confidence range
        metrics = result.get("metrics", {})
        mae = metrics.get("MAE", 0)
        if mae:
            low = max(0, price - mae)
            high = price + mae
            st.markdown(f"""
            <div style="background:#111; border:1px solid #333; border-radius:8px;
                        padding:14px; margin:8px 0;">
                📊 <strong>Confidence Range (±MAE):</strong>
                {format_inr(low)} — {format_inr(high)}
                &nbsp;&nbsp;|&nbsp;&nbsp;
                <strong>Model:</strong> {result.get('model_used', 'N/A')}
            </div>
            """, unsafe_allow_html=True)

        # Feature importances (dict of feature→importance from Build 2 pipeline)
        fi = result.get("feature_importances")
        if fi and isinstance(fi, dict):
            st.markdown("##### 📈 Feature Importance")
            fi_df = pd.DataFrame(list(fi.items()), columns=["Feature", "Importance"])
            fi_df = fi_df.sort_values("Importance", ascending=False)
            fig = bar_chart(fi_df["Feature"].tolist(),
                            fi_df["Importance"].tolist(),
                            title="Feature Importance (Best Model)",
                            xlabel="Feature", ylabel="Importance Score")
            st.plotly_chart(fig, width='stretch')


# ── Training Tab ──────────────────────────────────────────────────────────────

def _train_tab():
    st.markdown("#### 🏋️ Train AI Price Prediction Model")
    st.info("""
    This trains 4 ML models on the Kaggle used-car dataset:
    - Linear Regression, Decision Tree, Random Forest, Gradient Boosting
    - The best model (highest R²) is saved automatically.
    - Training uses 80% of data; 20% is held out for evaluation.
    """)

    df = load_combined_dataset()
    if df.empty:
        st.error("❌ Dataset not found. Please upload it in Dataset Management.")
        return

    ldf = get_luxury_df(df)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total Records", f"{len(df):,}")
    with c2:
        st.metric("Luxury Records", f"{len(ldf):,}")
    with c3:
        st.metric("Total Brands", f"{df['brand'].nunique():,}")

    st.markdown("---")
    use_full = st.radio(
        "Training Dataset",
        ["Full mixed-market dataset (recommended — more data, better generalization)",
         "Luxury-only subset (smaller, luxury-specific — may have insufficient data)"],
        index=0
    )
    luxury_only = "luxury-only" in use_full.lower()

    if st.button("🚀 Start Training", width='stretch', type="primary"):
        with st.spinner("Loading and preparing data..."):
            X_df_raw, warning_msg = load_and_prepare(luxury_only=luxury_only)
            st.info(warning_msg)

            if X_df_raw.empty:
                st.error("No data available after filtering.")
                return

            try:
                X_df, y, brand_counts = prepare_X_y(X_df_raw)
            except ValueError as ve:
                st.error(f"❌ Data preparation error: {ve}")
                return
            st.info(f"✅ Data ready: {len(X_df):,} training samples, {len(FEATURE_COLS)} features")

        progress = st.progress(0, text="Training models…")
        with st.spinner("Training models — this may take 1–3 minutes…"):
            progress.progress(10, text="Training…")
            best_model, results, best_name = train_all_models(X_df, y, brand_counts)
            progress.progress(100, text="Training complete!")

        st.success(f"✅ Training complete! Best model: **{best_name}**")

        # Show comparison table
        metrics_data = []
        for name in ["Linear Regression", "Decision Tree", "Random Forest", "Gradient Boosting"]:
            if name in results:
                r = results[name]
                metrics_data.append({
                    "Model": name,
                    "MAE (₹)": f"{r['MAE']:,.0f}",
                    "RMSE (₹)": f"{r['RMSE']:,.0f}",
                    "R² Score": f"{r['R2']:.4f}",
                    "Best": "⭐" if name == best_name else ""
                })
        st.dataframe(pd.DataFrame(metrics_data), width='stretch', hide_index=True)


# ── Performance Tab ───────────────────────────────────────────────────────────

def _performance_tab():
    st.markdown("#### 📊 Model Performance Report")

    if not model_is_trained():
        st.warning("⚠️ No trained model found. Train the model first.")
        return

    results = load_model_results()
    best_name = results.get("_best", "Unknown")

    model_names = ["Linear Regression", "Decision Tree", "Random Forest", "Gradient Boosting"]
    metrics_data = []
    for name in model_names:
        if name in results:
            r = results[name]
            metrics_data.append({
                "Model": name,
                "MAE (₹)": r.get("MAE", 0),
                "RMSE (₹)": r.get("RMSE", 0),
                "R² Score": r.get("R2", 0),
            })

    if not metrics_data:
        st.error("No results found. Please retrain.")
        return

    mdf = pd.DataFrame(metrics_data)

    st.markdown(f"**Best Model: {best_name}**")
    c1, c2, c3 = st.columns(3)
    best_row = mdf[mdf["Model"] == best_name]
    if not best_row.empty:
        with c1:
            st.metric("MAE", format_inr(best_row["MAE (₹)"].values[0]))
        with c2:
            st.metric("RMSE", format_inr(best_row["RMSE (₹)"].values[0]))
        with c3:
            st.metric("R² Score", f"{best_row['R² Score'].values[0]:.4f}")

    # R² comparison
    fig = bar_chart(mdf["Model"].tolist(),
                    mdf["R² Score"].tolist(),
                    title="R² Score Comparison (Higher is Better)",
                    xlabel="Model", ylabel="R²")
    st.plotly_chart(fig, width='stretch')

    # MAE comparison
    fig2 = bar_chart(mdf["Model"].tolist(),
                     (mdf["MAE (₹)"] / 1000).tolist(),
                     title="Mean Absolute Error — Thousands ₹ (Lower is Better)",
                     xlabel="Model", ylabel="MAE (₹ 000s)")
    st.plotly_chart(fig2, width='stretch')

    # Feature importances (dict from Build 2 pipeline)
    fi = results.get("_feature_importances")
    if fi and isinstance(fi, dict):
        fi_df = pd.DataFrame(list(fi.items()), columns=["Feature", "Importance"])
        fi_df = fi_df.sort_values("Importance", ascending=False)
        fig3 = bar_chart(fi_df["Feature"].tolist(),
                         fi_df["Importance"].tolist(),
                         title=f"Feature Importances ({best_name})",
                         xlabel="Feature", ylabel="Importance")
        st.plotly_chart(fig3, width='stretch')

    st.markdown("""
    ---
    **Evaluation Methodology:**
    - Train / Test Split: 80% / 20% (stratified random split, `random_state=42`)
    - Target Variable: `price` (Indian Rupees)
    - Outliers removed using 1st–99th percentile filtering
    - Categorical encoding: One-Hot Encoding (OHE, handle_unknown='ignore')
    - **MAE** = Mean Absolute Error | **RMSE** = Root Mean Squared Error | **R²** = Coefficient of Determination
    """)
