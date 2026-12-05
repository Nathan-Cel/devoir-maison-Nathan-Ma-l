#!/usr/bin/env bash
# Chaîne complète VéloCité : vérification des données -> préparation -> entraînement -> évaluation -> porte de qualité.
# Usage (depuis la racine du projet) : ./run.sh
# S'arrête à la première erreur.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"
command -v "$PYTHON" >/dev/null 2>&1 || PYTHON=python3

echo "== 1/5 Vérification des données (md5)"
"$PYTHON" src/verifier_donnees.py
echo "== 2/5 Préparation"
"$PYTHON" src/prepare.py
echo "== 3/5 Entraînement"
"$PYTHON" src/train.py
echo "== 4/5 Évaluation"
"$PYTHON" src/evaluate.py
echo "== 5/5 Porte de qualité"
"$PYTHON" src/porte_qualite.py
