# DARWIN Plugin: Biomaterials - Multi-stage Dockerfile
# Requires NVIDIA GPU for GNN inference

# Stage 1: Build gRPC protos
FROM python:3.11-slim as proto-builder

RUN pip install --no-cache-dir grpcio-tools==1.60.0

WORKDIR /build

# Copy proto files (shared from core)
COPY protos/ ./protos/

# Generate Python code
RUN mkdir -p app/protos && \
    python3 -m grpc_tools.protoc \
    -I./protos \
    --python_out=./app/protos \
    --grpc_python_out=./app/protos \
    --pyi_out=./app/protos \
    protos/kec/v1/kec.proto \
    protos/plugin/v1/plugin.proto

# Stage 2: Build dependencies
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04 as deps-builder

# Install Python
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY requirements.txt .

# Install to user directory
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 3: Runtime
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04

# Install Python and curl
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 darwin && \
    mkdir -p /app /data && \
    chown -R darwin:darwin /app /data

WORKDIR /app

# Copy dependencies
COPY --from=deps-builder /root/.local /home/darwin/.local

# Copy generated protos
COPY --from=proto-builder /build/app/protos ./app/protos/

# Copy application code
COPY app/ ./app/

# Set ownership
RUN chown -R darwin:darwin /app

# Switch to non-root
USER darwin

ENV PATH=/home/darwin/.local/bin:$PATH

# Expose ports
EXPOSE 8001 50052

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Start application
# Runs both HTTP (FastAPI) and gRPC servers
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "1"]

