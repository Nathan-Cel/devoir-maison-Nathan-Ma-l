# Changelog

Toutes les évolutions notables de VéloCité. Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/),
numérotation [SemVer](https://semver.org/lang/fr/) : MAJEUR.MINEUR.CORRECTIF.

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
