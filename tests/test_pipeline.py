# tests/test_pipeline.py
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ─── 1. TESTS DONNÉES ────────────────────────────────────────────────
class TestDataLoading:

    def test_forecasts_csv_exists(self):
        import os
        assert os.path.exists("data/processed/forecasts.csv"), \
            "forecasts.csv manquant — relancez forecasting.py"

    def test_forecasts_colonnes(self):
        df = pd.read_csv("data/processed/forecasts.csv")
        required = {"ds", "yhat", "yhat_lower", "yhat_upper", "segment"}
        assert required.issubset(df.columns), \
            f"Colonnes manquantes : {required - set(df.columns)}"

    def test_forecasts_pas_vide(self):
        df = pd.read_csv("data/processed/forecasts.csv")
        assert len(df) > 0, "forecasts.csv est vide"

    def test_forecasts_segments(self):
        df = pd.read_csv("data/processed/forecasts.csv")
        segments_attendus = {"Champions", "Clients Fidèles",
                             "Clients à Risque", "Clients Inactifs"}
        segments_reels = set(df["segment"].unique())
        assert segments_attendus == segments_reels, \
            f"Segments incorrects : {segments_reels}"


# ─── 2. TESTS SEGMENTATION RFM ───────────────────────────────────────
class TestSegmentationRFM:

    @pytest.fixture
    def rfm_sample(self):
        """Jeu de données RFM minimal pour les tests."""
        return pd.DataFrame({
            "recency":   [5,  30, 100, 365],
            "frequency": [20, 10,   3,   1],
            "monetary":  [500, 200, 50, 10],
        })

    def test_rfm_colonnes_Presentes(self, rfm_sample):
        assert {"recency", "frequency", "monetary"}.issubset(rfm_sample.columns)

    def test_rfm_recency_positive(self, rfm_sample):
        assert (rfm_sample["recency"] >= 0).all(), \
            "Recency ne peut pas être négative"

    def test_rfm_monetary_positif(self, rfm_sample):
        assert (rfm_sample["monetary"] > 0).all(), \
            "Monetary doit être > 0"

    def test_nb_segments(self):
        df = pd.read_csv("data/processed/forecasts.csv")
        assert df["segment"].nunique() == 4, \
            "Il doit y avoir exactement 4 segments"

    def test_distribution_segments(self):
        """Vérifie que les champions sont < 50% du total."""
        df = pd.read_csv("data/processed/forecasts.csv")
        counts = df.groupby("segment")["yhat"].count()
        total = counts.sum()
        for seg, count in counts.items():
            assert count / total < 0.5, \
                f"Segment '{seg}' représente plus de 50% — distribution suspecte"


# ─── 3. TESTS FORECASTING PROPHET ───────────────────────────────────
class TestForecasting:

    @pytest.fixture
    def forecast_df(self):
        return pd.read_csv("data/processed/forecasts.csv", parse_dates=["ds"])

    def test_previsions_futures(self, forecast_df):
        """Les prévisions doivent contenir des dates après aujourd'hui."""
        today = pd.Timestamp.today()
        futur = forecast_df[forecast_df["ds"] > today]
        assert len(futur) > 0, "Aucune prévision future trouvée"

    def test_yhat_positif(self, forecast_df):
        """Les revenus prévus ne peuvent pas être négatifs."""
        futur = forecast_df[forecast_df["ds"] > pd.Timestamp.today()]
        assert (futur["yhat"] >= 0).all(), \
            "Des prévisions futures sont négatives"

    def test_intervalle_confiance_coherent(self, forecast_df):
        """yhat doit être entre yhat_lower et yhat_upper."""
        ok = (
            (forecast_df["yhat"] >= forecast_df["yhat_lower"]) &
            (forecast_df["yhat"] <= forecast_df["yhat_upper"])
        )
        assert ok.all(), "Intervalle de confiance incohérent (yhat hors bornes)"

    def test_horizon_suffisant(self, forecast_df):
        """Vérifier qu'on a au moins 90 jours de prévisions."""
        today = pd.Timestamp.today()
        futur = forecast_df[forecast_df["ds"] > today]
        horizon = (futur["ds"].max() - today).days
        assert horizon >= 90, \
            f"Horizon trop court : {horizon} jours (minimum 90)"

    def test_pas_de_nan(self, forecast_df):
        for col in ["yhat", "yhat_lower", "yhat_upper"]:
            assert forecast_df[col].isna().sum() == 0, \
                f"NaN détectés dans la colonne {col}"


# ─── 4. TESTS COHÉRENCE GLOBALE ──────────────────────────────────────
class TestCoherenceGlobale:

    def test_champions_revenus_superieurs(self):
        """Les Champions doivent avoir un yhat moyen > Clients Inactifs."""
        df = pd.read_csv("data/processed/forecasts.csv")
        futur = df[df["ds"] > str(pd.Timestamp.today().date())]
        moy = futur.groupby("segment")["yhat"].mean()
        assert moy.get("Champions", 0) > moy.get("Clients Inactifs", 0), \
            "Champions devrait générer plus de revenus que Clients Inactifs"