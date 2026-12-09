"""Generate the demo retail dataset (data/retail_sales.csv).

Replace this file's output with a real dataset (Kaggle / Maven) if required by your
instructor - see README "Using your own dataset".
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000
ROOT = Path(__file__).resolve().parent.parent

branches = {"Cairo": 1.35, "Alexandria": 1.0, "Giza": 0.85, "New Capital": 0.7, "Mansoura": 0.55}
cats = {  # base price (EGP), base margin
    "Electronics": (9000, 0.14), "Home Appliances": (5500, 0.18),
    "Fashion": (1400, 0.38), "Beauty": (600, 0.45), "Groceries": (250, 0.12),
}
segments = ["Consumer", "Corporate", "Small Business"]

dates = pd.to_datetime(rng.choice(pd.date_range("2023-01-01", "2025-12-31"), N))
branch = rng.choice(list(branches), N, p=np.array(list(branches.values())) / sum(branches.values()))
cat = rng.choice(list(cats), N, p=[0.18, 0.17, 0.25, 0.15, 0.25])
seg = rng.choice(segments, N, p=[0.6, 0.25, 0.15])

# seasonality (Ramadan/Q4 bump) + growth trend
season = 1 + 0.25 * np.isin(dates.month, [3, 4, 11, 12]) + 0.08 * (dates.year - 2023)
base_price = np.array([cats[c][0] for c in cat])
base_margin = np.array([cats[c][1] for c in cat])
qty = rng.integers(1, 5, N)
unit_price = base_price * rng.normal(1, 0.12, N).clip(0.6, 1.5) * season
discount = rng.choice([0, 0.05, 0.10, 0.15, 0.20, 0.30], N, p=[0.35, 0.2, 0.2, 0.12, 0.08, 0.05])
revenue = unit_price * qty * (1 - discount)
margin = (base_margin - 0.55 * discount + rng.normal(0, 0.03, N)).clip(-0.2, 0.6)
profit = revenue * margin

df = pd.DataFrame({
    "order_id": [f"ORD-{100000 + i}" for i in range(N)],
    "order_date": dates.strftime("%Y-%m-%d"),
    "branch": branch, "category": cat, "segment": seg,
    "quantity": qty, "unit_price_egp": unit_price.round(2),
    "discount": discount, "revenue_egp": revenue.round(2), "profit_egp": profit.round(2),
    "csat": rng.normal(4.2 - 0.8 * discount, 0.5, N).clip(1, 5).round(1),
}).sort_values("order_date")
df.to_csv(ROOT / "data" / "retail_sales.csv", index=False)
print(df.shape)
