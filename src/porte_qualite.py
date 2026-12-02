"""Porte de qualité : refuse un modèle dont les métriques sont sous les seuils de params.yaml.

Usage : python src/porte_qualite.py   (lit metrics.json ; code de sortie 1 si refusé)
"""
import json
import sys

import yaml


def verifier(metriques, seuils):
    """Renvoie la liste des métriques sous leur seuil (liste vide = modèle accepté)."""
    return [f"{nom} = {metriques[nom]} < seuil {seuil}"
            for nom, seuil in seuils.items() if metriques[nom] < seuil]


if __name__ == "__main__":
    with open("params.yaml") as f:
        seuils = yaml.safe_load(f)["evaluate"]["seuils"]
    with open("metrics.json") as f:
        metriques = json.load(f)
    echecs = verifier(metriques, seuils)
    if echecs:
        print("MODÈLE REFUSÉ :", "; ".join(echecs))
        sys.exit(1)
    print("Modèle accepté :", ", ".join(f"{n} = {metriques[n]} >= {s}" for n, s in seuils.items()))
