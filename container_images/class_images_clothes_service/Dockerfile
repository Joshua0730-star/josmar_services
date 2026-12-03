FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build
COPY container_images/class_images_clothes_service/requirements.txt ./requirements.txt
RUN python -m pip install --upgrade pip \
    && python -m pip install --prefix=/install -r requirements.txt

FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8080

WORKDIR /app
COPY --from=builder /install /usr/local
COPY python/class_images_clothes/ ./

EXPOSE 8080
CMD ["sh", "-c", "uvicorn src.server.api.app:app --host 0.0.0.0 --port ${PORT}"]
