# M1-B2 — Modèle Pyrenex et API conteneurisée

API FastAPI conteneurisée qui sert le modèle de risque de défaut **Pyrenex v2**
(entraîné en M1-B1). Elle reçoit une demande de prêt et renvoie la classe
prédite (`0` = Fully Paid, `1` = Charged Off) et la probabilité de défaut.

Routes : `GET /health`, `GET /info`, `POST /predict`, Swagger sur `/docs`.

---

## Architecture

```mermaid
flowchart LR
    client["Client<br/>curl / Postman"]

    subgraph docker["Conteneur Docker : python:3.11-slim, appuser UID 1000, port 8000"]
        direction LR
        logmw["LoggingMiddleware<br/>X-Request-ID + log JSON"]
        cors["CORSMiddleware<br/>origine : localhost:3000"]
        subgraph api["FastAPI : app/main.py"]
            health["GET /health"]
            info["GET /info"]
            predict["POST /predict<br/>validation Pydantic"]
        end
        model[("pyrenex_risk_v2.joblib")]
        meta[("pyrenex_risk_v2.json")]
        logs["logs/api.log"]
    end

    client -- "HTTP JSON" --> logmw --> cors --> api
    model -. "chargé dans lifespan" .-> api
    meta -. "chargé dans lifespan" .-> api
    predict -- "predict / predict_proba" --> model
    info -- "lit" --> meta
    logmw -- "1 ligne par requête" --> logs
```

---

## Démarrage

Depuis la racine du repo cloné (port 8000 libre) :

```bash
docker build -t pyrenex-risk-api:0.1.0 .
docker run -d --name pyrenex-api -p 8000:8000 pyrenex-risk-api:0.1.0
curl http://localhost:8000/health
```

Réponse attendue : `{"status":"ok"}`.

---

## Exemple `curl /predict`

```bash
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "loan_amnt": 7600,
    "int_rate": 11.39,
    "installment": 250.22,
    "annual_inc": 72500,
    "dti": 13.12,
    "delinq_2yrs": 1,
    "fico_range_low": 725,
    "revol_util": 48.0,
    "term": "36 months",
    "grade": "B",
    "emp_length": "3 years",
    "home_ownership": "MORTGAGE",
    "verification_status": "Verified",
    "purpose": "debt_consolidation"
  }'
```

Les 14 champs sont obligatoires : un champ manquant ou un mauvais type renvoie `422`.

---

## Versionning

| Quoi | Version | Où la retrouver |
|---|---|---|
| Modèle | `v2.0.0` | `GET /info` → `model_version` ; `models/pyrenex_risk_v2.json` (commité) ; tag `v2.0.0` du repo M1-B1 |
| API | `0.1.0` | `GET /info` → `api_version` (depuis `app.version`) ; tag git `v0.1.0-api` de ce repo |

```bash
curl -s http://localhost:8000/info
```

les versions viennent du `.json` et de `app.version`.

---

## Préparation M5

- **MLflow Model Registry** pour gérer le cycle de vie (Staging → Production
  → Archived) avec validation explicite avant promotion
- **DVC** pour versionner les datasets et les modèles lourds hors-Git
- **GitHub Releases** générées automatiquement depuis les tags (changelog
  auto via `git cliff` ou `release-please`)
- **Conventional Commits** (`feat:`, `fix:`, `BREAKING CHANGE:`) → bump
  automatique de version par CI/CD
- **Decoupling repos** : repo code API et repo modèles deviennent souvent
  distincts en M5/M6 (cycles de release différents, équipes différentes)

---

## Preuves

### 1. Sortie de `pytest -v`

```bash
(.venv)$ pytest -v
================================== test session starts ========================
platform linux -- Python 3.11.18, pytest-8.3.4, pluggy-1.7.0 -- /home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin
plugins: anyio-4.6.2.post1
collected 7 items                                                                                                                                     

tests/test_model_contract.py::test_model_contract PASSED                                                                                        [ 14%]
tests/test_api.py::test_health_returns_ok PASSED                                                                                                [ 28%]
tests/test_api.py::test_info_exposes_model_metadata PASSED                                                                                      [ 42%]
tests/test_api.py::test_predict_valid_payload PASSED                                                                                            [ 57%]
tests/test_api.py::test_predict_missing_field_returns_422 PASSED                                                                                [ 71%]
tests/test_api.py::test_predict_wrong_type_returns_422 PASSED                                                                                   [ 85%]
tests/test_api.py::test_predict_out_of_bounds_returns_422 PASSED                                                                                [100%]

================================= 7 passed in 1.50s =====================================
```

### 2. Un `curl` sur `/predict` avec sa réponse

```bash
curl -s -X POST http://localhost:8000/predict   -H "Content-Type: application/json"   -d '{
    "loan_amnt": 7600,
    "int_rate": 11.39,
    "installment": 250.22,
    "annual_inc": 72500,
    "dti": 13.12,
    "delinq_2yrs": 1,
    "fico_range_low": 725,
    "revol_util": 48.0,
    "term": "36 months",
    "grade": "B",
    "emp_length": "3 years",
    "home_ownership": "MORTGAGE",
    "verification_status": "Verified",
    "purpose": "debt_consolidation"
  }'
{"prediction":0,"probability":0.222,"model_version":"v2.0.0","request_id":"3e28ffc8-6e53-4655-b509-bdc1eef7c1d4"}
```

### 3. Extrait de `logs/api.log` (5 à 10 lignes)

```bash
$ docker exec pyrenex-api tail -n 8 logs/api.log
{"text": "2026-12-09 09:52:11.872 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.7ms\n", "record": {"elapsed": {"repr": "0:29:30.581257", "seconds": 1770.581257}, "exception": null, "extra": {"request_id": "83905c59-afc1-481b-a2cc-be9af8f288fd", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.7}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.7ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:11.872877+00:00", "timestamp": 1796809931.872877}}}
{"text": "2026-12-09 09:52:21.969 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.57ms\n", "record": {"elapsed": {"repr": "0:29:40.678251", "seconds": 1780.678251}, "exception": null, "extra": {"request_id": "b31f1e3b-b19f-4645-9fd9-92a97e4e0334", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.57}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.57ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:21.969871+00:00", "timestamp": 1796809941.969871}}}
{"text": "2026-12-09 09:52:26.013 | INFO     | app.middleware:dispatch:44 - POST /predict 200 88.97ms\n", "record": {"elapsed": {"repr": "0:29:44.722297", "seconds": 1784.722297}, "exception": null, "extra": {"request_id": "8d7919d2-564a-468c-bae9-eae3e47b4df8", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 200, "latency_ms": 88.97}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "POST /predict 200 88.97ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:26.013917+00:00", "timestamp": 1796809946.013917}}}
{"text": "2026-12-09 09:52:32.063 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.27ms\n", "record": {"elapsed": {"repr": "0:29:50.772332", "seconds": 1790.772332}, "exception": null, "extra": {"request_id": "1dbe8020-8eeb-457e-a37e-b3cbbc742b10", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.27}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.27ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:32.063952+00:00", "timestamp": 1796809952.063952}}}
{"text": "2026-12-09 09:52:42.142 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.52ms\n", "record": {"elapsed": {"repr": "0:30:00.850945", "seconds": 1800.850945}, "exception": null, "extra": {"request_id": "d59bfafe-aad5-4270-9b5d-57b486ef3962", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.52}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.52ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:42.142565+00:00", "timestamp": 1796809962.142565}}}
{"text": "2026-12-09 09:52:46.167 | INFO     | app.middleware:dispatch:44 - POST /predict 200 78.25ms\n", "record": {"elapsed": {"repr": "0:30:04.876294", "seconds": 1804.876294}, "exception": null, "extra": {"request_id": "3e28ffc8-6e53-4655-b509-bdc1eef7c1d4", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 200, "latency_ms": 78.25}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "POST /predict 200 78.25ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:46.167914+00:00", "timestamp": 1796809966.167914}}}
{"text": "2026-12-09 09:52:52.264 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.36ms\n", "record": {"elapsed": {"repr": "0:30:10.972739", "seconds": 1810.972739}, "exception": null, "extra": {"request_id": "bdc4ae00-8d2b-438f-bb4c-a779bd6b2dfc", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.36}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.36ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:52:52.264359+00:00", "timestamp": 1796809972.264359}}}
{"text": "2026-12-09 09:53:02.355 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.59ms\n", "record": {"elapsed": {"repr": "0:30:21.064176", "seconds": 1821.064176}, "exception": null, "extra": {"request_id": "555bd6f7-d668-4a4e-80c9-3b9c21587e0c", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.59}, "file": {"name": "middleware.py", "path": "/home/appuser/app/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.59ms", "module": "middleware", "name": "app.middleware", "process": {"id": 1, "name": "MainProcess"}, "thread": {"id": 129941621732160, "name": "MainThread"}, "time": {"repr": "2026-12-09 09:53:02.355796+00:00", "timestamp": 1796809982.355796}}}
```

---