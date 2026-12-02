# Ressources M1-B2 — Packager le modèle Pyrenex et l'exposer en API conteneurisée

> Brief associé : **M1-B2**.
> Mode : individuel, en 2 séances. Les durées sont dans l'énoncé Simplonline.

Ce dossier rassemble **les 5 mini-cours** auxquels le brief M1-B2 fait
référence, plus les liens officiels. Le squelette de code est le repo template
GitHub lui-même (`ia-g2-parcours-m1-b2`) : ce dossier en fait partie.

Tu as déjà vu FastAPI + Docker en M0. **M1-B2 est différent** : tu passes
côté **production maison**, c'est toi qui crées et qui livres. Les mini-cours
insistent sur les écarts entre intégration (M0) et production (M1+).

---

## Ordre de mobilisation au fil du brief

| Tâche du brief | Mini-cours associé |
|---|---|
| **Séance 1** | |
| 1. Reprise du modèle M1-B1 + test de contrat en première vérification | mini-cours M1-B1 `05_Persistance` + section « Le contract test » du [`03`](./03_Pytest_TestClient_essentiel.md) |
| 2. Squelette FastAPI (`/health`, `/info`, `/predict`) | [`01_FastAPI_Pydantic_ml_essentiel.md`](./01_FastAPI_Pydantic_ml_essentiel.md) |
| 3. Dockerfile minimal | [`02_Dockerfile_Python_essentiel.md`](./02_Dockerfile_Python_essentiel.md) |
| **Séance 2** | |
| 8. Challenge seuil (repo M1-B1) | mini-cours M1-B1 `02_Metrics_classif_desequilibree` + section « Challenge seuil » du README |
| 4. Tests pytest + TestClient | [`03_Pytest_TestClient_essentiel.md`](./03_Pytest_TestClient_essentiel.md) |
| 5. Loguru middleware | [`04_Loguru_middleware_essentiel.md`](./04_Loguru_middleware_essentiel.md) |
| 6. Documentation + versionning | [`05_Versionning_modele_essentiel.md`](./05_Versionning_modele_essentiel.md) |
| 7. Finitions + rendu | n/a |

Chaque mini-cours se consulte **au moment où tu en as besoin**, pendant la
tâche correspondante : lecture, puis exercice guidé.

---

## Ton repo de travail

Le repo template est la racine de ce dossier. Le cockpit (démarrage, modèle,
ordre des tâches, rendu, preuves) est dans le
[`README.md`](../README.md) à la racine : commence par lui.

> Tu dois **récupérer ton modèle de M1-B1** (`pyrenex_risk_v2.joblib` +
> `pyrenex_risk_v2.json`) et le placer dans `models/`. Le template ne le
> contient pas : c'est **ton** artefact de M1-B1. Il est committé dans ton
> repo. S'il manque ou ne se charge pas, suis la procédure du
> [`README.md`](../README.md) racine, section « Le modèle ».

---

## Ce qu'on cherche à atteindre

À la fin de M1-B2, tu dois avoir :

- Une **API FastAPI** avec 3 routes : `/health`, `/info`, `/predict`
- Une **validation Pydantic stricte** (422 sur input invalide)
- Un **Dockerfile fonctionnel** qui build et démarre
- Un **test de contrat** puis **au moins 3 tests d'API** qui passent en local **et** dans le container
- Un **middleware Loguru** avec `request_id` + latence + format structuré
- Un **README** avec schéma Mermaid, démarrage en 3 commandes et 3 preuves écrites
- Un **tag git** `v0.1.0-api` sur le commit final
- Un repo `M1-B2-scoring-api-<prenom>` propre, tout sur `main`

Compétence visée : **C6 niveau 2 (adapter)**.

---

## 🔗 Liens externes

Toutes les URLs externes utilisées dans les mini-cours sont consolidées dans
[`liens_officiels.md`](./liens_officiels.md), vérifiées avant chaque envoi de
brief par l'outillage formateur.

---

## 🆘 Bloqué·e ?

1. **Swagger** : ouvre `http://localhost:8000/docs` — souvent le plus rapide
   pour débugger une route FastAPI.
2. **Lis les logs Loguru** dans la console pour repérer les exceptions
   (méthode, chemin, statut, latence, `request_id` ; jamais de body).
3. **Test sans Docker d'abord** : `uvicorn app.main:app --reload` puis
   `curl /predict`. Si ça marche, le problème est dans le Dockerfile.
4. **Test avec Docker ensuite** : si `curl` ne répond pas, vérifie le
   `EXPOSE` + `-p 8000:8000` + le `0.0.0.0` dans le `CMD uvicorn`.
5. **Demande de l'aide**, à l'oral ou par écrit dans le fil Discord du brief :
   les deux se valent. Par écrit, colle la commande lancée et le message
   d'erreur complet.
