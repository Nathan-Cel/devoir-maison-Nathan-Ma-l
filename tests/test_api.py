"""Tests de l'API : SQUELETTE À COMPLÉTER (étape 4 du TP).

À lancer après l'entraînement : l'API charge models/model.pkl à son démarrage.
Lancer : pytest tests/test_api.py -v   (depuis la racine du projet)
"""
import sys

import pytest

sys.path.insert(0, ".")          # pour que « from app.main import app » fonctionne

# Un relevé valide : sortie de concert, mardi soir de pluie, 3 vélos restants.
# Pour fabriquer un cas invalide : RELEVE | {"meteo": "neige"}
RELEVE = {"heure": 22, "jour_semaine": "mardi", "vacances_scolaires": 0, "jour_ferie": 0,
          "meteo": "pluie", "temperature": 9.5, "velos_dispo": 3,
          "evenement_arena": "concert"}


@pytest.fixture(scope="module")
def api():
    """Un faux client HTTP qui appelle l'API sans lancer uvicorn."""
    from fastapi.testclient import TestClient

    from app.main import app
    return TestClient(app)


def test_health(api):
    reponse = api.get("/health")
    assert reponse.status_code == 200
    assert reponse.json()["status"] == "ok"


def test_predict(api):
    reponse = api.post("/predict", json=RELEVE)
    assert reponse.status_code == 200
    corps = reponse.json()
    assert 0 <= corps["risque"] <= 1
    assert isinstance(corps["vide_dans_1h"], bool)


def test_refuse_une_meteo_inconnue(api):
    reponse = api.post("/predict", json=RELEVE | {"meteo": "neige"})
    assert reponse.status_code == 422


@pytest.mark.parametrize("champ, valeur", [
    ("heure", 25),
    ("velos_dispo", -1),
    ("jour_ferie", 2),
    ("champ_inconnu", 1),
])
def test_refuse_une_valeur_hors_domaine(api, champ, valeur):
    reponse = api.post("/predict", json=RELEVE | {champ: valeur})
    assert reponse.status_code == 422
