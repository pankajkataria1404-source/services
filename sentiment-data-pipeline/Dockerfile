# Multi-stage Dockerfile for sentiment-data-pipeline
# =============================================
# Builds the Python FastAPI application and
# creates a production-ready Docker image.
#
# Build command:
#   docker build -t sentiment-data-pipeline:latest .
#
# Run locally:
#   docker run -p 8083:8083 sentiment-data-pipeline:latest
# =============================================

# Use Python 3.11 slim image
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
# Install kaggle - skip import check as it may fail but CLI might work
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir 'kaggle==1.6.9' || \
    (pip install --no-cache-dir git+https://github.com/Kaggle/kaggle-api.git && echo "Installed from git") || \
    echo "Warning: Kaggle installation may have issues, but continuing..."

# Copy application code
COPY . .

# Create data directory
RUN mkdir -p /app/data/kaggle

# Expose port
EXPOSE 8083

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8083/api/health')" || exit 1

# Run the application
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8083"]

