# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

[![CI](https://github.com/Nathan-Cel/devoir-maison-Nathan-Ma-l/actions/workflows/ci.yml/badge.svg)](https://github.com/Nathan-Cel/devoir-maison-Nathan-Ma-l/actions/workflows/ci.yml)

TP maison MLOps (aivancity, PGE3), en binôme : **Nathan Celerier** et **Maël Razafimbelo**.
Le prototype d'un data scientist, qui « marchait sur son PC », devenu un service versionné, reproductible,
testé, vérifié par une CI, conteneurisé et livré en deux versions (`v1.0.0`, `v1.1.0`).

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle
s'occupe d'une station bien réelle : celle de **Paris-Bercy, devant l'Accor Arena**
(12e). À la sortie d'un concert, des centaines de spectateurs cherchent un vélo
en même temps ; le week-end, Bercy Village et le parc de Bercy attirent du monde.
L'équipe veut prévoir **si la station sera vide dans l'heure** pour y envoyer à
l'avance un camion de vélos.

## Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 Novembre, programmation
  de l'Accor Arena (relevée sur des billetteries en ligne, une date a pu changer),
  météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, licence CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible. Ce ne sont **pas** des données d'un
  opérateur de vélos. Le script `src/generer_donnees.py` les recrée à l'identique.

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` (vraie météo de l'heure) |
| `temperature` | température de l'heure, en °C (Open-Meteo) |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Structure

```
data/raw/                  données brutes (releves.csv, meteo_bercy.csv) – md5 vérifié
params.yaml                graines, hyperparamètres, empreintes md5, seuils de qualité
run.sh                     chaîne complète : md5 -> prepare -> train -> evaluate -> porte de qualité
src/verifier_donnees.py    contrôle md5 des données brutes
src/prepare.py             encodage + découpage -> data/processed/
src/train.py               entraînement -> models/model.pkl
src/evaluate.py            évaluation -> metrics.json (versionné)
src/porte_qualite.py       refuse le modèle sous les seuils
app/main.py                API FastAPI (/health avec la version, /predict avec validation 422)
tests/                     données, porte de qualité, API
Dockerfile, compose.yaml   image python:3.12-slim, service avec healthcheck
VERSION, CHANGELOG.md      version livrée et historique des versions
.github/workflows/ci.yml   CI : ./run.sh puis pytest à chaque push et pull request
```

## Tout relancer depuis un poste neuf

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt    # versions épinglées (==)
./run.sh                           # md5 des données -> prepare -> train -> evaluate -> porte de qualité
pytest
```

`run.sh` vérifie d'abord l'empreinte md5 des données brutes (attendue dans `params.yaml`, calculée en
Python avec `hashlib` pour marcher sous Windows, Mac, Linux et dans la CI), puis enchaîne la chaîne et
s'arrête à la première erreur.

Sous Windows, lancer `./run.sh` depuis **Git Bash** (ou WSL).

## Métriques et reproductibilité

**Métriques obtenues**, identiques à chaque exécution (Python 3.12) :

| Version | | accuracy | F1 | ROC AUC |
|---|---|---|---|---|
| v1.0.0 | 1er `./run.sh` | 0.8104 | 0.5641 | 0.849 |
| v1.0.0 | 2e `./run.sh` | 0.8104 | 0.5641 | 0.849 |
| v1.1.0 | 1er `./run.sh` | 0.7807 | 0.5931 | 0.8617 |
| v1.1.0 | 2e `./run.sh` | 0.7807 | 0.5931 | 0.8617 |

`metrics.json` est versionné : après `./run.sh`, `git status` reste propre, ce qui prouve que les
métriques n'ont pas bougé.

## Seuils de qualité

Dans `params.yaml` (`evaluate.seuils`) : **ROC AUC ≥ 0,80** et **F1 ≥ 0,50**. `run.sh` s'arrête
(code 1, « MODÈLE REFUSÉ ») si le modèle passe sous l'un d'eux.

- **ROC AUC 0,80** : un modèle au hasard fait 0,5. 0,80 garantit que le modèle classe bien les heures
  à risque avant les autres, tout en laissant une marge sous la v1.0.0 (0,849) pour qu'un simple
  réglage ne bloque pas la livraison.
- **F1 0,50** : la station est vide dans l'heure dans environ 20 % des relevés. Prédire « vide » à
  chaque fois donne un F1 de 0,33 : sous 0,50, le modèle n'apporte pas assez par rapport à « envoyer
  un camion à chaque fois ». On regarde le F1 et pas l'accuracy, qui serait de 80 % en prédisant
  toujours « pas vide ».

## Intégration continue

Le workflow `.github/workflows/ci.yml` lance ruff (Lint), `./run.sh` puis `pytest` à chaque push sur `main` et à chaque
pull request. Badge en haut de ce README ; historique dans l'onglet [Actions](https://github.com/Nathan-Cel/devoir-maison-Nathan-Ma-l/actions).

## Docker

Le modèle est copié dans l'image : l'entraîner avant de construire.

```bash
./run.sh                           # crée models/model.pkl
docker compose up -d --build       # construit l'image et lance le service
docker compose ps                  # STATUS doit afficher (healthy)
docker compose down
```

```
$ docker compose ps
NAME                 IMAGE          COMMAND                  SERVICE   CREATED         STATUS                   PORTS
kit-velocite-api-1   velocite:dev   "uvicorn app.main:ap…"   api       6 seconds ago   Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
```

Une sortie de concert (mardi soir de pluie, 3 vélos restants) :

```
$ curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"risque":0.744,"vide_dans_1h":true}
```

Une météo inconnue est refusée (422, et non plus 500) :

```
$ curl -i -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"neige","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
HTTP/1.1 422 Unprocessable Entity
date: Sun, 06 Dec 2026 16:31:58 GMT
server: uvicorn
content-length: 183
content-type: application/json

{"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige","ctx":{"expected":"'soleil', 'nuageux' or 'pluie'"}}]}
```

Capture (à gauche `docker compose ps` et les deux curl, à droite les journaux du service) :

![docker compose ps healthy, curl concert puis « neige » refusé en 422](captures/docker.png)

## Versions

Historique détaillé et métriques avant / après : [CHANGELOG.md](CHANGELOG.md).

| Version | Changement | F1 | ROC AUC | Image |
|---|---|---|---|---|
| `v1.0.0` | projet corrigé (étapes 1 à 6) | 0.5641 | 0.849 | `velocite:1.0.0` |
| `v1.1.0` | `max_depth` 8 → 5 | 0.5931 | 0.8617 | `velocite:1.1.0` |

**La v1.1.0 est-elle meilleure ?** Oui sur les métriques retenues : F1 et ROC AUC progressent, et elle repère
43 stations vides sur 54 au lieu de 33, au prix de plus de fausses alertes (48 contre 30) et d'une accuracy
un peu plus basse (0.78 contre 0.81).
**La garderiez-vous en service ?** Oui : pour VéloCité, rater une station vide à la sortie d'un concert coûte
plus cher qu'un camion envoyé pour rien, et le modèle sur-apprend moins.

Construire les deux images (chacune embarque son propre modèle et son `VERSION`) :

```bash
git checkout v1.0.0 && ./run.sh && docker build -t velocite:1.0.0 .
git checkout v1.1.0 && ./run.sh && docker build -t velocite:1.1.0 .
```

Passer de la v1.1.0 à la v1.0.0 (retour arrière) :

```
$ docker run -d --name velocite -p 8000:8000 velocite:1.1.0
5a56e7196b31
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.1.0"}
$ docker rm -f velocite
velocite
$ docker run -d --name velocite -p 8000:8000 velocite:1.0.0
3bf483e1af1b
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.0.0"}
```

## Défauts trouvés

| Défaut | Cause | Correction |
|---|---|---|
| Métriques différentes à chaque lancement (1) | `train_test_split` sans `random_state` : le découpage change | Graine `prepare.seed` lue dans `params.yaml` |
| Métriques différentes à chaque lancement (2) | `RandomForestClassifier` sans `random_state` | Graine `train.seed` lue dans `params.yaml` |
| Les graines de `params.yaml` n'étaient lues par aucun script | Paramètres déclarés mais ignorés | Lus par `prepare.py` et `train.py` |
| Installation différente dans six mois | `requirements.txt` sans versions | Versions épinglées (`==`) |
| Données modifiables sans le voir | Aucune empreinte | md5 dans `params.yaml`, vérifié par `src/verifier_donnees.py` et un test |
| md5 différent entre Windows et la CI | Git convertit les fins de ligne (CRLF/LF) des CSV | `.gitattributes` : `data/raw/*.csv -text` |
| On peut livrer un modèle moins bon sans s'en rendre compte | Aucune porte de qualité | Seuils dans `params.yaml`, `run.sh` s'arrête en dessous, test `test_le_modele_livre_passe_la_porte` |
| `git status` modifié après `./run.sh` sous Windows | `metrics.json` écrit en CRLF (mode texte Windows) | `open(..., newline="\n")` dans `evaluate.py` |
| Pas de chaîne unique | Scripts lancés à la main | `run.sh` |
| `"meteo": "neige"` → erreur 500 | `KeyError` dans l'encodage : aucune validation des entrées | Validation Pydantic (`Literal`) → 422 |
| `"heure": 25` accepté | Aucune borne | `Field(ge=0, le=23)` (idem `velos_dispo` 0–35) → 422 |
| `/health` ne donne pas la version | — | `/health` renvoie le contenu de `VERSION` |
| Découpage aléatoire sur des relevés horaires | Des heures voisines se retrouvent dans train et test : l'évaluation est un peu optimiste | Conservé (consigne), signalé ; un découpage temporel serait plus honnête |

## Bonus

- **ruff + pre-commit** : `ruff.toml` + `.pre-commit-config.yaml`. ruff vérifie le style et les erreurs
  (imports inutiles, variables non définies) à chaque `git commit` ; l'étape « Lint » de la CI fait la
  même vérification pour tout le monde. Installation : `pip install pre-commit && pre-commit install`.
- **Dependabot** : `.github/dependabot.yml`. Chaque semaine, Dependabot ouvre une pull request quand une
  dépendance de `requirements.txt` ou une action GitHub a une nouvelle version ; la CI la teste avant
  fusion, donc on met à jour sans casser la reproductibilité.
