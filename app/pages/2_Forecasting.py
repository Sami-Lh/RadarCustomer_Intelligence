import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Forecasting", page_icon="📈", layout="wide")
st.title("📈 Prévisions des Ventes par Segment")

FORECAST_PATH = Path("data/processed/forecasts.csv")

@st.cache_data
def load_forecasts():
    return pd.read_csv(FORECAST_PATH, parse_dates=["ds"])

if not FORECAST_PATH.exists():
    st.error("❌ Fichier forecasts.csv introuvable. Lancez d'abord : python src/forecasting.py")
    st.stop()

df_fc      = load_forecasts()
seg_choice = st.selectbox("Choisir un segment", df_fc["segment"].unique())
data       = df_fc[df_fc["segment"] == seg_choice]

cutoff     = data.dropna(subset=["y_real"])["ds"].max()
history    = data[data["ds"] <= cutoff]
future_fc  = data[data["ds"] >  cutoff]

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=history["ds"], y=history["y_real"],
    name="Historique", line=dict(color="#2E86AB", width=1.5)
))

fig.add_trace(go.Scatter(
    x=future_fc["ds"], y=future_fc["yhat"],
    name="Prévision", line=dict(color="#E84855", width=2, dash="dash")
))

fig.add_trace(go.Scatter(
    x=list(future_fc["ds"]) + list(future_fc["ds"][::-1]),
    y=list(future_fc["yhat_upper"]) + list(future_fc["yhat_lower"][::-1]),
    fill="toself", fillcolor="rgba(232,72,85,0.15)",
    line=dict(color="rgba(255,255,255,0)"),
    name="Intervalle de confiance 95%"
))

fig.update_layout(
    title=f"Prévisions journalières — {seg_choice}",
    xaxis_title="Date", yaxis_title="Revenus (€)",
    hovermode="x unified"
)


fig.update_xaxes(
    range=[
        pd.Timestamp("2025-09-01"),  # Début du zoom
        future_fc["ds"].max()         # Fin des prévisions
    ]
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Tableau des prévisions futures")
st.dataframe(future_fc[["ds", "yhat", "yhat_lower", "yhat_upper"]].rename(columns={
    "ds"         : "Date",
    "yhat"       : "Prévision (€)",
    "yhat_lower" : "Borne basse (€)",
    "yhat_upper" : "Borne haute (€)"
}).round(2), use_container_width=True, hide_index=True)