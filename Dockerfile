FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt \
    && addgroup --system swambok \
    && adduser --system --ingroup swambok --home /app swambok

COPY swambok /app/swambok
COPY migrations /app/migrations
COPY fixtures /app/fixtures
RUN mkdir -p /app/data && chown -R swambok:swambok /app

USER swambok
EXPOSE 8092
HEALTHCHECK --interval=20s --timeout=5s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8092/healthz', timeout=5)"
CMD ["sh", "-c", "python -m swambok migrate && python -m swambok seed-demo && python -m swambok serve --host 0.0.0.0 --port 8092"]
