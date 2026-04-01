import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

st.set_page_config(page_title="Segmentation", page_icon="🎯", layout="wide")
st.title("🎯 Segmentation RFM des Clients")

@st.cache_data
def load_rfm():
    return pd.read_csv("data/processed/rfm_segments.csv")

rfm = load_rfm()

# Répartition des segments
col1, col2 = st.columns(2)

with col1:
    st.subheader("Répartition des segments")
    fig = px.pie(rfm, names="segment", hole=0.4,
                 color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Nombre de clients par segment")
    counts = rfm["segment"].value_counts().reset_index()
    counts.columns = ["segment", "count"]
    fig2 = px.bar(counts, x="segment", y="count", color="segment",
                  text_auto=True, color_discrete_sequence=px.colors.qualitative.Set2)
    fig2.update_layout(showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Scatter RFM 3D
st.subheader("Vue 3D — Récence / Fréquence / Montant")
fig3 = px.scatter_3d(rfm, x="recency", y="frequency", z="monetary",
                     color="segment", opacity=0.6,
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     labels={"recency": "Récence (jours)",
                             "frequency": "Fréquence",
                             "monetary": "Montant (€)"})
st.plotly_chart(fig3, use_container_width=True)

# Filtre par segment
st.divider()
st.subheader("Explorer un segment")
seg_choice = st.selectbox("Choisir un segment", rfm["segment"].unique())
filtered   = rfm[rfm["segment"] == seg_choice]
st.dataframe(
    filtered[["client_id", "recency", "frequency", "monetary", "RFM_score"]
    ].sort_values("monetary", ascending=False),
    use_container_width=True,
    hide_index=True          
)