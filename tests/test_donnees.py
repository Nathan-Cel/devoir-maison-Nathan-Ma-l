"""Tests sur les données brutes : intégrité (md5), schéma et valeurs plausibles."""
import sys

import pandas as pd
import pytest
import yaml

sys.path.append("src")
from verifier_donnees import md5  # noqa: E402

PARAMS = yaml.safe_load(open("params.yaml"))
COLONNES = ["date_heure", "heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
            "temperature", "velos_dispo", "evenement_arena", "evenement_nom", "vide_dans_1h"]


@pytest.fixture(scope="module")
def releves():
    return pd.read_csv("data/raw/releves.csv")


@pytest.mark.parametrize("chemin, attendue", PARAMS["data"]["md5"].items())
def test_empreinte_md5(chemin, attendue):
    assert md5(chemin) == attendue


def test_schema(releves):
    assert list(releves.columns) == COLONNES
    assert len(releves) == 1344                       # 56 jours x 24 h


def test_pas_de_valeur_manquante(releves):
    colonnes = [c for c in COLONNES if c != "evenement_nom"]   # vide hors soirs d'événement
    assert releves[colonnes].notna().all().all()


def test_valeurs_dans_les_bornes(releves):
    assert releves["heure"].between(0, 23).all()
    assert releves["velos_dispo"].between(0, 35).all()
    assert set(releves["meteo"]) <= {"soleil", "nuageux", "pluie"}
    assert set(releves["evenement_arena"]) <= {"aucun", "concert", "spectacle"}
    for col in ["vacances_scolaires", "jour_ferie", "vide_dans_1h"]:
        assert set(releves[col]) <= {0, 1}


def test_une_ligne_par_heure(releves):
    assert releves["date_heure"].is_unique
