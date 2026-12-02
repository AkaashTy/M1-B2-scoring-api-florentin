# M1-B2 — Packager le modèle Pyrenex et l'exposer en API conteneurisée

> **Repo template GitHub.** Clique sur **« Use this template »** en haut à
> droite de cette page, puis **Create a new repository**. Nomme-le
> `M1-B2-scoring-api-<prenom>` sur **ton** compte GitHub personnel, clone-le,
> et travaille dedans. Travail individuel.

L'énoncé complet est publié sur **Simplonline** : c'est lui qui fait foi pour
les livrables et les critères. Ce README est ton tableau de bord au quotidien.
Le travail se fait en 2 séances : séance 1 (le squelette tourne), séance 2
(challenge seuil, tests, logs, doc, rendu). Les durées sont dans l'énoncé.

**Seul `main` est corrigé.** Si tu travailles sur une branche, merge-la dans
`main` avant le rendu.

---

## Démarrage

```bash
# 0. Clone ton repo perso fraîchement créé
git clone git@github.com:<ton-user>/M1-B2-scoring-api-<prenom>.git
cd M1-B2-scoring-api-<prenom>

# 1. Environnement virtuel (Python 3.11)
python -m venv .venv && source .venv/bin/activate     # Linux/macOS
# .venv\Scripts\activate                              # Windows

# 2. Dépendances
pip install -r requirements.txt
#    Option uv : `uv venv` n'embarque PAS pip, il faut donc `uv pip` :
# uv venv --python 3.11 && source .venv/bin/activate
# uv pip install -r requirements.txt

# 3. Ton modèle de M1-B1 (voir la section suivante), puis ajoute-le à Git
#    Adapte le chemin vers ton repo M1-B1 (ici : un dossier voisin).
cp ../M1-B1-scoring-<prenom>/models/pyrenex_risk_v2.joblib ./models/
cp ../M1-B1-scoring-<prenom>/models/pyrenex_risk_v2.json   ./models/
git add models/ && git commit -m "chore(model): add M1-B1 model and metadata"
```

---

## Le modèle (depuis M1-B1)

Le service ne démarre pas sans `models/pyrenex_risk_v2.joblib` et
`models/pyrenex_risk_v2.json`. Les deux fichiers sont **committés dans ton
repo** : ils sont nécessaires au build Docker et à la correction.

Si ton modèle de M1-B1 manque ou ne se charge pas, écris à la formatrice, en
message privé ou dans le fil Discord du brief, au choix : elle t'envoie un
modèle de référence (mêmes noms de fichiers, mêmes versions de bibliothèques).
Sans modèle, `pytest -v` donne 1 `SKIPPED` (test de contrat) et 3 erreurs
(tests d'API) : ce n'est pas un succès.

Les métadonnées `.json` ont une clé `feature_columns` qui contient deux listes,
`numeric` et `categorical` : ton schéma Pydantic doit les refléter.

Les versions de `scikit-learn`, `pandas`, `numpy` et `joblib` de
`requirements.txt` sont celles de M1-B1. Si tu en changes une, tu peux casser
le chargement de ton modèle.

---

## Première vérification : le test de contrat

Une fois ton modèle dans `models/` et `valid_payload` complété dans
`tests/conftest.py` (une ligne du holdout de M1-B1 sans valeur vide : `emp_length` et `revol_util` y sont parfois vides), lance :

```bash
pytest tests/test_model_contract.py -v
```

Il doit passer (`PASSED`, pas `SKIPPED`) avant que tu écrives la moindre
route. S'il est rouge, le problème vient du modèle ou de son packaging, pas de
l'API. Un `pytest -v` complet lance de toute façon ce test en premier.

---

## Ordre des tâches

Le détail, les durées et les critères sont dans l'énoncé Simplonline.

**Séance 1**

1. Reprise du modèle : copie, première vérification (test de contrat), prédiction de référence identique à celle de ton notebook M1-B1
2. Squelette FastAPI : `/health`, `/info`, `/predict` (mini-cours 01)
3. Dockerfile minimal : build, run, `curl /health` (mini-cours 02)

**Séance 2**

8. En ouverture : challenge seuil, dans ton repo M1-B1 (section suivante)
4. Tests pytest : test de contrat d'abord, puis au moins 3 tests d'API, en local et dans le container (mini-cours 03)
5. Loguru : enrichir le middleware fourni (mini-cours 04)
6. README et versionning : schéma Mermaid, démarrage en 3 commandes, `curl /predict`, tag `v0.1.0-api` (mini-cours 05)

7. Finitions : relecture, imports, type hints, 3 preuves dans le README, tag poussé, lien déposé sur Simplonline. La formatrice présente aussi quelques points communs vus à la correction de M1-B1 : elle expose, personne n'est interrogé, le résumé est posté dans le fil.

Pour t'aider : Swagger sur `http://localhost:8000/docs`, les mini-cours de
[`./ressources/`](./ressources/), puis le fil Discord du brief.

---

## Challenge seuil (tâche 8, obligatoire, non noté)

À faire **dans ton repo M1-B1**, avec ton modèle promu `models/pyrenex_risk_v2.joblib`.
La question du client : *un défaut coûte 5 fois plus cher qu'un bon client refusé.
À partir de quelle probabilité de défaut refuse-t-on le prêt ?*

1. **Test interne seulement.** Refais le split de la tâche 3 de M1-B1, mêmes
   paramètres (`test_size=0.2`, `stratify=y`, `random_state=42`), sur
   `data/lending_club_train.csv`. Le holdout ne sert pas encore.
2. Calcule `p = pipeline.predict_proba(X_test)[:, 1]`. Pour chaque seuil
   0,3 / 0,5 / 0,7 : `y_pred = (p >= seuil).astype(int)`, puis précision et
   rappel de la classe défaut (`precision_score`, `recall_score`) et nombre de
   refus (`y_pred.sum()`).
3. Calcule l'accuracy de la règle « tout accepter » (`y_pred` = que des 0) et
   compare-la à celle de ton modèle à 0,5.
4. **Choisis ton seuil et écris-le** dans `verdict.md` avant l'étape 5.
5. Applique ce seuil **une seule fois** au holdout : rappel et précision de la
   classe défaut tiennent-ils ?

Rendu : section « Seuil » de `verdict.md` (M1-B1), 5 lignes : le seuil retenu et
pourquoi (avec le coût 5:1), ce qu'il coûte en nombre de refus, ce qu'a donné le
holdout, et ce que l'accuracy cache sur ce dataset. Commit et push sur `main`.

Piège : choisir le seuil en regardant le holdout, c'est se noter sur la copie
corrigée. Le holdout confirme, il ne choisit pas.

---

## Structure du repo

```
M1-B2-scoring-api-<prenom>/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app + lifespan + routes
│   ├── schemas.py               # Pydantic schemas (LoanApplication, Prediction)
│   └── middleware.py            # LoggingMiddleware Loguru
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # fixtures pytest (client + valid_payload)
│   ├── test_model_contract.py   # test 0 : valide le .joblib avant l'API
│   └── test_api.py              # tests routes /health, /info, /predict
├── models/                      # ton .joblib + .json depuis M1-B1 (committés)
│   └── .gitkeep
├── logs/                        # logs rotatifs (ignorés par Git)
│   └── .gitkeep
├── ressources/                  # mini-cours d'appui (lecture juste-à-temps)
├── Dockerfile                   # à compléter (cf. ressources/02)
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md                    # ce fichier
```

---

## Mini-cours d'appui

| Tâche | Mini-cours |
|---|---|
| Routes FastAPI + Pydantic ML | [`01_FastAPI_Pydantic_ml_essentiel.md`](./ressources/01_FastAPI_Pydantic_ml_essentiel.md) |
| Dockerfile Python production | [`02_Dockerfile_Python_essentiel.md`](./ressources/02_Dockerfile_Python_essentiel.md) |
| Tests pytest + TestClient | [`03_Pytest_TestClient_essentiel.md`](./ressources/03_Pytest_TestClient_essentiel.md) |
| Loguru middleware structuré | [`04_Loguru_middleware_essentiel.md`](./ressources/04_Loguru_middleware_essentiel.md) |
| Versionning modèle | [`05_Versionning_modele_essentiel.md`](./ressources/05_Versionning_modele_essentiel.md) |

Ordre de mobilisation : [`./ressources/README.md`](./ressources/README.md).

---

## Conventions de code

- Python 3.11
- Type hints sur toutes les signatures publiques
- Pas de `print` : utiliser Loguru
- `pathlib.Path` pour les chemins (pas de `os.path`)
- Tests pytest avec fixtures (pas de boilerplate dupliqué)
- Loguru en JSON (`serialize=True`) sur fichier, coloré en console
- Messages de commit au format `type(scope): description`

---

## Rendu

Tout est sur `main`, avec le tag `v0.1.0-api` poussé (`git push --tags`).
Tu déposes le **lien de ton repo sur Simplonline**. Pas d'envoi par mail ni
par Discord.

Avant de déposer :

- [ ] `pytest tests/test_model_contract.py -v` passe en premier, puis `pytest -v` est vert en local
- [ ] `pytest -v` est vert aussi dans le container
- [ ] `docker ps` affiche `(healthy)` pour ton conteneur
- [ ] Les 3 preuves ci-dessous sont collées dans ce README
- [ ] `models/pyrenex_risk_v2.joblib` et `.json` sont committés ; `logs/*.log` ne l'est pas
- [ ] Le tag `v0.1.0-api` est visible sur GitHub
- [ ] `main` contient tout (vérifie sur GitHub, branche `main`)

---

## Preuves (à la place d'une démo)

Colle ici, sous chaque titre, ce que tu obtiens sans travail supplémentaire.
La doc de ton service (schéma Mermaid, démarrage en 3 commandes, exemple
`curl`, versionning, préparation M5) s'écrit dans ce même README, au-dessus de
cette section.

### 1. Sortie de `pytest -v`

```text
(colle la sortie ici)
```

### 2. Un `curl` sur `/predict` avec sa réponse

```text
(colle la commande et la réponse JSON ici)
```

### 3. Extrait de `logs/api.log` (5 à 10 lignes)

```text
(colle ici le résultat de : tail -n 8 logs/api.log)
```

---

## Bloqué·e ?

1. **Swagger** : ouvre `http://localhost:8000/docs`, souvent le plus rapide pour déboguer.
2. **Logs** : lis `logs/api.log` pour repérer les exceptions.
3. **Tests en local d'abord, Docker ensuite** : si `pytest` est rouge en local, inutile de tester Docker.
4. **`docker logs <container>`** : voir ce que le conteneur raconte au démarrage.
5. Mini-cours dédiés dans [`./ressources/`](./ressources/).
6. Demande de l'aide, **à l'oral ou par écrit** dans le fil Discord du brief : les deux se valent. Par écrit, colle la commande lancée et le message d'erreur complet. N'attends pas 30 min sur le même problème.
