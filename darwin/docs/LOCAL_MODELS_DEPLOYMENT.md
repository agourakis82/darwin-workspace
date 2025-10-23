# DARWIN Local Models Suite - Production Deployment Guide

## 🚀 Complete Deployment Guide for Local AI Models Infrastructure

Comprehensive production deployment instructions for the DARWIN Local Models Suite - 100% local, private, and free AI infrastructure.

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start (30 minutes)](#quick-start-30-minutes)
4. [Detailed Installation](#detailed-installation)
5. [Service Management](#service-management)
6. [Reverse Proxy & SSL](#reverse-proxy--ssl)
7. [Monitoring & Logging](#monitoring--logging)
8. [Backup & Recovery](#backup--recovery)
9. [Security Hardening](#security-hardening)
10. [Performance Tuning](#performance-tuning)
11. [Troubleshooting](#troubleshooting)
12. [Production Checklist](#production-checklist)

---

## Overview

### What You're Deploying

**7 Specialized AI Models** running 100% locally:
- 🧬 Biomaterials Expert (KEC metrics, tissue engineering)
- 🏥 Medical Expert (clinical diagnosis, treatment planning)
- 💊 Pharmacology Expert (precision dosing, drug interactions)
- 🌌 Quantum Expert (quantum mechanics, quantum biology)
- 🧠 Philosophy Expert (consciousness, ethics, epistemology)
- 📊 Mathematics Expert (proofs, spectral analysis, topology)
- 🔨 Code Generator (Python, algorithms, scientific computing)

**4 Access Methods**:
1. Web Chat Interface (beautiful UI at `/chat`)
2. REST API (8 specialized endpoints + orchestrator)
3. MCP Server (Claude Desktop integration)
4. AutoGen (multi-agent research team)

**Key Features**:
- ✅ 100% Local & Private (no cloud, no tracking)
- ✅ $0 Cost (vs $10-30/1M tokens for cloud)
- ✅ GPU Accelerated (2-3s response time)
- ✅ Production Ready (systemd, monitoring, backups)

---

## Prerequisites

### Hardware Requirements

**Minimum (Development)**:
- **CPU**: 8+ cores
- **RAM**: 32GB
- **GPU**: NVIDIA RTX 3090 (24GB VRAM)
- **Storage**: 100GB SSD
- **Network**: 100Mbps

**Recommended (Production)**:
- **CPU**: 16+ cores (AMD Ryzen 9 / Intel Core i9)
- **RAM**: 64GB DDR5
- **GPU**: NVIDIA RTX 4000 Ada (20GB VRAM) or RTX 6000 Ada (48GB VRAM)
- **Storage**: 500GB NVMe SSD
- **Network**: 1Gbps+

**High Load (50+ concurrent users)**:
- **GPUs**: 2x RTX 4090 (24GB each) or 4x RTX 4000 Ada
- **RAM**: 128GB
- **CPU**: AMD Threadripper / Intel Xeon

### Software Requirements

```bash
# OS: Ubuntu 22.04 LTS or later
lsb_release -a

# NVIDIA Driver 535+ and CUDA 12.1+
nvidia-smi  # Should show GPU info

# Python 3.11+
python3.11 --version

# Git
git --version
```

### Install Base Dependencies

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install build tools
sudo apt-get install -y \
    build-essential \
    python3.11 python3.11-venv python3-pip \
    git curl wget \
    nginx \
    nvidia-driver-535 nvidia-cuda-toolkit

# Verify CUDA
nvcc --version
```

---

## Quick Start (30 minutes)

### One-Command Deployment

```bash
# Download and run installer
curl -fsSL https://raw.githubusercontent.com/your-org/darwin/main/scripts/install_local_models.sh | bash
```

Or manual installation:

```bash
# 1. Install Ollama (3 min)
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &

# 2. Pull base models (10 min - downloads ~30GB)
ollama pull llama3.1:8b-instruct-q4_0
ollama pull qwen2.5-coder:7b

# 3. Clone repository (1 min)
cd /opt
sudo git clone <repo-url> kec-biomaterials-scaffolds
cd kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# 4. Setup Python environment (3 min)
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. Create specialized models (5 min)
cd /opt/kec-biomaterials-scaffolds/darwin/config/ollama-modelfiles
for f in *.modelfile; do
    ollama create ${f%.modelfile} -f "$f"
done

# 6. Configure environment (1 min)
cd /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
cp .env.example .env
# Edit .env if needed

# 7. Start API (1 min)
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8091

# 8. Verify (1 min)
curl http://localhost:8091/health
curl http://localhost:8091/api/v1/ai/models

# Access web chat: http://localhost:8091/chat
```

Total time: ~25 minutes

---

## Detailed Installation

### Step 1: Install Ollama

```bash
# Download and install
curl -fsSL https://ollama.com/install.sh | sh

# Verify installation
ollama --version

# Start Ollama service (temporary)
ollama serve
```

### Step 2: Pull Base Models

```bash
# In a new terminal, pull required models
ollama pull llama3.1:8b-instruct-q4_0  # ~4.7GB
ollama pull qwen2.5-coder:7b            # ~4.7GB

# Verify models
ollama list
```

### Step 3: Clone Repository

```bash
# Create installation directory
sudo mkdir -p /opt/kec-biomaterials-scaffolds
sudo chown -R $USER:$USER /opt/kec-biomaterials-scaffolds

# Clone repository
cd /opt
git clone https://github.com/your-org/kec-biomaterials-scaffolds.git
cd kec-biomaterials-scaffolds
```

### Step 4: Setup Python Environment

```bash
cd /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Create virtual environment
python3.11 -m venv venv

# Activate environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt

# Install optional dependencies (recommended)
pip install sentence-transformers  # For semantic routing
pip install psutil gputil          # For monitoring
```

### Step 5: Create Specialized Models

```bash
cd /opt/kec-biomaterials-scaffolds/darwin/config/ollama-modelfiles

# Create all 6 specialized models
ollama create darwin-biomaterials-local -f darwin-biomaterials-local.modelfile
ollama create darwin-medical-local -f darwin-medical-local.modelfile
ollama create darwin-pharmacology-local -f darwin-pharmacology-local.modelfile
ollama create darwin-quantum-local -f darwin-quantum-local.modelfile
ollama create darwin-philosophy-local -f darwin-philosophy-local.modelfile
ollama create darwin-mathematics-local -f darwin-mathematics-local.modelfile

# Verify all models created
ollama list
# Should show:
# - llama3.1:8b-instruct-q4_0
# - qwen2.5-coder:7b
# - darwin-biomaterials-local
# - darwin-medical-local
# - darwin-pharmacology-local
# - darwin-quantum-local
# - darwin-philosophy-local
# - darwin-mathematics-local
```

### Step 6: Configure Environment

```bash
cd /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Create .env file
cat > .env << 'EOF'
# API Configuration
API_HOST=0.0.0.0
API_PORT=8091
API_WORKERS=4
API_DEBUG=false

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT=120
OLLAMA_NUM_CTX=8192
OLLAMA_NUM_PREDICT=512
OLLAMA_TEMPERATURE=0.7
OLLAMA_TOP_P=0.9

# Semantic Memory (optional)
QDRANT_HOST=localhost
QDRANT_PORT=6333
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/darwin/api.log

# Security (set your own keys)
# API_KEYS=key1,key2,key3
# ALLOWED_ORIGINS=https://darwin.yourdomain.com
EOF

# Create log directory
sudo mkdir -p /var/log/darwin
sudo chown -R $USER:$USER /var/log/darwin
```

### Step 7: Test Installation

```bash
cd /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Activate virtual environment
source venv/bin/activate

# Run tests (optional but recommended)
pytest tests/ -v

# Start API manually (test mode)
uvicorn app.main:app --host 0.0.0.0 --port 8091 --reload
```

In another terminal:

```bash
# Test health endpoint
curl http://localhost:8091/health

# Test models list
curl http://localhost:8091/api/v1/ai/models

# Test biomaterials endpoint
curl -X POST http://localhost:8091/api/v1/ai/biomaterials \
  -H "Content-Type: application/json" \
  -d '{"query": "What are optimal KEC metrics for bone scaffolds?"}'

# Access web chat interface
xdg-open http://localhost:8091/chat  # Linux
open http://localhost:8091/chat       # macOS
```

---

## Service Management

### Create Systemd Services

#### Ollama Service

Create `/etc/systemd/system/ollama.service`:

```ini
[Unit]
Description=Ollama LLM Service
After=network.target

[Service]
Type=simple
User=ollama
Group=ollama
ExecStart=/usr/local/bin/ollama serve
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_MODELS=/var/lib/ollama/models"
Environment="CUDA_VISIBLE_DEVICES=0"
Environment="OLLAMA_NUM_PARALLEL=4"
Environment="OLLAMA_MAX_LOADED_MODELS=3"

# Restart policy
Restart=always
RestartSec=10
KillMode=mixed
TimeoutStopSec=30

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
```

#### DARWIN API Service

Create `/etc/systemd/system/darwin-api.service`:

```ini
[Unit]
Description=DARWIN AI API Service
After=network.target ollama.service
Requires=ollama.service

[Service]
Type=notify
User=darwin
Group=darwin
WorkingDirectory=/opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
Environment="PATH=/opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/venv/bin"
ExecStart=/opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/venv/bin/uvicorn \
    app.main:app \
    --host 0.0.0.0 \
    --port 8091 \
    --workers 4 \
    --log-level info \
    --access-log \
    --use-colors

# Restart policy
Restart=always
RestartSec=10
KillMode=mixed
TimeoutStopSec=30

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/logs
ReadWritePaths=/var/log/darwin

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
```

### Setup Service Users and Permissions

```bash
# Create service users
sudo useradd -r -s /bin/false ollama
sudo useradd -r -s /bin/false darwin

# Create directories
sudo mkdir -p /var/lib/ollama/models
sudo mkdir -p /var/log/darwin

# Set permissions
sudo chown -R ollama:ollama /var/lib/ollama
sudo chown -R darwin:darwin /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
sudo chown -R darwin:darwin /var/log/darwin

# Copy service files
sudo cp darwin/docs/systemd/ollama.service /etc/systemd/system/
sudo cp darwin/docs/systemd/darwin-api.service /etc/systemd/system/
```

### Enable and Start Services

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable services (start on boot)
sudo systemctl enable ollama.service
sudo systemctl enable darwin-api.service

# Start services
sudo systemctl start ollama.service
sudo systemctl start darwin-api.service

# Check status
sudo systemctl status ollama.service
sudo systemctl status darwin-api.service
```

### Service Management Commands

```bash
# View logs
sudo journalctl -u darwin-api.service -f
sudo journalctl -u ollama.service -f

# Restart services
sudo systemctl restart darwin-api.service
sudo systemctl restart ollama.service

# Stop services
sudo systemctl stop darwin-api.service
sudo systemctl stop ollama.service

# Check for errors
sudo journalctl -u darwin-api.service -n 50 --no-pager
```

---

## Reverse Proxy & SSL

### Nginx Configuration

Install Nginx:

```bash
sudo apt-get install nginx
```

Create `/etc/nginx/sites-available/darwin`:

```nginx
# Upstream for load balancing (optional: add more instances)
upstream darwin_api {
    least_conn;
    server 127.0.0.1:8091 weight=1 max_fails=3 fail_timeout=30s;
    keepalive 32;
}

# Rate limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=chat_limit:10m rate=30r/s;

# HTTP redirect to HTTPS
server {
    listen 80;
    listen [::]:80;
    server_name darwin.yourdomain.com;

    # ACME challenge for Let's Encrypt
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

# HTTPS server
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name darwin.yourdomain.com;

    # SSL certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/darwin.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/darwin.yourdomain.com/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logging
    access_log /var/log/nginx/darwin_access.log combined;
    error_log /var/log/nginx/darwin_error.log warn;

    # Client settings
    client_max_body_size 10M;
    client_body_timeout 300s;

    # API endpoints (rate limited)
    location /api/ {
        limit_req zone=api_limit burst=20 nodelay;

        proxy_pass http://darwin_api;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }

    # Chat interface
    location /chat {
        limit_req zone=chat_limit burst=50 nodelay;
        proxy_pass http://darwin_api;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
    }

    # Static files
    location /static/ {
        proxy_pass http://darwin_api;
        expires 7d;
        add_header Cache-Control "public, immutable";
    }

    # Root
    location / {
        proxy_pass http://darwin_api;
    }

    # Health check (no rate limit)
    location /health {
        proxy_pass http://darwin_api;
        access_log off;
    }
}
```

Enable site:

```bash
# Test configuration
sudo nginx -t

# Enable site
sudo ln -s /etc/nginx/sites-available/darwin /etc/nginx/sites-enabled/

# Reload Nginx
sudo systemctl reload nginx
```

### SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d darwin.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run

# Certificate auto-renews via systemd timer
sudo systemctl status certbot.timer
```

### Alternative: Cloudflare Tunnel

For local access without public IP:

```bash
# Install cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Authenticate
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create darwin

# Configure
cat > ~/.cloudflared/config.yml << EOF
tunnel: darwin
credentials-file: /home/$USER/.cloudflared/<tunnel-id>.json

ingress:
  - hostname: darwin.yourdomain.com
    service: http://localhost:8091
  - service: http_status:404
EOF

# Install as service
sudo cloudflared service install
sudo systemctl start cloudflared
sudo systemctl enable cloudflared
```

---

## Monitoring & Logging

### Health Monitoring Script

Create `/opt/darwin/monitor.sh`:

```bash
#!/bin/bash

API_URL="http://localhost:8091/health"
LOG_FILE="/var/log/darwin/monitor.log"

check_health() {
    response=$(curl -s -o /dev/null -w "%{http_code}" $API_URL)

    if [ "$response" != "200" ]; then
        echo "$(date): Health check failed (HTTP $response)" >> $LOG_FILE
        sudo systemctl restart darwin-api.service
        echo "$(date): Service restarted" >> $LOG_FILE
    else
        echo "$(date): Health check passed" >> $LOG_FILE
    fi
}

check_health
```

Schedule monitoring:

```bash
# Make executable
chmod +x /opt/darwin/monitor.sh

# Add to crontab (every 5 minutes)
crontab -e

# Add:
*/5 * * * * /opt/darwin/monitor.sh
```

### GPU Monitoring

```bash
# Watch GPU usage
watch -n 1 nvidia-smi

# Log GPU stats
while true; do
    nvidia-smi --query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,memory.total,temperature.gpu \
        --format=csv,noheader >> /var/log/darwin/gpu.log
    sleep 60
done &
```

### Application Logs

```bash
# View API logs
tail -f /var/log/darwin/api.log

# View systemd logs
sudo journalctl -u darwin-api.service -f

# View Nginx logs
sudo tail -f /var/log/nginx/darwin_access.log
sudo tail -f /var/log/nginx/darwin_error.log
```

---

## Backup & Recovery

### Backup Script

Create `/opt/darwin/backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/backups/darwin"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup Ollama models
echo "Backing up Ollama models..."
tar -czf $BACKUP_DIR/models_$TIMESTAMP.tar.gz \
    /var/lib/ollama/models

# Backup configuration
echo "Backing up configuration..."
tar -czf $BACKUP_DIR/config_$TIMESTAMP.tar.gz \
    /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/.env \
    /opt/kec-biomaterials-scaffolds/darwin/config

# Backup Qdrant data (if using semantic memory)
if [ -d "/var/lib/qdrant" ]; then
    echo "Backing up Qdrant..."
    tar -czf $BACKUP_DIR/qdrant_$TIMESTAMP.tar.gz /var/lib/qdrant
fi

# Remove old backups (>30 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $TIMESTAMP"
```

Schedule daily backups:

```bash
# Make executable
chmod +x /opt/darwin/backup.sh

# Add to root crontab
sudo crontab -e

# Add (daily at 2 AM):
0 2 * * * /opt/darwin/backup.sh
```

### Restore Procedure

```bash
# Stop services
sudo systemctl stop darwin-api.service
sudo systemctl stop ollama.service

# Restore models
tar -xzf /backups/darwin/models_YYYYMMDD_HHMMSS.tar.gz -C /

# Restore configuration
tar -xzf /backups/darwin/config_YYYYMMDD_HHMMSS.tar.gz -C /

# Start services
sudo systemctl start ollama.service
sudo systemctl start darwin-api.service

# Verify
curl http://localhost:8091/health
```

---

## Security Hardening

### Firewall (UFW)

```bash
# Enable firewall
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable
sudo ufw enable

# Check status
sudo ufw status verbose
```

### Fail2Ban (Brute Force Protection)

```bash
# Install
sudo apt-get install fail2ban

# Configure for Nginx
sudo cat > /etc/fail2ban/jail.local << EOF
[nginx-limit-req]
enabled = true
filter = nginx-limit-req
action = iptables-multiport[name=ReqLimit, port="http,https", protocol=tcp]
logpath = /var/log/nginx/darwin_error.log
findtime = 600
bantime = 7200
maxretry = 10
EOF

# Restart
sudo systemctl restart fail2ban

# Check status
sudo fail2ban-client status
```

### API Key Authentication (Optional)

Edit `.env`:

```bash
# Add API keys (comma-separated)
API_KEYS=darwin_key_abc123,darwin_key_def456,darwin_key_ghi789
```

Use in requests:

```bash
curl -X POST http://localhost:8091/api/v1/ai/biomaterials \
  -H "Authorization: Bearer darwin_key_abc123" \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'
```

---

## Performance Tuning

### Ollama Optimization

```bash
# Edit /etc/systemd/system/ollama.service

# Increase parallel requests
Environment="OLLAMA_NUM_PARALLEL=4"

# Keep more models in VRAM
Environment="OLLAMA_MAX_LOADED_MODELS=3"

# Use specific GPU
Environment="CUDA_VISIBLE_DEVICES=0"

# Reload and restart
sudo systemctl daemon-reload
sudo systemctl restart ollama.service
```

### API Worker Scaling

```bash
# Edit /etc/systemd/system/darwin-api.service

# Increase workers (CPU cores)
ExecStart=/opt/.../venv/bin/uvicorn \
    app.main:app \
    --workers 8 \    # Increase from 4
    ...

# Reload and restart
sudo systemctl daemon-reload
sudo systemctl restart darwin-api.service
```

### Model Pre-warming

Create `/opt/darwin/warmup.sh`:

```bash
#!/bin/bash

# Pre-load all models into VRAM
models=("biomaterials" "medical" "pharmacology" "quantum" "philosophy" "mathematics" "code")

for model in "${models[@]}"; do
    echo "Warming up $model..."
    curl -s -X POST http://localhost:8091/api/v1/ai/$model \
      -H "Content-Type: application/json" \
      -d '{"query": "warmup"}' > /dev/null
done

echo "All models warmed up"
```

Run on startup:

```bash
# Add to /etc/systemd/system/darwin-api.service

[Service]
ExecStartPost=/bin/sleep 10
ExecStartPost=/opt/darwin/warmup.sh
```

---

## Troubleshooting

### Issue: Models Not Loading

```bash
# Check Ollama status
sudo systemctl status ollama.service

# Check available models
ollama list

# Re-create models
cd /opt/kec-biomaterials-scaffolds/darwin/config/ollama-modelfiles
for f in *.modelfile; do
    ollama create ${f%.modelfile} -f "$f"
done

# Check logs
sudo journalctl -u ollama.service -n 50
```

### Issue: High Memory Usage

```bash
# Check memory
free -h
nvidia-smi

# Reduce concurrent models
sudo nano /etc/systemd/system/ollama.service
# Change: Environment="OLLAMA_MAX_LOADED_MODELS=2"

# Restart
sudo systemctl daemon-reload
sudo systemctl restart ollama.service
```

### Issue: Slow Responses

```bash
# Check GPU usage
nvidia-smi

# First request is slow (model loading) - this is normal
# Subsequent requests should be fast

# Pre-warm models
/opt/darwin/warmup.sh

# Check if model is in VRAM
ollama ps
```

### Issue: API Not Starting

```bash
# Check service status
sudo systemctl status darwin-api.service

# View detailed logs
sudo journalctl -u darwin-api.service -n 100 --no-pager

# Check permissions
ls -la /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Fix permissions
sudo chown -R darwin:darwin /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Test manually
cd /opt/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8091
```

### Issue: SSL Certificate Errors

```bash
# Check certificate status
sudo certbot certificates

# Renew certificate
sudo certbot renew

# Test Nginx config
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

---

## Production Checklist

### Pre-Deployment

- [ ] GPU drivers installed (nvidia-smi works)
- [ ] CUDA 12.1+ installed
- [ ] Python 3.11+ installed
- [ ] Ollama installed and running
- [ ] Base models pulled (llama3.1, qwen2.5-coder)
- [ ] Repository cloned
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] .env configured
- [ ] Tests passing

### Deployment

- [ ] All 6 specialized models created
- [ ] Models verified (ollama list shows all 8)
- [ ] Systemd services created
- [ ] Service users created
- [ ] Permissions set correctly
- [ ] Services enabled and started
- [ ] Health check passing
- [ ] Web chat accessible

### Post-Deployment

- [ ] Nginx installed and configured (if using)
- [ ] SSL certificate obtained (if public)
- [ ] Firewall configured
- [ ] Monitoring scripts installed
- [ ] Health checks scheduled
- [ ] Backup script scheduled
- [ ] Logs rotation configured
- [ ] Performance tested
- [ ] Documentation updated

### Production Access

- [ ] Web Chat: http://localhost:8091/chat (or https://darwin.yourdomain.com/chat)
- [ ] API Docs: http://localhost:8091/docs
- [ ] Health Check: http://localhost:8091/health
- [ ] All 8 endpoints tested
- [ ] Benchmark tests run (optional)

---

## Quick Reference

### Service Management

```bash
# Start services
sudo systemctl start ollama darwin-api

# Stop services
sudo systemctl stop darwin-api ollama

# Restart services
sudo systemctl restart darwin-api ollama

# View logs
sudo journalctl -u darwin-api -f
```

### Health Checks

```bash
# API health
curl http://localhost:8091/health

# Models list
curl http://localhost:8091/api/v1/ai/models

# Test endpoint
curl -X POST http://localhost:8091/api/v1/ai/biomaterials \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'

# GPU status
nvidia-smi
```

### Maintenance

```bash
# Backup
/opt/darwin/backup.sh

# Monitor
/opt/darwin/monitor.sh

# View logs
tail -f /var/log/darwin/api.log

# Check disk space
df -h

# Check GPU memory
nvidia-smi
```

---

## Support & Resources

### Documentation

- **Master Guide**: DARWIN_LOCAL_MODELS_SUITE.md
- **Web Chat Guide**: WEB_CHAT_GUIDE.md
- **API Guide**: AI_MODELS_API_GUIDE.md
- **Benchmark Guide**: BENCHMARK_SUITE_GUIDE.md
- **AutoGen Guide**: AUTOGEN_LOCAL_INTEGRATION.md

### Troubleshooting

If issues persist:

1. Check system logs: `sudo journalctl -xe`
2. Check GPU status: `nvidia-smi`
3. Verify models: `ollama list`
4. Test manually: `uvicorn app.main:app`
5. Check permissions: `ls -la /opt/...`

### Performance Benchmarks

Expected performance (RTX 4000 Ada, 20GB VRAM):

| Metric | Value |
|--------|-------|
| First request | ~10s (model loading) |
| Subsequent requests | ~2-3s |
| Tokens/second | ~50 |
| Memory per model | ~4.7GB |
| Concurrent users | 10-20 |

---

## 🎉 Deployment Complete!

Your DARWIN Local Models Suite is now production-ready!

**Access your system:**
- Web Chat: http://localhost:8091/chat
- API Docs: http://localhost:8091/docs
- Health: http://localhost:8091/health

**Cost**: $0 (100% local)
**Privacy**: 100% (no cloud, no tracking)
**Performance**: ~2-3s response time

Enjoy your private, local AI infrastructure! 🚀
