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
{"prediction":0,"probability":0.222,"model_version":"v2.0.0","request_id":"2fd3ff96-6b70-4a22-8ef7-20054e35fe4b"}
```

### 3. Extrait de `logs/api.log` (5 à 10 lignes)

```bash
$ tail -n 8 logs/api.log
{"text": "2026-12-09 10:24:54.280 | INFO     | app.main:lifespan:56 - Model loaded: pyrenex_risk_v2 v2.0.0\n", "record": {"elapsed": {"repr": "0:00:01.434886", "seconds": 1.434886}, "exception": null, "extra": {"name": "pyrenex_risk_v2", "version": "v2.0.0"}, "file": {"name": "main.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/main.py"}, "function": "lifespan", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 56, "message": "Model loaded: pyrenex_risk_v2 v2.0.0", "module": "main", "name": "app.main", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.280430+01:00", "timestamp": 1796808294.28043}}}
{"text": "2026-12-09 10:24:54.282 | INFO     | app.middleware:dispatch:44 - GET /health 200 0.33ms\n", "record": {"elapsed": {"repr": "0:00:01.437373", "seconds": 1.437373}, "exception": null, "extra": {"request_id": "09834356-15d9-4251-a4f9-9ec9d4f6ddbe", "method": "GET", "path": "/health", "endpoint": "/health", "status": 200, "latency_ms": 0.33}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /health 200 0.33ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.282917+01:00", "timestamp": 1796808294.282917}}}
{"text": "2026-12-09 10:24:54.285 | INFO     | app.middleware:dispatch:44 - GET /info 200 0.25ms\n", "record": {"elapsed": {"repr": "0:00:01.440025", "seconds": 1.440025}, "exception": null, "extra": {"request_id": "a19ffeb3-288d-4ed5-957c-af7283c01f8e", "method": "GET", "path": "/info", "endpoint": "/info", "status": 200, "latency_ms": 0.25}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "GET /info 200 0.25ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.285569+01:00", "timestamp": 1796808294.285569}}}
{"text": "2026-12-09 10:24:54.355 | INFO     | app.middleware:dispatch:44 - POST /predict 200 68.12ms\n", "record": {"elapsed": {"repr": "0:00:01.510003", "seconds": 1.510003}, "exception": null, "extra": {"request_id": "2f707989-9e08-4530-82cd-4416008d1449", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 200, "latency_ms": 68.12}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 44, "message": "POST /predict 200 68.12ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.355547+01:00", "timestamp": 1796808294.355547}}}
{"text": "2026-12-09 10:24:54.359 | WARNING  | app.middleware:dispatch:44 - POST /predict 422 0.66ms\n", "record": {"elapsed": {"repr": "0:00:01.514433", "seconds": 1.514433}, "exception": null, "extra": {"request_id": "ad1fb3dc-9e69-44d2-bac0-d598bb3f2757", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 422, "latency_ms": 0.66}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "⚠️", "name": "WARNING", "no": 30}, "line": 44, "message": "POST /predict 422 0.66ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.359977+01:00", "timestamp": 1796808294.359977}}}
{"text": "2026-12-09 10:24:54.363 | WARNING  | app.middleware:dispatch:44 - POST /predict 422 0.66ms\n", "record": {"elapsed": {"repr": "0:00:01.517924", "seconds": 1.517924}, "exception": null, "extra": {"request_id": "51276a83-98c9-4e46-9317-b360c5863f14", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 422, "latency_ms": 0.66}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "⚠️", "name": "WARNING", "no": 30}, "line": 44, "message": "POST /predict 422 0.66ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.363468+01:00", "timestamp": 1796808294.363468}}}
{"text": "2026-12-09 10:24:54.366 | WARNING  | app.middleware:dispatch:44 - POST /predict 422 0.59ms\n", "record": {"elapsed": {"repr": "0:00:01.521037", "seconds": 1.521037}, "exception": null, "extra": {"request_id": "7deb26e3-ce71-4834-8f61-824f5b0c6420", "method": "POST", "path": "/predict", "endpoint": "/predict", "status": 422, "latency_ms": 0.59}, "file": {"name": "middleware.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/middleware.py"}, "function": "dispatch", "level": {"icon": "⚠️", "name": "WARNING", "no": 30}, "line": 44, "message": "POST /predict 422 0.59ms", "module": "middleware", "name": "app.middleware", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.366581+01:00", "timestamp": 1796808294.366581}}}
{"text": "2026-12-09 10:24:54.368 | INFO     | app.main:lifespan:63 - Model released\n", "record": {"elapsed": {"repr": "0:00:01.522800", "seconds": 1.5228}, "exception": null, "extra": {}, "file": {"name": "main.py", "path": "/home/ffortea/projets/formationIA/M1-B2-scoring-api-florentin/app/main.py"}, "function": "lifespan", "level": {"icon": "ℹ️", "name": "INFO", "no": 20}, "line": 63, "message": "Model released", "module": "main", "name": "app.main", "process": {"id": 7457, "name": "MainProcess"}, "thread": {"id": 131702479382208, "name": "Thread-35 (run_blocking_portal)"}, "time": {"repr": "2026-12-09 10:24:54.368344+01:00", "timestamp": 1796808294.368344}}}
```

---