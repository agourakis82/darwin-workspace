# DARWIN Core 2.0

> Modular AI Research Brain - Core Services

## Quick Start

```bash
# Deploy to Kubernetes
./deploy.sh

# Test locally
kubectl port-forward -n darwin svc/darwin-core 8090:8090
curl http://localhost:8090/api/v1/health
```

## Architecture

```
┌─────────────────────────────────────────┐
│  HTTP/3 Gateway (Envoy + QUIC)          │
├─────────────────────────────────────────┤
│  DARWIN Core (FastAPI + gRPC)           │
│  ├─ Semantic Memory + RAG++             │
│  ├─ Continuous Learning                 │
│  ├─ Multi-AI Debate                     │
│  └─ AI Agentic Layer                    │
├─────────────────────────────────────────┤
│  Apache Pulsar (Event Bus)              │
├─────────────────────────────────────────┤
│  Plugins (gRPC Services)                │
│  └─ Biomaterials (KEC 2.0 + GNN)        │
└─────────────────────────────────────────┘
```

## Components

### Core Services

- **FastAPI** (HTTP/2): REST API for external clients
- **gRPC Server** (port 50051): Internal plugin communication
- **Semantic Memory**: ChromaDB vector database
- **Continuous Learning**: ML/RL automatic training
- **Pulsar Client**: Event-driven architecture
- **AI Agentic**: Self-healing and predictive scaling

### External Integrations

- **MCP Server**: Claude Desktop integration
- **Custom GPT**: ChatGPT Actions
- **Multi-AI**: GPT-4, Claude, o3, Ollama orchestration

## Development

### Build Core

```bash
docker build -t darwin-core:2.0.0 -f Dockerfile .
```

### Run Locally (without K8s)

```bash
# Start Pulsar
docker run -d -p 6650:6650 -p 8080:8080 apachepulsar/pulsar:3.1.2 bin/pulsar standalone

# Start ChromaDB
docker run -d -p 8000:8000 chromadb/chroma:0.4.22

# Install dependencies
pip install -r requirements-core.txt

# Generate protos
python3 -m grpc_tools.protoc -I./protos --python_out=./app/protos --grpc_python_out=./app/protos protos/kec/v1/kec.proto protos/plugin/v1/plugin.proto protos/events/v1/events.proto

# Run
cd app && uvicorn main:app --host 0.0.0.0 --port 8090
```

## Testing

### gRPC Communication

```bash
# Test plugin communication
python3 test_grpc.py
```

### REST API

```bash
# Health
curl http://localhost:8090/api/v1/health

# Save memory
curl -X POST http://localhost:8090/api/v1/memory/save \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","content":"Hello DARWIN 2.0","domain":"research"}'
```

## Monitoring

- **Grafana**: http://localhost:3000 (admin/darwin2025)
- **Jaeger**: http://localhost:16686
- **Prometheus**: http://localhost:9090

## Documentation

- [Modular Architecture](../docs/DARWIN_MODULAR_ARCHITECTURE_2025.md)
- [Continuous Learning](../docs/CONTINUOUS_LEARNING_GUIDE.md)
- [K8s Deployment](../docs/K8S_DEPLOYMENT_GUIDE.md) (to be created)
- [Plugin Development](../docs/PLUGIN_DEVELOPMENT_GUIDE.md) (to be created)

## Resources

- CPU: 2-4 cores
- RAM: 8-16 GB
- No GPU (plugins use GPU)

## License

MIT

