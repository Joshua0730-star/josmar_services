# --- Etapa 1: construcción de dependencias ---
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

# Se copia primero el archivo estable de dependencias para aprovechar la caché.
COPY container_images/credit_scoring_service/requirements.txt ./requirements.txt

RUN python -m pip install --upgrade pip \
    && python -m pip install --prefix=/install -r requirements.txt

# --- Etapa 2: runtime ---
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8080

WORKDIR /app

# Solo pasan al runtime las dependencias ya instaladas y el código necesario.
COPY --from=builder /install /usr/local
COPY python/credit_scoring/ ./

EXPOSE 8080

CMD ["sh", "-c", "uvicorn src.server.app:app --host 0.0.0.0 --port ${PORT}"]
