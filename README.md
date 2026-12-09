# 📊 Executive Retail BI Dashboard

Interactive Streamlit + Plotly dashboard for an Egyptian multi-branch retailer (BIDM – Section 5, Assignment 3).

**🔗 Live app:https://dashboard-y75appaqv9ibfzrgkcewwc.streamlit.app/

![Dashboard overview](docs/screenshot-overview.png)
![Drill-down](docs/screenshot-drilldown.png)

## Features
- **4 sidebar filters** (date range, branch, category, segment) + margin-target slider, with empty-state handling
- **5 KPI cards** (revenue, profit, margin vs target, orders, AOV) with deltas vs the previous equal-length period
- **4 interactive Plotly visuals:** monthly trend (dual axis), comparison bar, discount-vs-margin scatter with OLS trendline, branch → category → segment treemap drill-down
- **Automated insight callout** and **filtered CSV download**
- Data loaded with a relative path and `@st.cache_data`

## Project structure
```
app.py                  # Streamlit app
data/retail_sales.csv   # dataset (6,000 orders, 2023-2025)
scripts/generate_data.py
.streamlit/config.toml  # custom theme
requirements.txt
```

## Run locally
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Data
`data/retail_sales.csv` is a synthetic retail dataset created by `scripts/generate_data.py` (seed 42) with columns:
`order_id, order_date, branch, category, segment, quantity, unit_price_egp, discount, revenue_egp, profit_egp, csat`.
To use a real dataset (Kaggle / Maven), put it in `data/` and rename its columns to match the list above.

## Business recommendations
1. **Cap discounts at 15%.** Orders discounted 20%+ earn a far lower margin than the rest and also have lower customer satisfaction; replace deep discounts with bundles or loyalty perks.
2. **Fix the thin-margin category.** Electronics and Groceries have the lowest margins; renegotiate supplier terms or shift mix toward Beauty and Fashion, where margins are highest.
3. **Double down on the top branch, diagnose the laggards.** Cairo generates the largest revenue share; use the drill-down to copy its category mix and promotion calendar in smaller branches such as Mansoura and New Capital, and time stock for the March–April and Nov–Dec peaks.

## Tech stack
Python · Streamlit · Plotly · pandas · statsmodels
