FROM python:3.11-slim

# Create non-root user for AKS compatibility
RUN groupadd -r appuser && useradd -r -g appuser -u 1001 appuser

# Set working directory
WORKDIR /app

# Install system dependencies and SSL certificates
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    build-essential \
    libffi-dev \
    libssl-dev \
    tesseract-ocr \
    tesseract-ocr-eng \
    libjpeg-dev \
    zlib1g-dev \
    poppler-utils \
    ca-certificates \
    curl \
    wget && \
    update-ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements and local packages
COPY requirements.txt .
COPY en_core_web_sm-3.7.1/ ./en_core_web_sm-3.7.1/

# Install dependencies with SSL fix and local packages
RUN pip install --no-cache-dir --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --upgrade pip && \
    pip install --no-cache-dir --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt && \
    pip install --no-cache-dir ./en_core_web_sm-3.7.1

# Copy application code
COPY . .

# Create necessary directories with proper permissions
RUN mkdir -p /app/logs /app/cache /app/smart_cache /app/model_temp /app/ssl \
    /app/src/assets/config /var/cache/nginx /var/log/nginx && \
    chown -R appuser:appuser /app /var/cache/nginx /var/log/nginx && \
    chmod -R 755 /app && \
    chmod -R 777 /app/logs /app/cache /app/smart_cache /app/model_temp /app/src/assets/config

# Set SSL environment variables
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_DIR=/etc/ssl/certs
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV CURL_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt

# Switch to non-root user
USER appuser

EXPOSE 5005

CMD ["python", "server.py"]