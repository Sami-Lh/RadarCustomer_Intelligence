import pandas as pd
import numpy as np
from pathlib import Path

RAW_PATH       = Path("data/raw/sports_footwear_sales.csv")
PROCESSED_PATH = Path("data/processed/transactions_clean.csv")

def load_data(path: Path = RAW_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    return df

def create_client_id(df: pd.DataFrame, n_clients: int = 1000) -> pd.DataFrame:
    """Crée un client_id diversifié à partir des attributs comportementaux."""
    df["client_id"] = (
        df["country"] + "_" +
        df["gender"] + "_" +
        df["customer_income_level"] + "_" +
        df["size"].astype(str)
    ).astype("category").cat.codes % n_clients
    df["client_id"] = df["client_id"].astype(str)
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["order_date", "final_price_usd", "country"])
    df = df[df["final_price_usd"] > 0]

    df = df.rename(columns={
        "order_date"     : "date",
        "final_price_usd": "price",
        "brand"          : "brand",
        "model_name"     : "product_name",
        "category"       : "category",
        "sales_channel"  : "channel",
        "country"        : "region",
        "revenue_usd"    : "revenue",
        "discount_percent": "discount_pct"
    })

    df["year_month"] = df["date"].dt.to_period("M")

    return df[["date", "client_id", "price", "revenue", "discount_pct",
               "product_name", "brand", "category", "channel", "region",
               "gender", "customer_income_level", "customer_rating", "year_month"]]

def run_pipeline() -> pd.DataFrame:
    df = load_data()
    df = create_client_id(df)
    df = clean_data(df)
    df.to_csv(PROCESSED_PATH, index=False)
    print(f"[OK] {len(df):,} transactions nettoyées → {PROCESSED_PATH}")
    print(f"     Clients uniques  : {df['client_id'].nunique():,}")
    print(f"     Période          : {df['date'].min().date()} → {df['date'].max().date()}")
    print(f"     Marques uniques  : {df['brand'].nunique()} ({', '.join(df['brand'].unique()[:5])}...)")
    print(f"     Canaux de vente  : {df['channel'].value_counts().to_dict()}")
    return df

if __name__ == "__main__":
    run_pipeline()