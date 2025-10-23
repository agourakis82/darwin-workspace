# DARWIN KUBERNETES MICROSERVICES ARCHITECTURE
**Cloud-Native, Scalable, Production-Grade Ecosystem**

**Data:** 19 de outubro de 2025  
**Author:** Dr. Demetrios Chiuratto Agourakis  
**Architecture:** Kubernetes Microservices + Plugin System  
**Status:** Design Completo ✅ | Implementation Ready 🚀

---

## 🎯 VISÃO GERAL

**COM KUBERNETES, A ARQUITETURA EVOLUI PARA:**

```
┌────────────────────────────────────────────────────────────────┐
│                    KUBERNETES CLUSTER                          │
│                                                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │   darwin-    │  │   darwin-    │  │   darwin-    │        │
│  │   core-api   │  │  plugin-pbpk │  │ plugin-drug- │        │
│  │ (Deployment) │  │ (Deployment) │  │  repurposing │        │
│  │              │  │              │  │ (Deployment) │        │
│  │  Replicas: 3 │  │  Replicas: 2 │  │  Replicas: 2 │        │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
│         │                 │                  │                │
│  ┌──────▼─────────────────▼──────────────────▼───────┐       │
│  │          Kubernetes Service Mesh                   │       │
│  │              (Istio/Linkerd)                       │       │
│  └────────────────────────────────────────────────────┘       │
│                                                                │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────┐    │
│  │  PostgreSQL    │  │    Qdrant      │  │    Neo4j     │    │
│  │ (StatefulSet)  │  │ (StatefulSet)  │  │(StatefulSet) │    │
│  └────────────────┘  └────────────────┘  └──────────────┘    │
│                                                                │
│  ┌────────────────────────────────────────────────────────┐   │
│  │            Persistent Volumes (NFS/Ceph)               │   │
│  │  /mnt/f/datasets  |  /mnt/f/ml-models  |  /cache      │   │
│  └────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────┘
```

---

## 🏗️ ARQUITETURA KUBERNETES

### **1. Core API Service (darwin-core-api)**

**Responsabilidades:**
- Gateway/Router (Kong, Traefik, ou Nginx Ingress)
- Authentication & Authorization (OAuth2, JWT)
- Plugin Registry & Discovery
- Request routing para plugins
- Monitoring & Logging (Prometheus, Grafana)

**Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-core-api
spec:
  replicas: 3  # High availability
  selector:
    matchLabels:
      app: darwin-core
  template:
    metadata:
      labels:
        app: darwin-core
    spec:
      containers:
      - name: core-api
        image: darwin/core-api:2.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: darwin-secrets
              key: postgres-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: darwin-core-api
spec:
  selector:
    app: darwin-core
  ports:
  - protocol: TCP
    port: 8000
    targetPort: 8000
  type: ClusterIP
```

---

### **2. PBPK Plugin Service (darwin-plugin-pbpk)**

**Responsabilidades:**
- PBPK simulations (14-compartment)
- Bayesian & Variational PBPK
- R-based optimization
- ML predictions (GNN, Transformer)
- Toxicology assessment

**Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-pbpk
spec:
  replicas: 2  # Can scale based on load
  selector:
    matchLabels:
      app: darwin-pbpk
  template:
    metadata:
      labels:
        app: darwin-pbpk
        version: v1.5.0
    spec:
      containers:
      - name: pbpk-service
        image: darwin/plugin-pbpk:1.5.0
        ports:
        - containerPort: 8001
        env:
        - name: R_HOME
          value: "/usr/lib/R"
        - name: TDC_DATA_PATH
          value: "/data/tdc"
        volumeMounts:
        - name: tdc-datasets
          mountPath: /data/tdc
          readOnly: true
        - name: ml-models
          mountPath: /models
          readOnly: true
        resources:
          requests:
            memory: "4Gi"
            cpu: "2000m"
          limits:
            memory: "16Gi"
            cpu: "8000m"
            nvidia.com/gpu: "1"  # Optional GPU
      volumes:
      - name: tdc-datasets
        persistentVolumeClaim:
          claimName: darwin-datasets-pvc
      - name: ml-models
        persistentVolumeClaim:
          claimName: darwin-models-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: darwin-pbpk
spec:
  selector:
    app: darwin-pbpk
  ports:
  - protocol: TCP
    port: 8001
    targetPort: 8001
  type: ClusterIP
```

**Horizontal Pod Autoscaler:**
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: darwin-pbpk-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: darwin-pbpk
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

### **3. Drug Repurposing Plugin Service**

**Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-drug-repurposing
spec:
  replicas: 2
  selector:
    matchLabels:
      app: darwin-drug-repurposing
  template:
    metadata:
      labels:
        app: darwin-drug-repurposing
        version: v0.1.0
    spec:
      containers:
      - name: repurposing-service
        image: darwin/plugin-drug-repurposing:0.1.0
        ports:
        - containerPort: 8002
        env:
        - name: NEO4J_URI
          value: "bolt://darwin-neo4j:7687"
        - name: PBPK_SERVICE_URL
          value: "http://darwin-pbpk:8001"  # Inter-service communication
        resources:
          requests:
            memory: "8Gi"
            cpu: "4000m"
            nvidia.com/gpu: "1"  # GNN requires GPU
          limits:
            memory: "32Gi"
            cpu: "16000m"
            nvidia.com/gpu: "2"
---
apiVersion: v1
kind: Service
metadata:
  name: darwin-drug-repurposing
spec:
  selector:
    app: darwin-drug-repurposing
  ports:
  - protocol: TCP
    port: 8002
    targetPort: 8002
  type: ClusterIP
```

---

### **4. Database Services (StatefulSets)**

#### **PostgreSQL (Relational Data)**
```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: darwin-postgres
spec:
  serviceName: darwin-postgres
  replicas: 1  # Or 3 for HA with replication
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15
        ports:
        - containerPort: 5432
        env:
        - name: POSTGRES_DB
          value: darwin
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: darwin-secrets
              key: postgres-user
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: darwin-secrets
              key: postgres-password
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 100Gi
```

#### **Qdrant (Vector Database)**
```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: darwin-qdrant
spec:
  serviceName: darwin-qdrant
  replicas: 3  # Distributed for scalability
  selector:
    matchLabels:
      app: qdrant
  template:
    metadata:
      labels:
        app: qdrant
    spec:
      containers:
      - name: qdrant
        image: qdrant/qdrant:v1.7.0
        ports:
        - containerPort: 6333
        - containerPort: 6334
        volumeMounts:
        - name: qdrant-storage
          mountPath: /qdrant/storage
        resources:
          requests:
            memory: "8Gi"
            cpu: "2000m"
          limits:
            memory: "32Gi"
            cpu: "8000m"
  volumeClaimTemplates:
  - metadata:
      name: qdrant-storage
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 200Gi
```

#### **Neo4j (Knowledge Graph)**
```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: darwin-neo4j
spec:
  serviceName: darwin-neo4j
  replicas: 1
  selector:
    matchLabels:
      app: neo4j
  template:
    metadata:
      labels:
        app: neo4j
    spec:
      containers:
      - name: neo4j
        image: neo4j:5.14.0
        ports:
        - containerPort: 7474  # HTTP
        - containerPort: 7687  # Bolt
        env:
        - name: NEO4J_AUTH
          valueFrom:
            secretKeyRef:
              name: darwin-secrets
              key: neo4j-auth
        volumeMounts:
        - name: neo4j-data
          mountPath: /data
        - name: neo4j-logs
          mountPath: /logs
        resources:
          requests:
            memory: "16Gi"
            cpu: "4000m"
  volumeClaimTemplates:
  - metadata:
      name: neo4j-data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 500Gi
```

---

### **5. Persistent Volumes (Shared Storage)**

**NFS or Ceph for shared datasets:**
```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: darwin-datasets-pv
spec:
  capacity:
    storage: 1Ti
  accessModes:
  - ReadWriteMany  # Multiple pods can read
  nfs:
    server: nfs-server.darwin.svc.cluster.local
    path: "/mnt/f/datasets"
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: darwin-datasets-pvc
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 1Ti
```

---

### **6. Ingress (External Access)**

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: darwin-ingress
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - gpt.agourakis.med.br
    - api.darwin.ai
    secretName: darwin-tls
  rules:
  - host: api.darwin.ai
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: darwin-core-api
            port:
              number: 8000
      - path: /pbpk
        pathType: Prefix
        backend:
          service:
            name: darwin-pbpk
            port:
              number: 8001
      - path: /repurposing
        pathType: Prefix
        backend:
          service:
            name: darwin-drug-repurposing
            port:
              number: 8002
```

---

## 🔄 SERVICE MESH (Istio/Linkerd)

**Benefícios:**
- **Traffic Management**: Canary deployments, A/B testing
- **Security**: mTLS between services
- **Observability**: Distributed tracing (Jaeger)
- **Resilience**: Circuit breakers, retries, timeouts

**Exemplo Istio Virtual Service:**
```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: darwin-pbpk-vs
spec:
  hosts:
  - darwin-pbpk
  http:
  - match:
    - headers:
        version:
          exact: "v1.5.0"
    route:
    - destination:
        host: darwin-pbpk
        subset: v1-5-0
      weight: 90
    - destination:
        host: darwin-pbpk
        subset: v1-6-0-beta
      weight: 10  # 10% traffic to beta
```

---

## 🐳 DOCKER IMAGES

### **Dockerfile: darwin-core-api**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/
COPY config/ ./config/

# Non-root user
RUN useradd -m -u 1000 darwin && chown -R darwin:darwin /app
USER darwin

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **Dockerfile: darwin-plugin-pbpk**
```dockerfile
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04

WORKDIR /app

# Install Python, R, and dependencies
RUN apt-get update && apt-get install -y \
    python3.11 python3-pip \
    r-base r-base-dev \
    curl wget git \
    && rm -rf /var/lib/apt/lists/*

# Install R packages
RUN R -e "install.packages(c('optimx', 'jsonlite', 'ggplot2', 'dplyr'), repos='https://cran.rstudio.com/')"

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy PBPK plugin
COPY pbpk/ ./pbpk/
COPY scripts/ ./scripts/
COPY data/ ./data/
COPY models/ ./models/

# Non-root user
RUN useradd -m -u 1000 darwin && chown -R darwin:darwin /app
USER darwin

EXPOSE 8001

CMD ["uvicorn", "pbpk.api.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

---

## 📊 MONITORING & OBSERVABILITY

### **Prometheus + Grafana**
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
    scrape_configs:
    - job_name: 'darwin-core'
      static_configs:
      - targets: ['darwin-core-api:8000']
    - job_name: 'darwin-pbpk'
      static_configs:
      - targets: ['darwin-pbpk:8001']
    - job_name: 'darwin-repurposing'
      static_configs:
      - targets: ['darwin-drug-repurposing:8002']
```

### **Distributed Tracing (Jaeger)**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: jaeger
spec:
  replicas: 1
  selector:
    matchLabels:
      app: jaeger
  template:
    metadata:
      labels:
        app: jaeger
    spec:
      containers:
      - name: jaeger
        image: jaegertracing/all-in-one:1.50
        ports:
        - containerPort: 16686  # UI
        - containerPort: 14268  # Collector
```

---

## 🔐 SECURITY

### **Secrets Management**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: darwin-secrets
type: Opaque
data:
  postgres-url: <base64-encoded>
  postgres-user: <base64-encoded>
  postgres-password: <base64-encoded>
  neo4j-auth: <base64-encoded>
  jwt-secret: <base64-encoded>
```

### **Network Policies**
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: darwin-pbpk-netpol
spec:
  podSelector:
    matchLabels:
      app: darwin-pbpk
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: darwin-core  # Only core can call PBPK
    - podSelector:
        matchLabels:
          app: darwin-drug-repurposing  # Repurposing can call PBPK
    ports:
    - protocol: TCP
      port: 8001
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: postgres
    ports:
    - protocol: TCP
      port: 5432
```

---

## 🚀 CI/CD PIPELINE

### **GitOps with ArgoCD**
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: darwin-pbpk
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/darwin-ai/darwin-plugin-pbpk.git
    targetRevision: main
    path: k8s/
  destination:
    server: https://kubernetes.default.svc
    namespace: darwin
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

### **GitHub Actions for Docker Build**
```yaml
name: Build and Push Docker Image

on:
  push:
    branches: [main]
    tags: ['v*']

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Login to Docker Hub
      uses: docker/login-action@v2
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}
    
    - name: Build and push
      uses: docker/build-push-action@v4
      with:
        context: .
        push: true
        tags: darwin/plugin-pbpk:${{ github.ref_name }}
        cache-from: type=gha
        cache-to: type=gha,mode=max
```

---

## 📋 DEPLOYMENT STRATEGY

### **Rolling Update (Zero Downtime)**
```yaml
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

### **Canary Deployment (with Flagger)**
```yaml
apiVersion: flagger.app/v1beta1
kind: Canary
metadata:
  name: darwin-pbpk
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: darwin-pbpk
  service:
    port: 8001
  analysis:
    interval: 1m
    threshold: 5
    maxWeight: 50
    stepWeight: 10
    metrics:
    - name: request-success-rate
      thresholdRange:
        min: 99
    - name: request-duration
      thresholdRange:
        max: 500
```

---

## 🎯 MUDANÇAS NA ARQUITETURA MICROREPO

### **ANTES (Microrepo sem K8s):**
- Git submodules + PyPI packages
- Manual deployment
- Limited scalability

### **AGORA (Microrepo + K8s):**
✅ **Container-first**: Cada plugin = Docker image  
✅ **Independent scaling**: HPA por plugin  
✅ **Service mesh**: Inter-plugin communication (mTLS)  
✅ **GitOps**: ArgoCD auto-deploy  
✅ **Cloud-native**: AWS EKS, GCP GKE, Azure AKS  
✅ **Observability**: Prometheus, Grafana, Jaeger  
✅ **Zero downtime**: Rolling updates, canary deployments

---

## 📊 RESOURCE PLANNING

### **Cluster Size (Production):**
```
Nodes: 10-20 (n1-standard-8 or similar)
Total CPU: 80-160 cores
Total Memory: 320-640 GB
Total Storage: 5-10 TB (NFS/Ceph)
GPUs: 5-10 (for ML workloads)

Estimated Cost: $3,000-$6,000/month (GCP/AWS)
```

### **Namespaces:**
```
- darwin-prod       # Production
- darwin-staging    # Staging
- darwin-dev        # Development
- darwin-monitoring # Prometheus, Grafana
- darwin-databases  # Postgres, Qdrant, Neo4j
```

---

## 🏆 COMPETITIVE ADVANTAGE

**DARWIN = ÚNICO sistema com:**
✅ **Microservices + Plugin Architecture**  
✅ **Kubernetes-native** (cloud-ready)  
✅ **Auto-scaling** (HPA, VPA)  
✅ **Service mesh** (Istio/Linkerd)  
✅ **GitOps** (ArgoCD)  
✅ **Multi-cloud** (AWS, GCP, Azure)  
✅ **World-class PBPK** (80.6% success)  
✅ **Drug repurposing** (Network + ML)  
✅ **100% open-source**

**Competitors:**
❌ Monolithic  
❌ On-premise only  
❌ No auto-scaling  
❌ Closed-source  
❌ $$$$$

---

## 📋 IMPLEMENTATION CHECKLIST

### **Phase 1: Dockerization (Week 1-2)**
- [ ] Dockerfile for darwin-core-api
- [ ] Dockerfile for darwin-plugin-pbpk (with R, GPU)
- [ ] Dockerfile for darwin-plugin-drug-repurposing
- [ ] Docker Compose for local development
- [ ] CI/CD for Docker builds (GitHub Actions)

### **Phase 2: Kubernetes Manifests (Week 3-4)**
- [ ] Deployments (core, plugins)
- [ ] Services (ClusterIP, LoadBalancer)
- [ ] StatefulSets (Postgres, Qdrant, Neo4j)
- [ ] PersistentVolumes (datasets, models)
- [ ] ConfigMaps & Secrets
- [ ] Ingress (Nginx/Traefik)

### **Phase 3: Advanced Features (Week 5-6)**
- [ ] Horizontal Pod Autoscaler (HPA)
- [ ] Service Mesh (Istio)
- [ ] Monitoring (Prometheus, Grafana)
- [ ] Distributed Tracing (Jaeger)
- [ ] Network Policies
- [ ] GitOps (ArgoCD)

### **Phase 4: Production Deployment (Week 7-8)**
- [ ] Cloud setup (GCP GKE / AWS EKS)
- [ ] DNS & Ingress configuration
- [ ] SSL/TLS certificates (cert-manager)
- [ ] Backup strategy (Velero)
- [ ] Disaster recovery plan
- [ ] Load testing & optimization

---

## 🎯 NEXT STEPS

**DECISION REQUIRED:**

1. **Cloud Provider?**
   - A) GCP (GKE) - Recomendado
   - B) AWS (EKS)
   - C) Azure (AKS)
   - D) Self-hosted (kubeadm)

2. **Service Mesh?**
   - A) Istio (feature-rich, complex)
   - B) Linkerd (lightweight, simple)
   - C) None (start simple)

3. **GitOps?**
   - A) ArgoCD (Kubernetes-native)
   - B) Flux (CNCF)
   - C) Manual kubectl

4. **Timeline?**
   - A) Start NOW (8 weeks to production)
   - B) After Drug Repurposing (18 weeks total)

---

**RECOMENDAÇÃO: 1A + 2B + 3A + 4A** 🚀
- GCP GKE (melhor suporte ML/GPU)
- Linkerd (simples, eficiente)
- ArgoCD (GitOps state-of-the-art)
- START NOW (paralelizar com Drug Repurposing)

**Pronto para implementar?** ⚡

---

**Last Updated:** 19 de outubro de 2025  
**Version:** 1.0.0  
**Status:** READY FOR KUBERNETES! 🚀

