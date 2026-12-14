FROM node:22-alpine AS frontend-build
WORKDIR /workspace/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-alpine AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NOTEBOOK_PREFLIGHT_MODE=hosted
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN apk upgrade --no-cache \
    && pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y setuptools wheel \
    && pip uninstall -y pip
COPY backend/ ./backend/
COPY benchmarks/synthetic-v2/ ./benchmarks/synthetic-v2/
COPY --from=frontend-build /workspace/frontend/dist/ ./frontend/dist/
RUN addgroup -S -g 10001 notebook-preflight \
    && adduser -S -D -H -u 10001 -G notebook-preflight notebook-preflight \
    && chown -R notebook-preflight:notebook-preflight /app
USER 10001:10001
EXPOSE 10000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD ["python", "-c", "import urllib.request; from backend.serve import listen_port; urllib.request.urlopen(f'http://127.0.0.1:{listen_port()}/api/ready', timeout=3)"]
CMD ["python", "-m", "backend.serve"]
