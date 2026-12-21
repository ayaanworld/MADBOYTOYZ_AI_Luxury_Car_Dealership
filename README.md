# MADBOYTOYZ — AI Luxury Car Dealership Management & Smart Analytics System

> **SUPERCARS FOR RICH LIFESTYLE**
> 
> B.Tech Computer Engineering AI/ML Project | Ahmedabad, Gujarat, India

---

## 📌 Overview

A complete, production-quality **AI-powered Luxury Car Dealership Management System** built with Python and Streamlit. Features real machine learning price prediction, smart car recommendations, full CRM, sales management and business analytics — all in a premium dark-themed UI.

**Dataset:** [Kaggle — Used Car Data by Sanjeet Singh Naik](https://www.kaggle.com/datasets/sanjeetsinghnaik/used-car-information)

---

## 🚀 Quick Start

### 1. Clone / Download the Project

```bash
git clone https://github.com/your-username/MADBOYTOYZ_AI_Luxury_Car_Dealership.git
cd MADBOYTOYZ_AI_Luxury_Car_Dealership/luxury_car_ai
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Place Dataset Files

Ensure the following CSV files are in `data/raw/`:

```
data/raw/
├── UsedCars_Combined.csv       ← Primary dataset (required)
├── UsedCars_Banglore.csv
├── UsedCars_Mumbai.csv
├── UsedCars_Delhi.csv
├── UsedCars_Chennai.csv
├── UsedCars_Hyderabad.csv
├── UsedCars_Kolkata.csv
├── UsedCars_Pune.csv
└── Dataset.csv
```

### 4. Run the Application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### 5. Train the ML Model (First Run)

1. Open the app in your browser
2. Navigate to **AI Price Prediction** in the sidebar
3. Click the **Train Model** tab
4. Click **Start Training**
5. Wait 1–3 minutes for training to complete
6. The best model is saved automatically

---

## 🏗️ Project Structure

```
luxury_car_ai/
│
├── app.py                      ← Main Streamlit entry point
├── requirements.txt            ← Python dependencies
├── README.md                   ← This file
│
├── data/
│   ├── raw/                    ← Original Kaggle CSV files (never modified)
│   ├── processed/              ← Cleaned/processed data files
│   └── sample/                 ← Sample data files
│
├── database/
│   └── db.py                   ← SQLite operations (vehicles, customers, sales, etc.)
│
├── models/                     ← Saved ML models (auto-created on training)
│   ├── best_model.pkl
│   ├── encoders.pkl
│   └── model_results.pkl
│
├── ml/
│   ├── preprocessing.py        ← Feature engineering & label encoding
│   ├── train_model.py          ← 4-model training & comparison
│   └── predict.py              ← Inference pipeline
│
├── modules/
│   ├── dashboard.py            ← KPI Dashboard
│   ├── inventory.py            ← Inventory CRUD
│   ├── prediction.py           ← AI Price Prediction UI
│   ├── recommendations.py      ← Smart Car Recommendations
│   ├── customers.py            ← Customer CRM
│   ├── enquiries.py            ← Enquiry Management
│   ├── sales.py                ← Sales Management
│   ├── deal_advisor.py         ← AI Deal Advisor
│   ├── analytics.py            ← Business Analytics
│   └── data_management.py      ← Dataset Tools
│
├── utils/
│   ├── helpers.py              ← Shared utilities, CSS, formatting
│   └── visualizations.py      ← Plotly chart factories
│
└── reports/                    ← Generated reports
```

---

## 📊 Dataset Details

| Property         | Value                                              |
|------------------|----------------------------------------------------|
| Source           | Kaggle — Used Car Data by Sanjeet Singh Naik       |
| Primary File     | `UsedCars_Combined.csv`                            |
| Records          | ~10,000+ listings                                  |
| Cities           | Mumbai, Delhi, Bangalore, Chennai, Hyderabad, Kolkata, Pune |
| Columns          | Id, year, brand, full_model_name, model_name, price, distance_travelled(kms), fuel_type, city |
| Currency         | Indian Rupees (₹)                                  |

---

## 🤖 Machine Learning

### Models Trained
| Model                   | Type        |
|-------------------------|-------------|
| Linear Regression       | Baseline    |
| Decision Tree Regressor | Tree-based  |
| Random Forest Regressor | Ensemble    |
| Gradient Boosting       | Ensemble    |

### Features Used
- `brand` — Car manufacturer
- `model_name` — Car model
- `year` — Manufacturing year
- `kms_driven` — Kilometres driven (from `distance_travelled(kms)`)
- `fuel_type` — Petrol / Diesel / CNG / Electric
- `city` — Listing city

### Evaluation Metrics
- **MAE** — Mean Absolute Error
- **RMSE** — Root Mean Squared Error  
- **R²** — Coefficient of Determination

> ⚠️ All predictions are **estimates only**. The model is trained on historical Indian used-car market data. Luxury brand predictions may have higher uncertainty due to limited training samples.

---

## 🎨 Tech Stack

| Technology     | Purpose                        |
|----------------|--------------------------------|
| Python 3       | Core language                  |
| Streamlit      | Web framework                  |
| Pandas         | Data manipulation              |
| NumPy          | Numerical computing            |
| Scikit-learn   | Machine learning               |
| Plotly         | Interactive visualizations     |
| SQLite         | Persistent database            |
| Joblib         | Model serialization            |

---

## 🏎️ Luxury Brands Supported

Mercedes-Benz, BMW, Audi, Bentley, Porsche, Lamborghini, Ferrari, Rolls-Royce, McLaren, Aston Martin, Land Rover, Jaguar, Maserati, Lexus, Volvo, Infiniti

---

## 📱 Application Modules

1. **🏎️ Luxury Dashboard** — Real-time KPIs, charts and analytics
2. **🚗 Car Inventory** — Full CRUD management with search & filter
3. **🤖 AI Price Prediction** — 4-model comparison + prediction UI
4. **💡 Smart Recommendations** — Content-based filtering
5. **👥 Customer Management** — CRM with preference tracking
6. **📞 Customer Enquiries** — Enquiry pipeline management
7. **💰 Sales Management** — Transaction recording & profit analytics
8. **🤝 AI Smart Deal Advisor** — Deal scoring & negotiation tips
9. **📊 Business Analytics** — Market trends & dealership insights
10. **📁 Dataset Management** — Import, validate & export data

---

## ⚠️ Disclaimer

This system is built as a college project for educational purposes.  
Price predictions are estimates based on historical market data and are **not** certified vehicle appraisals.  
Real dealership decisions should involve certified valuators and market experts.

---

*MADBOYTOYZ — SUPERCARS FOR RICH LIFESTYLE*
