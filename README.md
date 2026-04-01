# RADAR Customer Intelligence

> **Projet réalisé dans le cadre d'un stage chez RADAR Cannes.**
> Les données clients réelles de l'entreprise étant confidentielles, ce projet
> utilise des données publiques du marché sneakers (StockX / Footwear) comme
> substitut représentatif.

---

## 🚀 Fonctionnalités

- **Segmentation RFM automatique** — 4 profils clients (Champions, Fidèles, À Risque, Inactifs)
- **Forecasting Prophet** — prévisions de revenus par segment sur 14 semaines (~98 jours)
- **Dashboard Streamlit interactif** — KPIs, tendances, prévisions avec intervalles de confiance 95%
- **Pipeline testée** — 15 tests unitaires pytest, 15/15 passent ✅

---

📌 Vue d'ensemble
RADAR Customer Intelligence est un outil de pilotage commercial qui permet de :

Segmenter automatiquement les clients en 4 profils RFM

Prévoir les revenus par segment sur 14 semaines (~98 jours)

Visualiser les KPIs, tendances et prévisions via un dashboard interactif Streamlit

---

🗂️ Structure du projet
text
RadarCustomer_Intelligence/
├── app/
│   └── app.py                  # Dashboard Streamlit (3 pages)
├── src/
│   ├── data_loader.py          # Chargement & nettoyage des données
│   ├── segmentation.py         # Modèle de segmentation RFM (K-Means)
│   └── forecasting.py          # Prévisions Prophet par segment
├── data/
│   ├── raw/                    # Données brutes (StockX/Footwear 2018-2026)
│   └── processed/
│       └── forecasts.csv       # Prévisions générées (auto)
├── tests/
│   └── test_pipeline.py        # 15 tests unitaires pytest
└── README.md

Les clients sont segmentés selon 3 dimensions :
Recency =	Nombre de jours depuis le dernier achat
Frequency =	Nombre total de commandes
Monetary	= Montant total dépensé (€)

Les 4 segments :

Segment      	Profil	                                Clients
🏆 Champions	Acheteurs récents, fréquents, gros paniers	61
💚 Clients Fidèles	Réguliers et stables	                136
⚠️ Clients à Risque	Actifs mais en déclin               	85
💤 Clients Inactifs	Disparus depuis longtemps           	42

---

📈 Forecasting
Les prévisions sont générées par Facebook Prophet avec :

yearly_seasonality=True — détection des pics annuels (Noël, soldes, rentrée)
weekly_seasonality=True — patterns hebdomadaires
changepoint_prior_scale=0.3 — flexibilité adaptée aux vraies données
FORECAST_HORIZON = 14 semaines (~98 jours)
interval_width=0.95 — intervalle de confiance à 95%

---

🧪 Tests unitaires
15 tests couvrant l'ensemble de la pipeline :

Classe	Tests	Ce qui est vérifié
TestDataLoading	4	CSV, colonnes, segments présents
TestSegmentationRFM	5	Recency/monetary positifs, distribution équilibrée
TestForecasting	5	Prévisions futures, NaN, intervalle, horizon ≥ 90j
TestCoherenceGlobale	1	Champions > Inactifs en revenus prévus
text
15 passed in 0.64s 

---

📊 Dashboard Streamlit
3 pages disponibles :

📊 KPI Dashboard — revenus par segment, évolution mensuelle
🎯 Segmentation — clusters RFM, distribution des clients
📈 Forecasting — prévisions journalières par segment avec intervalle de confiance 95%

---

👤 Auteur
Sami Lahlah — M2 Quantitative Finance
Projet : Analyse prédictive de la clientèle retail sneakers
