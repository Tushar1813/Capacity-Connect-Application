# Multi-stage / clean Python slim build for Capacity Connect
FROM python:3.11-slim

# Set environment flags: prevent .pyc generation & ensure realtime stdout/stderr streaming
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Set working directory
WORKDIR /app

# Install system runtime libraries for cryptography, MySQL, and health checks
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    netcat-traditional \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application codebase
COPY . /app/

# Run static asset aggregation for WhiteNoise
RUN python manage.py collectstatic --noinput || true

# Expose web application port
EXPOSE 8000

# Default entrypoint: Gunicorn WSGI HTTP server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "capacity_connect.wsgi:application"]
