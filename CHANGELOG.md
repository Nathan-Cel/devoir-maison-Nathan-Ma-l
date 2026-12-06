# Changelog

Toutes les évolutions notables de VéloCité. Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/),
numérotation [SemVer](https://semver.org/lang/fr/) : MAJEUR.MINEUR.CORRECTIF.

## [1.1.0] - 2026-12-06

### Modifié
- Un seul réglage du modèle : `max_depth` passe de **8 à 5** (`params.yaml`), arbres moins profonds.

### Métriques avant / après (même jeu de test, 269 relevés, 54 heures « vide dans l'heure »)

| Version | `max_depth` | accuracy | F1 | ROC AUC | précision | rappel | vides détectés | fausses alertes |
|---|---|---|---|---|---|---|---|---|
| 1.0.0 | 8 | 0.8104 | 0.5641 | 0.849 | 0.524 | 0.611 | 33 / 54 | 30 |
| 1.1.0 | 5 | 0.7807 | **0.5931** | **0.8617** | 0.473 | **0.796** | **43 / 54** | 48 |

La porte de qualité accepte la v1.1.0 (ROC AUC 0.8617 ≥ 0.80, F1 0.5931 ≥ 0.50) ; CI verte.

### Pourquoi
- Avec `max_depth: 8`, le modèle sur-apprend : F1 de 0.85 sur l'entraînement contre 0.56 en test.
  Avec 5, l'écart se resserre (0.72 contre 0.59) : le modèle généralise mieux.
- L'accuracy baisse (0.81 → 0.78) parce que le modèle donne plus souvent l'alerte, mais elle est trompeuse
  ici (80 % en prédisant toujours « pas vide »). Les métriques retenues par la porte de qualité, F1 et ROC AUC,
  progressent.

## [1.0.0] - 2026-12-05

Première version livrable : le prototype du data scientist devient un service reproductible,
testé, intégré en continu et conteneurisé.

### Modèle (inchangé par rapport au prototype)
- RandomForest, `n_estimators: 200`, `max_depth: 8`, `class_weight="balanced"`, graine 42.
- Métriques sur le jeu de test (269 relevés), identiques à chaque `./run.sh` :

| accuracy | F1 | ROC AUC |
|---|---|---|
| 0.8104 | 0.5641 | 0.849 |

### Ajouté
- `run.sh` : vérification md5 des données → préparation → entraînement → évaluation → porte de qualité.
- Porte de qualité : seuils ROC AUC ≥ 0,80 et F1 ≥ 0,50 dans `params.yaml` ; `run.sh` s'arrête en dessous.
- Tests pytest : données (md5, schéma, bornes), porte de qualité, API (prédiction, refus en 422).
- Intégration continue GitHub Actions : `./run.sh` puis `pytest` à chaque push sur `main` et à chaque pull request.
- `Dockerfile` (`python:3.12-slim`) et `compose.yaml` avec healthcheck ; fichier `VERSION`.
- Bonus : ruff + pre-commit, Dependabot.

### Corrigé
- Métriques différentes à chaque exécution : graines de `params.yaml` lues par le découpage et le RandomForest.
- Dépendances non épinglées : versions figées (`==`).
- Données non contrôlées : empreinte md5 vérifiée avant la chaîne.
- API : `"meteo": "neige"` renvoyait 500, `"heure": 25` était accepté → validation Pydantic, erreur 422.
- `/health` renvoie la version.
- `git status` modifié après `./run.sh` sous Windows : `metrics.json` écrit en fins de ligne LF.
