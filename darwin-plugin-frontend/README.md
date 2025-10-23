# DARWIN Plugin: Frontend

> Web UI for DARWIN 2.0 - Dashboards, Visualization, and Management

## Features

### Dashboards

- **System Overview**: Health, resources, metrics
- **KEC Visualization**: 3D scaffold rendering + metrics
- **Training Monitor**: Live training progress
- **Model Management**: Add/remove/configure models
- **Corpus Library**: Browse and search ingested papers
- **Memory Browser**: Search semantic memory

### Components

- **React 18** with TypeScript
- **TailwindCSS** for styling
- **Recharts** for data visualization
- **Axios** for API calls
- **React Router** for navigation

## Architecture

```
┌────────────────────────────────────┐
│  Browser (User)                    │
└────────────────────────────────────┘
             ↓
┌────────────────────────────────────┐
│  Nginx (Port 80)                   │
│  ├─ /static → React bundle         │
│  └─ /api → Proxy to Core           │
└────────────────────────────────────┘
             ↓
┌────────────────────────────────────┐
│  Darwin Core (REST + gRPC)         │
└────────────────────────────────────┘
```

## Development

### Install

```bash
cd frontend
npm install
```

### Run Dev Server

```bash
npm start
# Open http://localhost:3000
```

### Build Production

```bash
npm run build
# Creates optimized bundle in build/
```

## Deploy

### Build Image

```bash
docker build -t darwin-plugin-frontend:2.0.0 .
```

### Deploy to K8s

```bash
kubectl apply -f k8s/deployment.yaml
```

### Access

```bash
# Get LoadBalancer IP
kubectl get svc darwin-plugin-frontend -n darwin

# Or port-forward
kubectl port-forward -n darwin svc/darwin-plugin-frontend 8002:80
# http://localhost:8002
```

## Pages

1. **Dashboard** (`/`) - System overview
2. **Memory** (`/memory`) - Browse and search
3. **Models** (`/models`) - Manage AI models
4. **Training** (`/training`) - Monitor auto-training
5. **Corpus** (`/corpus`) - Ingest papers
6. **KEC** (`/kec`) - Visualize scaffold analysis
7. **Settings** (`/settings`) - System configuration

## API Proxy

Frontend proxies to Core:
- `GET /api/v1/health` → `http://darwin-core:8090/api/v1/health`
- `POST /api/v1/memory/save` → Core
- etc.

## Resources

- CPU: 0.25-0.5 cores
- RAM: 512MB-1GB
- No GPU

## Note

Frontend is **optional** - DARWIN 2.0 works 100% via Claude/Custom GPT.

Use frontend for:
- Visual dashboards
- Bulk operations
- System administration
- KEC 3D visualization

Most users will prefer **conversational interface** (Claude/GPT).

