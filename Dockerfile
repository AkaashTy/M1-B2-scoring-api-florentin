# Dockerfile — M1-B2 Pyrenex Risk API
# TODO — Complète les sections marquées (cf. mini-cours 02_Dockerfile_Python_essentiel.md)

# 1. Base image (fournie — python:3.11-slim, légère et suffisante ici)
FROM python:3.11-slim

# 2. User non-root : appuser, UID 1000 (exigence DSI, limite les dégâts en cas de faille)
RUN useradd --create-home --shell /bin/bash --uid 1000 appuser

# 3. Working directory
WORKDIR /home/appuser/app

# 4. Dépendances en premier (cache layer)
COPY --chown=appuser:appuser requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 5. Code applicatif
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser models/ ./models/

# 5bis. Dossier de logs : l'app écrit logs/api.log (exclu par .dockerignore).
#    Créé et donné à appuser AVANT USER (sinon PermissionError au démarrage).
RUN mkdir -p logs && chown -R appuser:appuser logs

# 6. Passage au user non-root (après tous les COPY/RUN qui exigent root)
USER appuser

# 7. Port exposé (documentaire)
EXPOSE 8000

# 8. Healthcheck : python + urllib (pas de curl dans l'image slim)
HEALTHCHECK --interval=10s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# 9. Démarrage en forme exec : uvicorn est le PID 1 et reçoit les signaux d'arrêt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
