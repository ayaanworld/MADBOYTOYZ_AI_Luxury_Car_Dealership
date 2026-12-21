"""
MADBOYTOYZ — AI Luxury Car Dealership Management & Smart Analytics System
Main Streamlit Application Entry Point

Brand: MADBOYTOYZ | Tagline: SUPERCARS FOR RICH LIFESTYLE
Location: Ahmedabad, Gujarat, India

B.Tech Computer Engineering AI/ML Project
"""

import streamlit as st
import sys
import os

# ── Path Setup ────────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

# ── Page Config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="MADBOYTOYZ | AI Luxury Car Dealership",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "MADBOYTOYZ — AI Luxury Car Dealership Management & Smart Analytics System"
    }
)

# ── Imports ────────────────────────────────────────────────────────────────────
from utils.helpers import inject_custom_css, sidebar_logo
from database.db import init_db

# ── Initialize DB ─────────────────────────────────────────────────────────────
@st.cache_resource
def initialize_database():
    init_db()
    return True

initialize_database()

# ── Inject CSS ────────────────────────────────────────────────────────────────
inject_custom_css()

# ── About Page ────────────────────────────────────────────────────────────────
def _render_about():
    from utils.helpers import page_header
    page_header("ℹ️ About MADBOYTOYZ AI System",
                "B.Tech Computer Engineering AI/ML Project")

    st.markdown("""
    <div style="background:#1a1a1a; border:1px solid #2a2a2a; border-radius:12px; padding:28px; margin-bottom:20px;">

    <div style="font-family:'Rajdhani',sans-serif; font-size:1.8rem; font-weight:800;
                color:#cc0000; letter-spacing:0.1em; margin-bottom:4px;">MADBOYTOYZ</div>
    <div style="color:#888; font-size:0.85rem; letter-spacing:0.15em; text-transform:uppercase; margin-bottom:20px;">
        AI LUXURY CAR DEALERSHIP MANAGEMENT & SMART ANALYTICS SYSTEM
    </div>

    <table style="width:100%; border-collapse:collapse; color:#ddd; font-size:0.9rem;">
        <tr><td style="padding:8px 0; color:#888; width:200px;">Project Type</td>
            <td>B.Tech Computer Engineering AI/ML Project</td></tr>
        <tr><td style="padding:8px 0; color:#888;">Industry</td>
            <td>Luxury Automobile Dealership</td></tr>
        <tr><td style="padding:8px 0; color:#888;">Location</td>
            <td>Ahmedabad, Gujarat, India</td></tr>
        <tr><td style="padding:8px 0; color:#888;">Dataset</td>
            <td>Kaggle — Used Car Data by Sanjeet Singh Naik</td></tr>
        <tr><td style="padding:8px 0; color:#888;">Dataset URL</td>
            <td><a href="https://www.kaggle.com/datasets/sanjeetsinghnaik/used-car-information"
                   style="color:#cc0000;" target="_blank">kaggle.com/datasets/sanjeetsinghnaik/used-car-information</a></td></tr>
        <tr><td style="padding:8px 0; color:#888;">Currency</td>
            <td>Indian Rupees (₹)</td></tr>
        <tr><td style="padding:8px 0; color:#888;">Tech Stack</td>
            <td>Python 3 · Streamlit · Pandas · NumPy · Scikit-learn · Plotly · SQLite · Joblib</td></tr>
    </table>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        #### 🏗️ System Architecture
        - **Frontend:** Streamlit multi-page app with custom CSS theming
        - **Backend:** Python 3 modular architecture
        - **Database:** SQLite (persistent, local)
        - **ML Pipeline:** Scikit-learn regression ensemble
        - **Visualizations:** Plotly interactive charts
        - **Data Source:** Kaggle Indian used-car dataset

        #### 🤖 Machine Learning
        - Linear Regression
        - Decision Tree Regressor
        - Random Forest Regressor *(typically best)*
        - Gradient Boosting Regressor
        - Evaluation: MAE, RMSE, R² Score
        - Feature Encoding: Label Encoding
        - Train/Test Split: 80/20
        """)
    with col2:
        st.markdown("""
        #### 📱 Application Features
        1. 🏎️ Dynamic KPI Dashboard
        2. 🚗 Full CRUD Inventory Management
        3. 🤖 AI Price Prediction (4 ML Models)
        4. 💡 Smart Car Recommendations (Content-Based)
        5. 👥 Customer CRM System
        6. 📞 Enquiry Management
        7. 💰 Sales Management & Profit Analytics
        8. 🤝 AI Smart Deal Advisor
        9. 📊 Business Analytics & Market Insights
        10. 📁 Dataset Management & Export

        #### ⚠️ Important Disclaimers
        - All price predictions are **estimates only**
        - Based on historical Indian used-car market data
        - Not a certified vehicle appraisal service
        - Luxury brand predictions may have higher uncertainty due to limited training data
        """)

    st.markdown("""
    ---
    #### 📂 Project Structure
    ```
    luxury_car_ai/
    ├── app.py                    ← Main Streamlit entry point
    ├── database/db.py            ← SQLite CRUD operations
    ├── ml/preprocessing.py       ← Feature engineering
    ├── ml/train_model.py         ← Model training & comparison
    ├── ml/predict.py             ← Inference pipeline
    ├── modules/dashboard.py      ← KPI Dashboard
    ├── modules/inventory.py      ← Inventory management
    ├── modules/prediction.py     ← AI prediction UI
    ├── modules/recommendations.py← Smart recommendations
    ├── modules/customers.py      ← CRM module
    ├── modules/enquiries.py      ← Enquiry tracking
    ├── modules/sales.py          ← Sales management
    ├── modules/deal_advisor.py   ← Deal evaluation
    ├── modules/analytics.py      ← Business analytics
    ├── modules/data_management.py← Dataset tools
    ├── utils/helpers.py          ← Shared utilities
    ├── utils/visualizations.py   ← Plotly chart factories
    └── data/raw/                 ← Kaggle CSV files
    ```
    """)


# ── Navigation Sidebar ────────────────────────────────────────────────────────
sidebar_logo()

PAGES = {
    "🏎️  Luxury Dashboard":        "dashboard",
    "🚗  Car Inventory":           "inventory",
    "🤖  AI Price Prediction":     "prediction",
    "💡  Smart Recommendations":   "recommendations",
    "👥  Customer Management":     "customers",
    "📞  Customer Enquiries":      "enquiries",
    "💰  Sales Management":        "sales",
    "🤝  AI Smart Deal Advisor":   "deal_advisor",
    "📊  Business Analytics":      "analytics",
    "📁  Dataset Management":      "data_management",
    "ℹ️   About Project":          "about",
}

st.sidebar.markdown(
    '<div style="color:#888; font-size:0.7rem; letter-spacing:0.1em; '
    'text-transform:uppercase; padding:4px 0 8px 0;">Navigation</div>',
    unsafe_allow_html=True
)

selected_page = st.sidebar.radio(
    label="Navigation Menu",
    options=list(PAGES.keys()),
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    '<div style="color:#444; font-size:0.68rem; text-align:center; padding:4px 0;">'
    'MADBOYTOYZ © 2024<br>Ahmedabad, Gujarat, India</div>',
    unsafe_allow_html=True
)

# ── Page Router ───────────────────────────────────────────────────────────────
page_key = PAGES[selected_page]

if page_key == "dashboard":
    from modules.dashboard import render
    render()

elif page_key == "inventory":
    from modules.inventory import render
    render()

elif page_key == "prediction":
    from modules.prediction import render
    render()

elif page_key == "recommendations":
    from modules.recommendations import render
    render()

elif page_key == "customers":
    from modules.customers import render
    render()

elif page_key == "enquiries":
    from modules.enquiries import render
    render()

elif page_key == "sales":
    from modules.sales import render
    render()

elif page_key == "deal_advisor":
    from modules.deal_advisor import render
    render()

elif page_key == "analytics":
    from modules.analytics import render
    render()

elif page_key == "data_management":
    from modules.data_management import render
    render()

elif page_key == "about":
    _render_about()


