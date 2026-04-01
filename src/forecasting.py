import pandas as pd
import warnings
from prophet import Prophet
from pathlib import Path

warnings.filterwarnings("ignore")

CLEAN_PATH       = Path("data/processed/transactions_clean.csv")
RFM_PATH         = Path("data/processed/rfm_segments.csv")
FORECAST_PATH    = Path("data/processed/forecasts.csv")  # ← nouveau
FORECAST_HORIZON = 15 

SEGMENT_LABELS = ["Champions", "Clients Fidèles", "Clients à Risque", "Clients Inactifs"]

def build_daily_series(df: pd.DataFrame, rfm: pd.DataFrame, segment: str) -> pd.DataFrame:
    """Agrège les ventes HEBDOMADAIRES pour un segment donné — format Prophet (ds, y)."""
    clients = rfm[rfm["segment"] == segment]["client_id"].tolist()
    df_seg  = df[df["client_id"].isin(clients)].copy()
    df_seg["date"] = pd.to_datetime(df_seg["date"])

    # Coupe proprement à la dernière semaine COMPLÈTE (lundi au dimanche)
    last_full_week = pd.Timestamp("today").to_period("W").start_time - pd.Timedelta(days=7)
    df_seg = df_seg[df_seg["date"] < last_full_week]

    weekly = (
        df_seg.groupby(pd.Grouper(key="date", freq="W"))["price"]
        .sum()
        .reset_index()
    )
    weekly.columns = ["ds", "y"]
    weekly = weekly[weekly["y"] > 0]
    return weekly

def fit_prophet(daily: pd.DataFrame) -> pd.DataFrame:
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        interval_width=0.95,
        changepoint_prior_scale=0.3  # ← augmenté pour mieux suivre les vraies tendances
    )
    model.fit(daily)
    future   = model.make_future_dataframe(periods=FORECAST_HORIZON, freq="W")
    forecast = model.predict(future)
    return forecast

def forecast_all_segments() -> dict:
    df  = pd.read_csv(CLEAN_PATH)
    rfm = pd.read_csv(RFM_PATH)
    results  = {}
    all_dfs  = []

    for seg in SEGMENT_LABELS:
        print(f"⏳ Calcul des prévisions : {seg}...")
        daily = build_daily_series(df, rfm, seg)

        if len(daily) < 60:
            print(f"   [SKIP] Série trop courte ({len(daily)} jours)")
            continue

        forecast = fit_prophet(daily)

        # Ajout du segment + historique pour sauvegarde
        forecast["segment"] = seg
        forecast["y_real"]  = daily.set_index("ds").reindex(forecast["ds"])["y"].values
        all_dfs.append(forecast[["ds", "segment", "yhat", "yhat_lower", "yhat_upper", "y_real"]])

        results[seg] = {"forecast": forecast, "history": daily}
        print(f"   [OK] ✅ {seg}")

    # Sauvegarde sur disque
    pd.concat(all_dfs).to_csv(FORECAST_PATH, index=False)
    print(f"\n✅ Forecasting terminé → {FORECAST_PATH}")
    return results

if __name__ == "__main__":
    forecast_all_segments()