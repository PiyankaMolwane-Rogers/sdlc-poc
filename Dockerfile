# Use Python Alpine for secure base image
FROM python:3.11-alpine3.20

# Create non-root user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Set working directory
WORKDIR /home/appuser

# Install system dependencies
USER root
RUN apk update && apk upgrade && \
    apk add --no-cache \
    gcc \
    musl-dev \
    libffi-dev \
    openssl-dev \
    bash \
    tesseract-ocr \
    tesseract-ocr-data-eng \
    tesseract-ocr-data-fra \
    jpeg-dev \
    zlib-dev && \
    rm -rf /var/cache/apk/*

# Copy requirements first for better caching
COPY --chown=appuser:appgroup requirements.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY --chown=appuser:appgroup . .

# Change ownership
RUN chown -R appuser:appgroup /home/appuser

# Switch to non-root user
USER appuser

EXPOSE 5005

CMD ["python", "server.py"]