import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from pathlib import Path

CLEAN_PATH = Path("data/processed/transactions_clean.csv")
OUTPUT_PATH = Path("data/processed/rfm_segments.csv")
SNAPSHOT_DATE = pd.Timestamp("today")
N_CLUSTERS = 4

SEGMENT_LABELS = {
    0: "Champions",
    1: "Clients Fidèles",
    2: "Clients à Risque",
    3: "Clients Inactifs"
}

def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    df["date"] = pd.to_datetime(df["date"])
    rfm = df.groupby("client_id").agg(
        recency  = ("date",  lambda x: (SNAPSHOT_DATE - x.max()).days),
        frequency= ("date",  "count"),
        monetary = ("price", "sum")
    ).reset_index()
    return rfm

def score_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    rfm["R_score"] = pd.qcut(rfm["recency"],   q=4, labels=[4,3,2,1])
    rfm["F_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=4, labels=[1,2,3,4])
    rfm["M_score"] = pd.qcut(rfm["monetary"].rank(method="first"),  q=4, labels=[1,2,3,4])
    rfm["RFM_score"] = rfm[["R_score","F_score","M_score"]].astype(int).sum(axis=1)
    return rfm

def cluster_clients(rfm: pd.DataFrame, n_clusters: int = N_CLUSTERS) -> pd.DataFrame:
    features = rfm[["recency", "frequency", "monetary"]]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(features)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    rfm["cluster"] = kmeans.fit_predict(X_scaled)
    rfm["segment"] = rfm["cluster"].map(SEGMENT_LABELS)
    return rfm

def run_pipeline() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_PATH)
    rfm = compute_rfm(df)
    rfm = score_rfm(rfm)
    rfm = cluster_clients(rfm)
    rfm.to_csv(OUTPUT_PATH, index=False)
    print(f"[OK] Segmentation terminée → {OUTPUT_PATH}")
    print(rfm["segment"].value_counts().to_string())
    return rfm

if __name__ == "__main__":
    run_pipeline()