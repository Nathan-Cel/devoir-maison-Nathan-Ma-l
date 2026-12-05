"""Tests de la porte de qualité."""
import json
import sys

import yaml

sys.path.append("src")
from porte_qualite import verifier  # noqa: E402

SEUILS = {"roc_auc": 0.80, "f1": 0.50}


def test_accepte_un_bon_modele():
    assert verifier({"roc_auc": 0.85, "f1": 0.56}, SEUILS) == []


def test_refuse_un_modele_sous_un_seuil():
    echecs = verifier({"roc_auc": 0.85, "f1": 0.40}, SEUILS)
    assert len(echecs) == 1 and "f1" in echecs[0]


def test_refuse_un_modele_au_hasard():
    assert len(verifier({"roc_auc": 0.50, "f1": 0.33}, SEUILS)) == 2


def test_le_modele_livre_passe_la_porte():
    """metrics.json est produit par ./run.sh : le modèle versionné doit respecter params.yaml."""
    seuils = yaml.safe_load(open("params.yaml"))["evaluate"]["seuils"]
    assert verifier(json.load(open("metrics.json")), seuils) == []
