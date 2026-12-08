"""Same computation written the usual way, kept for comparison."""
import pandas as pd

pol = pd.read_csv("data/raw/policies.csv", sep=";")
pol["START_DATE"] = pd.to_datetime(pol["START_DATE"], format="%d/%m/%Y")
pol = pol.rename(columns=str.lower).rename(columns={"agency": "agency_code"})
pol = pol[pol["status"] == "active"]
pol["agency_code"] = pol["agency_code"].astype(str).str.zfill(5)
pol["policy_ref"] = pol["region"] + "-" + pol["policy_id"].astype(str)
products = pd.read_csv("data/raw/products.csv")
pol = pol.merge(products, on="product_code", how="left")

clm = pd.read_csv("data/raw/claims.csv")
clm["CLAIM_DATE"] = pd.to_datetime(clm["CLAIM_DATE"])
clm = clm.rename(columns=str.lower).rename(columns={"status": "claim_status"})
clm = clm[clm["claim_status"] != "closed_no_payment"]
fx = pd.read_csv("data/raw/fx_rates.csv")
clm = clm.merge(fx, on="currency", how="left")
clm["amount_eur"] = clm["amount"] * clm["rate_to_eur"]
clm = clm.merge(pol[["policy_id", "product_line", "region", "channel"]], on="policy_id")

c = clm.groupby(["product_line", "region", "channel"], as_index=False).agg(
    claims_eur=("amount_eur", "sum"), claim_count=("claim_id", "count")
)
p = pol.groupby(["product_line", "region", "channel"], as_index=False).agg(
    earned_premium=("annual_premium", "sum"), policy_count=("policy_id", "count")
)
res = p.merge(c, on=["product_line", "region", "channel"], how="left")
res[["claims_eur", "claim_count"]] = res[["claims_eur", "claim_count"]].fillna(0)
res["loss_ratio"] = (res["claims_eur"] / res["earned_premium"]).round(3)
res["claims_eur"] = res["claims_eur"].round(2)
res["earned_premium"] = res["earned_premium"].round(2)
res = res.sort_values(["product_line", "region", "channel"]).reset_index(drop=True)
res = res[["product_line", "region", "channel", "policy_count", "earned_premium", "claim_count", "claims_eur", "loss_ratio"]]

if __name__ == "__main__":
    res.to_parquet("data/output/loss_ratio_legacy.parquet", index=False)
    print(res)
