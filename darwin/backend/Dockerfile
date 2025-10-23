# ==============================================================================
# DARWIN Core API - Production Dockerfile
# ==============================================================================
# Multi-stage build for optimal size and security
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY kec_unified_api/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

LABEL org.opencontainers.image.title="DARWIN Core API"
LABEL org.opencontainers.image.description="DARWIN Meta-Research Brain - Core API Server"
LABEL org.opencontainers.image.authors="Dr. Demetrios Chiuratto Agourakis"
LABEL org.opencontainers.image.version="2.0.0-alpha"
LABEL org.opencontainers.image.license="MIT"

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy Python packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application code
COPY kec_unified_api/app ./app
COPY kec_unified_api/main.py .

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash darwin && \
    chown -R darwin:darwin /app

# Switch to non-root user
USER darwin

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Start server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
