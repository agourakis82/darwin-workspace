# DARWIN Plugin: Frontend - Multi-stage Build

# Stage 1: Build React app
FROM node:18-alpine as builder

WORKDIR /build

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy frontend source
COPY frontend/ ./

# Build production bundle
RUN npm run build

# Stage 2: Python backend + static files
FROM python:3.11-slim

# Install nginx for serving static files
RUN apt-get update && apt-get install -y nginx && rm -rf /var/lib/apt/lists/*

# Create user
RUN useradd -m -u 1000 darwin

WORKDIR /app

# Copy Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Python app
COPY app/ ./app/

# Copy built frontend from builder
COPY --from=builder /build/build ./frontend/build

# Copy nginx config
COPY nginx/nginx.conf /etc/nginx/nginx.conf

# Set ownership
RUN chown -R darwin:darwin /app

USER darwin

EXPOSE 8002

# Start both nginx and FastAPI
CMD ["sh", "-c", "nginx && uvicorn app.main:app --host 0.0.0.0 --port 8002"]

