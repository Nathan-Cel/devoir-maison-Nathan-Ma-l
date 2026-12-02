#!/usr/bin/env bash
# Chaîne complète VéloCité : vérification des données -> préparation -> entraînement -> évaluation.
# Usage (depuis la racine du projet) : ./run.sh
# S'arrête à la première erreur.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"
command -v "$PYTHON" >/dev/null 2>&1 || PYTHON=python3

echo "== 1/4 Vérification des données (md5)"
"$PYTHON" src/verifier_donnees.py
echo "== 2/4 Préparation"
"$PYTHON" src/prepare.py
echo "== 3/4 Entraînement"
"$PYTHON" src/train.py
echo "== 4/4 Évaluation"
"$PYTHON" src/evaluate.py
