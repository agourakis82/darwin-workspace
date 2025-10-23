# 🖥️ Storage Strategy Implementation - Dell Precision 5860

## Quick Setup Guide

### 1️⃣ Windows Setup (Run as Administrator)
```powershell
# In PowerShell as Administrator
.\setup-storage-windows.ps1
```
This will:
- ✅ Format HDDs as E: (ML-Data) and F: (Backup)
- ✅ Create folder structure
- ✅ Configure Docker Desktop for SSD storage
- ✅ Setup WSL2 for 48GB RAM allocation
- ✅ Schedule daily backups

### 2️⃣ WSL2 Migration
```bash
# In WSL2
chmod +x migrate-storage.sh
./migrate-storage.sh
```
This will:
- ✅ Create Linux folder structure
- ✅ Backup current Docker volumes
- ✅ Generate optimized docker-compose.yml
- ✅ Setup monitoring scripts

### 3️⃣ Start Optimized Darwin
```bash
# Stop current containers
docker compose down

# Start with optimized configuration
docker compose -f docker-compose.optimized.yml up -d
```

### 4️⃣ Monitor Performance
```bash
# Real-time monitoring
watch -n 1 ./monitor-darwin.sh

# GPU monitoring
watch -n 1 nvidia-smi
```

## 🚀 Performance Benefits

### RTX 4000 ADA Optimization:
- **JAX**: 80% VRAM allocation (16GB for AI)
- **Docker**: GPU runtime for all AI containers
- **CUDA**: Version 12.0 optimized

### Storage Optimization:
- **SSD D: (1TB)**: Hot data (models, cache, active datasets)
- **HDD E: (8TB)**: Cold storage (archived datasets, backups)
- **HDD F: (8TB)**: Mirror/backup for redundancy

### RAM Optimization:
- **WSL2**: 48GB allocated (75% of 64GB)
- **Swap**: 16GB on SSD for overflow
- **Cache**: Redis/PostgreSQL on SSD

## 📊 Expected Performance

| Component | Before | After | Improvement |
|-----------|--------|-------|-------------|
| Model Loading | 30s | 5s | 6x faster |
| Dataset Access | Slow HDD | Fast SSD | 10x faster |
| Docker Builds | C: drive | D: SSD | 3x faster |
| Backup Time | Manual | Automated | Continuous |
| GPU Utilization | Basic | Optimized | 80% VRAM |

## 🔍 Monitoring Commands

```bash
# Storage usage
df -h /mnt/d /mnt/e /mnt/f

# GPU usage
nvidia-smi

# Docker stats
docker stats

# Model sizes
du -sh /mnt/d/models/*

# Active experiments
ls -la /mnt/d/active-datasets/kec-2.0/
```

## 💾 Backup Strategy

### Automated Daily (3 AM):
- Models: `D:\models` → `E:\backups\models`
- Cache: `D:\cache` → `E:\backups\cache`
- Mirror: `E:\datasets` → `F:\mirror\datasets`

### Manual Backup:
```bash
./backup-darwin.sh
```

## 🎯 KEC 2.0 Pipeline Integration

### Research Data Flow:
```
Raw Data (E:) → Processing (D:) → Results (E:) → Archive (F:)
```

### Model Development:
```
Training (D: + GPU) → Validation (D:) → Production (E:) → Archive (F:)
```

### Jupyter Workflows:
```
Notebooks (D:) → Datasets (E: readonly) → Models (D:) → Results (E:)
```

Sua workstation está pronta para máxima performance no Darwin e KEC 2.0! 🚀