"""
MADBOYTOYZ - AI Smart Deal Advisor
Evaluates whether a deal is good, fair or overpriced.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, page_header, LUXURY_BRANDS, FUEL_TYPES,
                            CONDITION_OPTIONS, load_combined_dataset)
from ml.predict import predict_price
from ml.train_model import model_is_trained


# ── Deal Classification Rules ─────────────────────────────────────────────────
# Thresholds can be adjusted here without touching business logic.
DEAL_THRESHOLDS = {
    "great_deal":    -15.0,   # asking price is >15% below market
    "good_deal":     -5.0,    # 5-15% below market
    "fair_deal":      5.0,    # within ±5% of market
    "above_market":  15.0,    # 5-15% above market
    # above 15% → overpriced
}


def classify_deal(pct_diff: float) -> tuple:
    """Returns (label, color, negotiation_tip)"""
    if pct_diff <= DEAL_THRESHOLDS["great_deal"]:
        return ("🟢 GREAT DEAL", "#00cc66",
                "This vehicle is priced significantly below market estimate. "
                "Consider moving quickly — excellent value for money.")
    elif pct_diff <= DEAL_THRESHOLDS["good_deal"]:
        return ("🟩 GOOD DEAL", "#44cc44",
                "Price is moderately below market. This is a good opportunity. "
                "Minimal negotiation needed.")
    elif pct_diff <= DEAL_THRESHOLDS["fair_deal"]:
        return ("🟡 FAIR PRICE", "#ccaa00",
                "Asking price is in line with market estimate. "
                "Some negotiation is possible — try 3-5% discount.")
    elif pct_diff <= DEAL_THRESHOLDS["above_market"]:
        return ("🟠 ABOVE MARKET", "#cc6600",
                "Price is moderately above market estimate. "
                "Negotiate firmly. Aim for 8-12% discount from asking price.")
    else:
        return ("🔴 OVERPRICED", "#cc0000",
                "Asking price is significantly above market estimate. "
                "Negotiate aggressively or reconsider the purchase.")


def render():
    page_header("🤝 AI Smart Deal Advisor",
                "AI-powered deal evaluation — know if the price is right before you buy")

    st.info("""
    **How it works:** Enter the car details and the seller's asking price.
    The AI compares it against the trained market model and gives you a deal rating.
    *This is a decision-support tool. It is not a guaranteed market valuation.*
    """)

    if not model_is_trained():
        st.warning("⚠️ No trained model found. Please train the AI model in the **AI Price Prediction** section first.")
        return

    df = load_combined_dataset()

    # ── Input Form ────────────────────────────────────────────────────────────
    with st.form("deal_advisor_form"):
        st.markdown("#### 🚗 Vehicle Details")
        c1, c2 = st.columns(2)
        with c1:
            all_brands = sorted(df["brand"].unique().tolist()) if not df.empty else LUXURY_BRANDS
            brand = st.selectbox("Brand *", all_brands)
        with c2:
            if not df.empty:
                models_list = sorted(df[df["brand"] == brand]["model_name"].unique().tolist())
            else:
                models_list = []
            if models_list:
                model_name = st.selectbox("Model *", models_list)
            else:
                model_name = st.text_input("Model *", placeholder="Type model name")

        c1, c2, c3 = st.columns(3)
        with c1:
            year = st.number_input("Year *", 1990, 2026, 2019)
        with c2:
            kms = st.number_input("Kilometres Driven *", 0, 500000, 30000, step=1000)
        with c3:
            fuel = st.selectbox("Fuel Type *", FUEL_TYPES)

        cities = sorted(df["city"].unique().tolist()) if not df.empty else ["Mumbai", "Delhi"]
        c1, c2 = st.columns(2)
        with c1:
            city = st.selectbox("City *", cities)
        with c2:
            condition = st.selectbox("Vehicle Condition", CONDITION_OPTIONS, index=2)

        st.markdown("#### 💰 Deal Details")
        c1, c2 = st.columns(2)
        with c1:
            asking_price = st.number_input("Seller Asking Price (₹) *", 0.0, 1e9,
                                            2_000_000.0, step=50000.0)
        with c2:
            st.markdown("""
            <div style="background:#1a1a1a; border:1px solid #333; border-radius:6px;
                        padding:12px; margin-top:8px; font-size:0.85rem; color:#888;">
                💡 Leave market price at 0 to use AI estimation automatically.
            </div>
            """, unsafe_allow_html=True)
            manual_market = st.number_input("Known Market Price (₹) — optional", 0.0, 1e9,
                                             0.0, step=50000.0)

        submitted = st.form_submit_button("🔍 Evaluate Deal", width='stretch')

    if not submitted:
        return

    # ── Run Evaluation ────────────────────────────────────────────────────────
    if asking_price <= 0:
        st.error("❌ Asking price must be greater than zero.")
        return

    with st.spinner("Analysing deal..."):
        result = predict_price(brand, str(model_name), year, float(kms), fuel, city)

    if result.get("error"):
        st.error(f"❌ AI Model Error: {result['error']}")
        return

    ai_price = result["price"]
    # Use manual market price if provided
    market_price = manual_market if manual_market > 0 else ai_price

    price_diff = asking_price - market_price
    pct_diff = (price_diff / market_price) * 100 if market_price > 0 else 0

    label, color, tip = classify_deal(pct_diff)

    # ── Condition Adjustment (manual, transparent) ────────────────────────────
    condition_adjustments = {
        "Excellent": 1.05, "Very Good": 1.02, "Good": 1.0,
        "Fair": 0.95, "Poor": 0.88
    }
    cond_factor = condition_adjustments.get(condition, 1.0)
    adjusted_market = market_price * cond_factor
    negotiation_low = max(0, asking_price * 0.90)
    negotiation_high = asking_price * 0.97

    # Warnings from prediction
    for w in result.get("warnings", []):
        if "⚠️" in w:
            st.warning(w)
        else:
            st.info(w)

    # ── Main Result Card ──────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#111,#1a1a1a); border:2px solid {color};
                border-radius:14px; padding:28px; margin:16px 0;">
        <div style="text-align:center;">
            <div style="font-family:'Rajdhani',sans-serif; font-size:2rem;
                        font-weight:800; color:{color};">{label}</div>
            <div style="color:#aaa; font-size:0.85rem; margin:4px 0;">
                {brand} {model_name} · {year} · {int(kms):,} km · {condition} condition
            </div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; margin-top:20px; text-align:center;">
            <div style="background:#111; border-radius:8px; padding:14px;">
                <div style="color:#888; font-size:0.75rem; text-transform:uppercase;">Asking Price</div>
                <div style="font-size:1.5rem; font-weight:700; color:white;">{format_inr(asking_price)}</div>
            </div>
            <div style="background:#111; border-radius:8px; padding:14px;">
                <div style="color:#888; font-size:0.75rem; text-transform:uppercase;">AI Market Estimate</div>
                <div style="font-size:1.5rem; font-weight:700; color:#cc0000;">{format_inr(market_price)}</div>
            </div>
            <div style="background:#111; border-radius:8px; padding:14px;">
                <div style="color:#888; font-size:0.75rem; text-transform:uppercase;">Difference</div>
                <div style="font-size:1.5rem; font-weight:700; color:{color};">
                    {'▲' if price_diff >= 0 else '▼'} {abs(pct_diff):.1f}%
                    <br/><span style="font-size:0.9rem;">{format_inr(abs(price_diff))}</span>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Advice Sections ───────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div style="background:#1a1a1a; border:1px solid #333; border-radius:10px; padding:16px;">
            <div style="color:#cc0000; font-weight:700; margin-bottom:8px;">💡 Deal Assessment</div>
            <div style="color:#ddd; font-size:0.88rem;">{tip}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="background:#1a1a1a; border:1px solid #333; border-radius:10px; padding:16px;">
            <div style="color:#cc0000; font-weight:700; margin-bottom:8px;">🤝 Negotiation Range</div>
            <div style="color:#ddd; font-size:0.88rem;">
                Suggested offer range:<br/>
                <strong>{format_inr(negotiation_low)}</strong> — <strong>{format_inr(negotiation_high)}</strong><br/>
                <span style="color:#888; font-size:0.8rem;">(−10% to −3% from asking price)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Condition adjustment info
    if cond_factor != 1.0:
        st.markdown(f"""
        <div style="background:#111; border:1px solid #333; border-radius:8px;
                    padding:12px; margin:8px 0; font-size:0.85rem; color:#aaa;">
            🔧 <strong>Condition Adjustment:</strong> {condition} condition applies a
            {(cond_factor-1)*100:+.0f}% factor → Condition-adjusted estimate:
            <strong style="color:white;">{format_inr(adjusted_market)}</strong>
            <br/><em>These are configurable rules — not a certified appraisal.</em>
        </div>
        """, unsafe_allow_html=True)

    # Model metrics
    metrics = result.get("metrics", {})
    if metrics:
        st.markdown(f"""
        <div style="background:#111; border:1px solid #2a2a2a; border-radius:8px;
                    padding:12px; font-size:0.82rem; color:#888; margin-top:12px;">
            📊 <strong>Model used:</strong> {result.get('model_used', 'N/A')} &nbsp;|&nbsp;
            <strong>R²:</strong> {metrics.get('R2', 0):.4f} &nbsp;|&nbsp;
            <strong>MAE:</strong> {format_inr(metrics.get('MAE', 0))} &nbsp;|&nbsp;
            <strong>RMSE:</strong> {format_inr(metrics.get('RMSE', 0))}
        </div>
        """, unsafe_allow_html=True)

    st.caption("⚠️ All estimates are based on historical market data. Actual resale value may vary based on market conditions, maintenance history, documentation and negotiation.")
