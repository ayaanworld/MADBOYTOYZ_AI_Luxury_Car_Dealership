"""
MADBOYTOYZ - Smart Car Recommendations
Content-based filtering for luxury car recommendations.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.helpers import (format_inr, format_kms, page_header,
                            LUXURY_BRANDS, FUEL_TYPES, load_combined_dataset,
                            get_luxury_df)
from utils.visualizations import bar_chart, scatter_chart


def _score_vehicles(df: pd.DataFrame, prefs: dict) -> pd.DataFrame:
    """
    Score each vehicle in df against user preferences.
    Returns df with 'match_score' column, sorted descending.
    """
    df = df.copy()
    scores = np.zeros(len(df))

    # Budget match (0-30 pts)
    min_b = prefs.get("min_budget", 0)
    max_b = prefs.get("max_budget", 1e9)
    budget_mask = (df["price"] >= min_b) & (df["price"] <= max_b)
    scores += budget_mask.astype(float) * 30

    # Brand preference (0-25 pts)
    if prefs.get("brand") and prefs["brand"] != "Any":
        scores += (df["brand"] == prefs["brand"]).astype(float) * 25

    # Model preference (0-20 pts)
    if prefs.get("model_name") and prefs["model_name"] != "Any":
        scores += (df["model_name"].str.contains(
            prefs["model_name"], case=False, na=False)).astype(float) * 20

    # Year preference (0-10 pts)
    pref_year = prefs.get("year_min", 2015)
    scores += (df["year"] >= pref_year).astype(float) * 10

    # Kms preference (0-10 pts)
    max_kms = prefs.get("max_kms", 500000)
    scores += (df["kms_driven"] <= max_kms).astype(float) * 10

    # Fuel type (0-5 pts)
    if prefs.get("fuel_type") and prefs["fuel_type"] != "Any":
        scores += (df["fuel_type"] == prefs["fuel_type"]).astype(float) * 5

    # City (0-5 pts — nice to have)
    if prefs.get("city") and prefs["city"] != "Any":
        scores += (df["city"] == prefs["city"]).astype(float) * 5

    df["match_score"] = scores
    df["match_pct"] = (scores / 105 * 100).round(1)
    return df.sort_values("match_score", ascending=False).reset_index(drop=True)


def _explain_match(row: pd.Series, prefs: dict) -> str:
    """Generate a human-readable explanation for a recommendation."""
    reasons = []
    min_b = prefs.get("min_budget", 0)
    max_b = prefs.get("max_budget", 1e9)
    if min_b <= row["price"] <= max_b:
        reasons.append(f"✅ Price {format_inr(row['price'])} fits your budget")
    else:
        reasons.append(f"⚠️ Price {format_inr(row['price'])} is outside your budget")
    if prefs.get("brand") not in ("Any", None, "") and row["brand"] == prefs["brand"]:
        reasons.append(f"✅ Matches your preferred brand: {row['brand']}")
    if row["kms_driven"] <= prefs.get("max_kms", 500000):
        reasons.append(f"✅ {format_kms(row['kms_driven'])} — within your km limit")
    if row["year"] >= prefs.get("year_min", 2015):
        reasons.append(f"✅ Year {int(row['year'])} meets your minimum year preference")
    if prefs.get("fuel_type") not in ("Any", None, "") and row["fuel_type"] == prefs["fuel_type"]:
        reasons.append(f"✅ Fuel type matches: {row['fuel_type']}")
    return " · ".join(reasons)


def render():
    page_header("💡 Smart Car Recommendations",
                "AI-powered luxury car matching based on your preferences")

    df = load_combined_dataset()
    if df.empty:
        st.error("Dataset not loaded.")
        return

    ldf = get_luxury_df(df)

    # ── Preference Panel ───────────────────────────────────────────────────────
    with st.form("recommendation_form"):
        st.markdown("#### 🎯 Set Your Preferences")
        c1, c2 = st.columns(2)
        with c1:
            min_budget = st.number_input("Minimum Budget (₹)", 0, 500_000_000,
                                          500_000, step=100000)
            max_budget = st.number_input("Maximum Budget (₹)", 0, 500_000_000,
                                          5_000_000, step=100000)
            brand_opts = ["Any"] + sorted(LUXURY_BRANDS)
            pref_brand = st.selectbox("Preferred Brand", brand_opts)
            if pref_brand != "Any" and not ldf.empty:
                model_opts = ["Any"] + sorted(
                    ldf[ldf["brand"] == pref_brand]["model_name"].unique().tolist())
            else:
                model_opts = ["Any"]
            pref_model = st.selectbox("Preferred Model", model_opts)
        with c2:
            year_min = st.number_input("Minimum Manufacturing Year", 1990, 2026, 2015)
            max_kms = st.number_input("Maximum Kilometres Driven", 0, 500000,
                                       100000, step=5000)
            fuel_opts = ["Any"] + FUEL_TYPES
            pref_fuel = st.selectbox("Fuel Type", fuel_opts)
            city_opts = ["Any"] + sorted(df["city"].unique().tolist())
            pref_city = st.selectbox("Preferred City", city_opts)

        luxury_only = st.checkbox("Show luxury brands only", value=True)
        submitted = st.form_submit_button("🔍 Find Matching Cars", width='stretch')

    if not submitted:
        st.info("💡 Set your preferences above and click **Find Matching Cars**.")
        return

    # Validate budget
    if min_budget > max_budget:
        st.error("❌ Minimum budget cannot exceed maximum budget.")
        return

    prefs = {
        "min_budget": min_budget,
        "max_budget": max_budget,
        "brand": pref_brand,
        "model_name": pref_model,
        "year_min": year_min,
        "max_kms": max_kms,
        "fuel_type": pref_fuel,
        "city": pref_city,
    }

    source_df = ldf if luxury_only else df
    if source_df.empty:
        st.warning("No records available for recommendation.")
        return

    # Score & rank
    scored = _score_vehicles(source_df, prefs)
    top_matches = scored[scored["match_score"] > 0].head(20)

    if top_matches.empty:
        st.warning("No cars matched your preferences. Try relaxing filters.")
        return

    st.success(f"🎯 Found **{len(top_matches)}** matching vehicles")

    # KPI
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Best Match Score", f"{top_matches['match_pct'].max():.0f}%")
    with c2:
        st.metric("Price Range", f"{format_inr(top_matches['price'].min())} – {format_inr(top_matches['price'].max())}")
    with c3:
        st.metric("Avg Match Price", format_inr(top_matches["price"].mean()))

    # Cards
    st.markdown("---")
    st.markdown("#### 🏎️ Top Recommendations")
    for i, (_, row) in enumerate(top_matches.head(10).iterrows()):
        match_color = "#00cc66" if row["match_pct"] >= 70 else ("#cc8800" if row["match_pct"] >= 40 else "#cc0000")
        explanation = _explain_match(row, prefs)
        st.markdown(f"""
        <div style="background:#1a1a1a; border:1px solid #2a2a2a; border-left:4px solid {match_color};
                    border-radius:10px; padding:16px; margin:8px 0;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <span style="font-family:'Rajdhani',sans-serif; font-size:1.2rem; font-weight:700; color:white;">
                        #{i+1} &nbsp; {row['brand']} {row['model_name']}
                    </span>
                    <span style="background:#cc0000; color:white; padding:2px 8px; border-radius:4px;
                                 font-size:0.7rem; font-weight:600; margin-left:8px;">
                        {int(row.get('year', 0))}
                    </span>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:1.4rem; font-weight:700; color:{match_color};">
                        {format_inr(row['price'])}
                    </div>
                    <div style="font-size:0.8rem; color:#888;">
                        Match: <strong style="color:{match_color};">{row['match_pct']:.0f}%</strong>
                    </div>
                </div>
            </div>
            <div style="color:#888; font-size:0.82rem; margin-top:8px;">
                📍 {row.get('city','N/A')} &nbsp;·&nbsp;
                ⛽ {row.get('fuel_type','N/A')} &nbsp;·&nbsp;
                🛣️ {format_kms(row['kms_driven'])}
            </div>
            <div style="color:#aaa; font-size:0.78rem; margin-top:6px; border-top:1px solid #222; padding-top:6px;">
                {explanation}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Charts
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        brand_dist = top_matches["brand"].value_counts()
        fig = bar_chart(brand_dist.index.tolist(), brand_dist.values.tolist(),
                        title="Recommended Cars by Brand", xlabel="Brand")
        st.plotly_chart(fig, width='stretch')
    with col2:
        fig2 = scatter_chart(
            top_matches["kms_driven"].tolist(),
            top_matches["price"].tolist(),
            title="Price vs Kilometres (Recommendations)",
            xlabel="Kilometres Driven", ylabel="Price (₹)"
        )
        st.plotly_chart(fig2, width='stretch')

    # Full table
    st.markdown("#### 📋 All Matching Vehicles")
    show_cols = [c for c in ["brand", "model_name", "year", "price", "kms_driven",
                              "fuel_type", "city", "match_pct"] if c in top_matches.columns]
    display = top_matches[show_cols].copy()
    display.columns = [c.replace("_", " ").title() for c in display.columns]
    st.dataframe(display, width='stretch', hide_index=True)
