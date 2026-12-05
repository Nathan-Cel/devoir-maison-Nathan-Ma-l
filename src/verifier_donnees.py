"""Vérifie que les données brutes n'ont pas changé (empreintes md5 de params.yaml).

En Python (hashlib) plutôt qu'avec md5sum : marche pareil sous Windows, Mac, Linux et dans la CI.
Usage : python src/verifier_donnees.py
"""
import hashlib
import sys

import yaml


def md5(chemin):
    with open(chemin, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


if __name__ == "__main__":
    with open("params.yaml") as f:
        attendues = yaml.safe_load(f)["data"]["md5"]
    erreurs = 0
    for chemin, attendue in attendues.items():
        obtenue = md5(chemin)
        if obtenue == attendue:
            print(f"OK  {chemin}  {obtenue}")
        else:
            print(f"ERREUR  {chemin} : md5 {obtenue}, attendu {attendue}")
            erreurs += 1
    sys.exit(1 if erreurs else 0)
