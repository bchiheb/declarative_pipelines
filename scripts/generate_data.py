from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
rng = np.random.default_rng(7)

products = pd.DataFrame(
    {
        "product_code": ["AUT01", "AUT02", "HAB01", "SAN01", "VOY01"],
        "product_line": ["motor", "motor", "home", "health", "travel"],
        "label": ["Auto tiers", "Auto tous risques", "Multirisque habitation", "Complémentaire santé", "Assistance voyage"],
    }
)

n_policies = 2000
codes = rng.choice(products.product_code, n_policies, p=[0.25, 0.2, 0.25, 0.2, 0.1])
base_premium = {"AUT01": 420, "AUT02": 780, "HAB01": 310, "SAN01": 950, "VOY01": 120}
start = pd.Timestamp("2023-01-01") + pd.to_timedelta(rng.integers(0, 900, n_policies), unit="D")

policies = pd.DataFrame(
    {
        "POLICY_ID": np.arange(100001, 100001 + n_policies),
        "AGENCY": rng.integers(1, 350, n_policies),
        "PRODUCT_CODE": codes,
        "REGION": rng.choice(["IDF", "ARA", "PACA", "HDF", "OCC", "NAQ"], n_policies),
        "CHANNEL": rng.choice(["agent", "broker", "online"], n_policies, p=[0.5, 0.3, 0.2]),
        "START_DATE": start.strftime("%d/%m/%Y"),
        "STATUS": rng.choice(["active", "terminated"], n_policies, p=[0.85, 0.15]),
        "ANNUAL_PREMIUM": [round(base_premium[c] * rng.uniform(0.7, 1.4), 2) for c in codes],
    }
)

n_claims = 700
claim_policies = rng.choice(policies.POLICY_ID, n_claims)
claim_codes = policies.set_index("POLICY_ID").loc[claim_policies, "PRODUCT_CODE"].to_numpy()
mean_cost = {"AUT01": 980, "AUT02": 1420, "HAB01": 625, "SAN01": 2400, "VOY01": 175}
currency = np.where(
    claim_codes == "VOY01",
    rng.choice(["EUR", "USD", "GBP", "CHF"], n_claims, p=[0.3, 0.3, 0.2, 0.2]),
    "EUR",
)

claims = pd.DataFrame(
    {
        "CLAIM_ID": [f"C{i:06d}" for i in range(1, n_claims + 1)],
        "POLICY_ID": claim_policies,
        "CLAIM_DATE": (pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 340, n_claims), unit="D")).strftime("%Y-%m-%d"),
        "AMOUNT": [round(rng.gamma(2.0, mean_cost[c] / 2), 2) for c in claim_codes],
        "CURRENCY": currency,
        "STATUS": rng.choice(["paid", "open", "closed_no_payment"], n_claims, p=[0.6, 0.25, 0.15]),
    }
)

fx_rates = pd.DataFrame({"currency": ["EUR", "USD", "GBP", "CHF"], "rate_to_eur": [1.0, 0.86, 1.15, 1.07]})

RAW.mkdir(parents=True, exist_ok=True)
products.to_csv(RAW / "products.csv", index=False)
policies.to_csv(RAW / "policies.csv", index=False, sep=";")
claims.to_csv(RAW / "claims.csv", index=False)
fx_rates.to_csv(RAW / "fx_rates.csv", index=False)
