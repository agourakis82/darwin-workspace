# DARWIN 2.0 - Guia de Desenvolvimento de Plugins

**Versão**: 2.0.0  
**Última Atualização**: 14 de Outubro de 2025

---

## Introdução

Este guia ensina como criar um novo plugin para DARWIN 2.0 seguindo a arquitetura modular.

---

## Estrutura de um Plugin

```
darwin-plugin-{name}/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app + gRPC lifecycle
│   ├── grpc_service.py      # gRPC servicer implementation
│   ├── routers/             # REST endpoints (opcional)
│   ├── services/            # Business logic
│   └── models/              # Pydantic models
├── protos/                  # Proto files (copied from core)
│   ├── plugin/v1/
│   └── {custom}/v1/         # Plugin-specific protos (opcional)
├── k8s/
│   └── deployment.yaml      # Kubernetes manifest
├── Dockerfile               # Container image
├── requirements.txt         # Dependencies
└── README.md               # Documentation
```

---

## Passo 1: Criar Estrutura

```bash
# Criar diretórios
mkdir -p darwin-plugin-myservice/app/{routers,services,models}
mkdir -p darwin-plugin-myservice/protos
mkdir -p darwin-plugin-myservice/k8s

cd darwin-plugin-myservice

# Copiar protos do core
cp -r ../darwin-core/protos/* ./protos/
```

---

## Passo 2: Implementar gRPC Service

### Criar `app/grpc_service.py`

```python
import grpc
from grpc import aio
import logging
from typing import Optional

# Import generated protos
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "protos"))

from plugin.v1 import plugin_pb2, plugin_pb2_grpc

logger = logging.getLogger("darwin.plugin.myservice")


class MyServicePluginServicer(plugin_pb2_grpc.PluginServiceServicer):
    """gRPC servicer for your plugin"""
    
    async def GetMetadata(self, request, context):
        """Return plugin metadata"""
        return plugin_pb2.PluginMetadata(
            name="myservice",
            version="1.0.0",
            gpu_required=False,  # Set True if needs GPU
            gpu_memory_mb=0,
            capabilities=["feature1", "feature2"],
            proto_version="darwin.plugin.v1",
            requirements={
                "python": "3.11",
                "ram_gb": "4"
            }
        )
    
    async def HealthCheck(self, request, context):
        """Health check"""
        # TODO: Check your services
        healthy = True
        
        return plugin_pb2.HealthResponse(
            healthy=healthy,
            status="healthy" if healthy else "unhealthy",
            details={"service": "operational"}
        )
    
    async def Execute(self, request, context):
        """Execute plugin operation"""
        operation = request.operation
        
        try:
            if operation == "my_operation":
                # TODO: Implement your logic
                result = {"success": True, "data": "processed"}
                
                # Serialize result
                import json
                from google.protobuf import any_pb2
                any_result = any_pb2.Any()
                any_result.value = json.dumps(result).encode('utf-8')
                
                return plugin_pb2.ExecuteResponse(
                    success=True,
                    result=any_result,
                    metrics={"processing_time_ms": "42"}
                )
            else:
                return plugin_pb2.ExecuteResponse(
                    success=False,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"Execute error: {e}")
            return plugin_pb2.ExecuteResponse(
                success=False,
                error=str(e)
            )


# Global server
_grpc_server: Optional[aio.Server] = None


async def start_grpc_server(port: int = 50053) -> aio.Server:
    """Start gRPC server"""
    global _grpc_server
    
    server = aio.server(
        options=[
            ('grpc.max_receive_message_length', 64 * 1024 * 1024),
            ('grpc.max_send_message_length', 64 * 1024 * 1024),
        ]
    )
    
    plugin_pb2_grpc.add_PluginServiceServicer_to_server(
        MyServicePluginServicer(), server
    )
    
    server.add_insecure_port(f'[::]:{port}')
    await server.start()
    
    _grpc_server = server
    logger.info(f"🚀 gRPC server started on port {port}")
    
    return server


async def stop_grpc_server():
    """Stop gRPC server"""
    global _grpc_server
    if _grpc_server:
        await _grpc_server.stop(grace=5.0)
```

---

## Passo 3: Criar FastAPI App

### Criar `app/main.py`

```python
import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI

from .grpc_service import start_grpc_server, stop_grpc_server

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("darwin.plugin.myservice")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    logger.info("🚀 Starting MyService plugin")
    
    app.state.start_time = datetime.now(timezone.utc)
    
    # Start gRPC server
    grpc_server = await start_grpc_server(port=50053)
    app.state.grpc_server = grpc_server
    
    yield
    
    # Shutdown
    await stop_grpc_server()
    logger.info("✅ MyService plugin shutdown")


app = FastAPI(
    title="DARWIN MyService Plugin",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "plugin": "myservice",
        "version": "1.0.0",
        "uptime": (datetime.now(timezone.utc) - app.state.start_time).total_seconds()
    }


@app.get("/metadata")
async def metadata():
    """Plugin metadata"""
    return {
        "name": "myservice",
        "version": "1.0.0",
        "gpu_required": False,
        "capabilities": ["feature1", "feature2"]
    }
```

---

## Passo 4: Dockerfile

```dockerfile
FROM python:3.11-slim as proto-builder

RUN pip install --no-cache-dir grpcio-tools==1.60.0

WORKDIR /build
COPY protos/ ./protos/

RUN mkdir -p app/protos && \
    python3 -m grpc_tools.protoc \
    -I./protos \
    --python_out=./app/protos \
    --grpc_python_out=./app/protos \
    protos/plugin/v1/plugin.proto

FROM python:3.11-slim

RUN useradd -m -u 1000 darwin

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --from=proto-builder /build/app/protos ./app/protos/
COPY app/ ./app/

USER darwin

EXPOSE 8001 50053

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

---

## Passo 5: Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-plugin-myservice
  namespace: darwin
spec:
  replicas: 1
  selector:
    matchLabels:
      app: darwin-plugin-myservice
  template:
    metadata:
      labels:
        app: darwin-plugin-myservice
    spec:
      containers:
      - name: myservice
        image: darwin-plugin-myservice:1.0.0
        ports:
        - containerPort: 8001  # HTTP
        - containerPort: 50053  # gRPC
        
        resources:
          requests:
            memory: "4Gi"
            cpu: "2000m"
          limits:
            memory: "8Gi"
            cpu: "4000m"
        
        # Se precisar de GPU, adicionar:
        # nvidia.com/gpu: "1"
        
        livenessProbe:
          httpGet:
            path: /health
            port: 8001
          initialDelaySeconds: 30
          periodSeconds: 30

---
apiVersion: v1
kind: Service
metadata:
  name: darwin-plugin-myservice
  namespace: darwin
spec:
  selector:
    app: darwin-plugin-myservice
  ports:
  - name: http
    port: 8001
  - name: grpc
    port: 50053
```

---

## Passo 6: Registrar no Core

### Adicionar ao Core

```python
# darwin-core/app/main.py (ou config file)

PLUGIN_REGISTRY = {
    "myservice": {
        "host": "darwin-plugin-myservice",
        "port": 50053,
        "enabled": True
    }
}

# Durante startup
plugin_client = get_plugin_client()
await plugin_client.connect_to_plugin(
    "myservice",
    "darwin-plugin-myservice",
    50053
)
```

---

## Passo 7: Testar

```bash
# Build
docker build -t darwin-plugin-myservice:1.0.0 .

# Deploy
kubectl apply -f k8s/deployment.yaml

# Test gRPC
kubectl port-forward -n darwin svc/darwin-plugin-myservice 50053:50053

grpcurl -plaintext localhost:50053 darwin.plugin.v1.PluginService/GetMetadata
```

---

## Best Practices

### 1. Sempre Implementar

- ✅ HealthCheck
- ✅ GetMetadata
- ✅ Logging estruturado
- ✅ Resource limits
- ✅ Probes (liveness, readiness)

### 2. GPU Plugins

```yaml
resources:
  requests:
    nvidia.com/gpu: "1"
  limits:
    nvidia.com/gpu: "1"

nodeSelector:
  nvidia.com/gpu: "true"
```

### 3. Versionamento

- Sempre versione protos: `darwin.{plugin}.v1`
- Use semantic versioning: `1.0.0`, `1.1.0`, `2.0.0`
- Mantenha backward compatibility

### 4. Observability

- Adicione OpenTelemetry
- Log contexto importante
- Exponha métricas `/metrics`

---

## Troubleshooting

### Proto não compila

```bash
# Verificar syntax
protoc --lint ./protos/my.proto

# Gerar com debug
python3 -m grpc_tools.protoc -I./protos --python_out=./app/protos --grpc_python_out=./app/protos protos/my.proto -v
```

### gRPC connection refused

```bash
# Verificar se servidor está rodando
kubectl logs -n darwin darwin-plugin-myservice-xxx

# Testar porta
telnet localhost 50053
```

### GPU não alocada

```bash
# Verificar NVIDIA device plugin
kubectl logs -n kube-system -l name=nvidia-device-plugin-ds

# Verificar node
kubectl describe node | grep -A 10 "Allocatable"
```

---

## Exemplos Completos

1. **Biomaterials**: Ver `darwin-plugin-biomaterials/`
2. **Chemistry** (futuro): Similar ao Biomaterials
3. **HuggingFace** (futuro): Foco em vLLM inference

---

## Conclusão

Com este guia, você pode criar qualquer plugin para DARWIN 2.0!

**Próximos plugins planejados**:
1. Chemistry (PBPK, drug discovery)
2. HuggingFace (AI models)
3. Psychiatry (clinical assessments)
4. Discovery (hypothesis generation)

Cada um independente, deployável separadamente, comunicando via gRPC! 🚀

