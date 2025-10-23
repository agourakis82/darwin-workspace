# HuggingFace Plugin - Deployment Guide

Complete guide for deploying the HuggingFace plugin in production.

## Prerequisites

- Docker (for containerization)
- Kubernetes cluster with GPU support (for K8s deployment)
- NVIDIA GPU with CUDA support (recommended)
- 100GB+ storage for model cache

## Docker Deployment

### GPU-Enabled Deployment

```bash
# Build image
cd docker/huggingface
docker build -f Dockerfile.gpu -t darwin-huggingface:gpu-latest ../..

# Run container
docker run -d \
  --gpus all \
  -p 8091:8091 \
  -v /path/to/models:/models \
  -e CUDA_VISIBLE_DEVICES=0 \
  --name darwin-huggingface-gpu \
  darwin-huggingface:gpu-latest
```

### CPU-Only Deployment

```bash
# Build image
docker build -f Dockerfile.cpu -t darwin-huggingface:cpu-latest ../..

# Run container
docker run -d \
  -p 8091:8091 \
  -v /path/to/models:/models \
  --name darwin-huggingface-cpu \
  darwin-huggingface:cpu-latest
```

### Docker Compose

```bash
cd docker/huggingface

# Start GPU service
docker-compose up -d huggingface-gpu

# Start CPU service
docker-compose up -d huggingface-cpu

# View logs
docker-compose logs -f huggingface-gpu

# Stop services
docker-compose down
```

## Kubernetes Deployment

### 1. Create Namespace

```bash
kubectl create namespace darwin
```

### 2. Apply Configurations

```bash
cd k8s/huggingface

# Create PersistentVolumeClaim for model storage
kubectl apply -f pvc.yaml

# Create ConfigMap
kubectl apply -f configmap.yaml

# Create Secrets (edit template first)
cp secrets.yaml.template secrets.yaml
# Edit secrets.yaml with your tokens
kubectl apply -f secrets.yaml
rm secrets.yaml  # Security: don't commit secrets

# Deploy application
kubectl apply -f deployment.yaml

# Create Service
kubectl apply -f service.yaml

# Setup auto-scaling
kubectl apply -f hpa.yaml
```

### 3. Verify Deployment

```bash
# Check pods
kubectl get pods -n darwin -l component=huggingface-plugin

# Check logs
kubectl logs -n darwin -l component=huggingface-plugin --tail=100

# Check service
kubectl get svc -n darwin darwin-huggingface

# Test health endpoint
kubectl port-forward -n darwin svc/darwin-huggingface 8091:8091
curl http://localhost:8091/api/v1/plugins/huggingface/health
```

### 4. Scaling

```bash
# Manual scaling
kubectl scale deployment darwin-huggingface -n darwin --replicas=3

# Check HPA status
kubectl get hpa -n darwin darwin-huggingface-hpa

# View HPA metrics
kubectl describe hpa -n darwin darwin-huggingface-hpa
```

## Production Configuration

### GPU Node Setup

Ensure GPU nodes are labeled:

```bash
kubectl label nodes <node-name> gpu=true
```

### Resource Limits

Recommended resource allocation per pod:

```yaml
resources:
  requests:
    memory: "4Gi"
    cpu: "1000m"
    nvidia.com/gpu: "1"
  limits:
    memory: "16Gi"
    cpu: "4000m"
    nvidia.com/gpu: "1"
```

### Storage Configuration

For model caching, allocate at least:
- **50GB** for small models (distilgpt2, distilbert)
- **100GB** for medium models (gpt2, bert-base)
- **200GB+** for large models (gpt2-large, Llama-2-7b)

## Monitoring

### Prometheus Metrics

The plugin exposes metrics at `/metrics` (if configured):

```prometheus
# Request latency
huggingface_inference_latency_seconds
huggingface_model_load_time_seconds

# Throughput
huggingface_requests_total
huggingface_requests_per_second

# Memory
huggingface_gpu_memory_allocated_bytes
huggingface_gpu_memory_reserved_bytes
huggingface_loaded_models_count

# Errors
huggingface_errors_total
```

### Grafana Dashboard

Import the dashboard from `monitoring/grafana/huggingface-dashboard.json`

Key metrics:
- Request rate
- Latency percentiles (p50, p95, p99)
- GPU utilization
- Model cache size
- Error rate

## High Availability

### Load Balancing

```yaml
apiVersion: v1
kind: Service
metadata:
  name: darwin-huggingface-lb
spec:
  type: LoadBalancer
  selector:
    component: huggingface-plugin
  ports:
  - port: 80
    targetPort: 8091
```

### Multiple Replicas

```bash
kubectl scale deployment darwin-huggingface -n darwin --replicas=5
```

### Pod Disruption Budget

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: huggingface-pdb
spec:
  minAvailable: 1
  selector:
    matchLabels:
      component: huggingface-plugin
```

## Security

### Network Policies

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: huggingface-netpol
spec:
  podSelector:
    matchLabels:
      component: huggingface-plugin
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: darwin
    ports:
    - protocol: TCP
      port: 8091
```

### RBAC

Create service account with minimal permissions:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: huggingface-sa
  namespace: darwin
```

## Troubleshooting

### Pod Not Starting

```bash
# Check pod events
kubectl describe pod -n darwin <pod-name>

# Check logs
kubectl logs -n darwin <pod-name>

# Common issues:
# - Insufficient GPU resources
# - PVC not bound
# - Image pull errors
```

### High Memory Usage

```bash
# Clear model cache via API
curl -X POST http://<service-ip>:8091/api/v1/plugins/huggingface/inference/clear-cache

# Or restart pod
kubectl delete pod -n darwin <pod-name>
```

### Slow Inference

Possible solutions:
- Use smaller models (distilgpt2 vs gpt2)
- Enable vLLM for faster inference
- Use GPU instead of CPU
- Increase pod resources

## Performance Tuning

### Optimize Model Loading

```python
# Pre-load commonly used models
await engine.generate_text(TextGenerationRequest(
    model_id="gpt2",
    prompt="warmup",
    max_length=10
))
```

### Enable Model Quantization

```bash
# Use quantized models for faster inference
model_id="TheBloke/Llama-2-7B-GGUF"
```

### Batch Requests

```python
# Process multiple requests together
results = await vllm_engine.batch_generate(
    model_id="gpt2",
    prompts=["prompt1", "prompt2", "prompt3"]
)
```

## Backup and Recovery

### Backup Model Cache

```bash
# Create backup of model cache
kubectl exec -n darwin <pod-name> -- tar czf /tmp/models-backup.tar.gz /models

# Copy to local
kubectl cp darwin/<pod-name>:/tmp/models-backup.tar.gz ./models-backup.tar.gz
```

### Restore Models

```bash
# Copy backup to pod
kubectl cp ./models-backup.tar.gz darwin/<pod-name>:/tmp/

# Extract
kubectl exec -n darwin <pod-name> -- tar xzf /tmp/models-backup.tar.gz -C /
```

## Cost Optimization

### Use Spot Instances

For non-critical workloads, use spot/preemptible instances.

### Auto-scaling

Configure HPA to scale down during low traffic:

```yaml
minReplicas: 1  # Scale to 1 during off-hours
maxReplicas: 10  # Scale up for peak traffic
```

### Model Sharing

Use shared PVC across pods to avoid duplicate model downloads.

## Support

For deployment issues:
- Check logs: `kubectl logs -n darwin -l component=huggingface-plugin`
- Health check: `curl http://<service>:8091/api/v1/plugins/huggingface/health`
- GitHub Issues: https://github.com/agourakis82/kec-biomaterials-scaffolds/issues







