import pandas as pd
import numpy as np
from pathlib import Path

CLEAN_PATH = Path("data/processed/transactions_clean.csv")
RFM_PATH   = Path("data/processed/rfm_segments.csv")

def compute_global_kpis(df: pd.DataFrame) -> dict:
    return {
        "total_revenue"        : round(df["price"].sum(), 2),
        "total_orders"         : len(df),
        "unique_clients"       : df["client_id"].nunique(),
        "avg_basket"           : round(df["price"].mean(), 2),
        "avg_orders_per_client": round(len(df) / df["client_id"].nunique(), 2)
    }

def compute_ltv(rfm: pd.DataFrame) -> pd.DataFrame:
    """Customer Lifetime Value : Montant total par client."""
    rfm["LTV"] = (rfm["monetary"] / rfm["frequency"].replace(0, np.nan)) * rfm["frequency"] * 1.0
    rfm["LTV"] = rfm["LTV"].round(2)
    return rfm

def compute_churn_rate(rfm: pd.DataFrame, threshold_days: int = 90) -> float:
    """Taux de clients inactifs depuis plus de 90 jours."""
    churned = (rfm["recency"] > threshold_days).sum()
    return round(churned / len(rfm) * 100, 2)

def compute_revenue_by_segment(df: pd.DataFrame, rfm: pd.DataFrame) -> pd.DataFrame:
    merged = df.merge(rfm[["client_id", "segment"]], on="client_id", how="left")
    revenue = merged.groupby("segment").agg(
        revenue        = ("price", "sum"),
        orders         = ("price", "count"),
        unique_clients = ("client_id", "nunique"),
        avg_basket     = ("price", "mean")
    ).round(2).reset_index()
    return revenue

def run_pipeline() -> dict:
    df  = pd.read_csv(CLEAN_PATH)
    rfm = pd.read_csv(RFM_PATH)
    global_kpis = compute_global_kpis(df)
    rfm         = compute_ltv(rfm)
    churn_rate  = compute_churn_rate(rfm)
    seg_revenue = compute_revenue_by_segment(df, rfm)
    global_kpis["churn_rate_pct"] = churn_rate

    print("[KPIs Globaux]")
    for k, v in global_kpis.items():
        print(f"  {k}: {v}")
    print("\n[Revenus par Segment]")
    print(seg_revenue.to_string(index=False))
    return {"global": global_kpis, "by_segment": seg_revenue, "rfm": rfm}

if __name__ == "__main__":
    run_pipeline()