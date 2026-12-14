# Образ сервера ClownCode (FastAPI). Сборка: docker build -t clowncode-backend .
FROM python:3.12-alpine AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=builder /install /usr/local
COPY . .
RUN apk upgrade --no-cache \
    && adduser -S -D -H app \
    && mkdir -p /app/log /app/media \
    && chown app /app/log /app/media
USER app
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
# Application middleware records the path without query parameters; disable the
# default access log because verification and WebSocket URLs contain tokens.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
