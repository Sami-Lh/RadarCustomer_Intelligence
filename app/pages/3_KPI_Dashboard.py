import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
from src.kpi_calculator import compute_global_kpis, compute_revenue_by_segment, compute_churn_rate, compute_ltv

st.set_page_config(page_title="KPI Dashboard", page_icon="📊", layout="wide")
st.title("📊 KPI Dashboard")

@st.cache_data
def load_data():
    df  = pd.read_csv("data/processed/transactions_clean.csv")
    rfm = pd.read_csv("data/processed/rfm_segments.csv")
    rfm = compute_ltv(rfm)
    return df, rfm

df, rfm = load_data()

kpis       = compute_global_kpis(df)
churn      = compute_churn_rate(rfm)
seg_revenue = compute_revenue_by_segment(df, rfm)

# KPIs globaux
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("💰 CA Total",         f"{kpis['total_revenue']:,.0f} €")
col2.metric("🛒 Commandes",        f"{kpis['total_orders']:,}")
col3.metric("👥 Clients uniques",  f"{kpis['unique_clients']:,}")
col4.metric("🧺 Panier moyen",     f"{kpis['avg_basket']:.2f} €")
col5.metric("⚠️ Taux de churn",    f"{churn} %")

st.divider()

# Revenus par segment
col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenus par segment")
    fig = px.bar(seg_revenue, x="segment", y="revenue", color="segment",
                 text_auto=".2s", color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Panier moyen par segment")
    fig2 = px.bar(seg_revenue, x="segment", y="avg_basket", color="segment",
                  text_auto=".2f", color_discrete_sequence=px.colors.qualitative.Set2)
    fig2.update_layout(showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Détail par segment")
st.dataframe(seg_revenue.style.format({
    "revenue"   : "{:,.2f} €",
    "avg_basket": "{:.2f} €"
}), use_container_width=True)