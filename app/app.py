import streamlit as st

st.set_page_config(
    page_title="RADAR Cannes — Customer Intelligence",
    page_icon="👟",
    layout="wide"
)

st.title("👟 RADAR Cannes — Customer Intelligence Platform")
st.markdown("""
Bienvenue sur la plateforme d'analyse client de **RADAR Cannes**.  
Naviguez entre les pages via le menu à gauche :

- 🎯 **Segmentation** — Visualisation des clusters clients RFM
- 📈 **Forecasting** — Prévisions des ventes par segment
- 📊 **KPI Dashboard** — Indicateurs globaux et revenus par segment
""")

st.info("Pipeline complète : 50 000 transactions • 5 000 clients • 4 segments • Prévisions SARIMA sur 3 mois")