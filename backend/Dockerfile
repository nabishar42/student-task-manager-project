FROM python:3.12-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/instance

# Run as a non-root user. Without this, the process (and anything that
# compromises it, e.g. via a future dependency vuln) runs as root inside
# the container, which is more than it ever needs.
RUN groupadd -r appuser && useradd -r -g appuser appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["gunicorn", "--preload", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "run:app"]
