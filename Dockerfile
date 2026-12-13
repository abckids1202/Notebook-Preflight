FROM node:22-alpine AS frontend-build
WORKDIR /workspace/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NOTEBOOK_PREFLIGHT_MODE=hosted
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y setuptools wheel \
    && pip uninstall -y pip
COPY backend/ ./backend/
COPY benchmarks/synthetic-v2/ ./benchmarks/synthetic-v2/
COPY --from=frontend-build /workspace/frontend/dist/ ./frontend/dist/
RUN useradd --system --create-home --uid 10001 notebook-preflight \
    && chown -R notebook-preflight:notebook-preflight /app
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/ready', timeout=3)"]
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
