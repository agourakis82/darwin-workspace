# DARWIN - LOCAL KUBERNETES CLUSTER SETUP
**On-Premise, High-Performance, Full Control**

**Data:** 19 de outubro de 2025  
**Author:** Dr. Demetrios Chiuratto Agourakis  
**Architecture:** Local K8s Cluster (kubeadm/k3s)  
**Hardware:** User's existing infrastructure  
**Status:** Ready for Implementation 🚀

---

## 🎯 VISÃO GERAL

**CLUSTER LOCAL = MELHOR ESCOLHA PARA DARWIN:**

✅ **Full control**: Seu hardware, suas regras  
✅ **No cloud costs**: Zero custos de cloud  
✅ **High performance**: Acesso direto a GPUs, storage  
✅ **Data privacy**: Dados sensíveis permanecem local  
✅ **Custom hardware**: Otimizado para PBPK + ML  
✅ **/mnt/f integration**: Datasets e models já locais!

---

## 🏗️ ARQUITETURA LOCAL

```
┌─────────────────────────────────────────────────────────────────────┐
│                    LOCAL KUBERNETES CLUSTER                         │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │                    CONTROL PLANE                          │     │
│  │  (Master Node - existing infrastructure)                 │     │
│  └───────────────────────────────────────────────────────────┘     │
│                              │                                      │
│         ┌────────────────────┼────────────────────┐                │
│         │                    │                    │                │
│  ┌──────▼──────┐      ┌──────▼──────┐     ┌──────▼──────┐         │
│  │ Worker Node │      │ Worker Node │     │ Worker Node │         │
│  │      #1     │      │      #2     │     │      #3     │         │
│  │  (darwin-   │      │  (darwin-   │     │ (databases) │         │
│  │    core +   │      │   plugins)  │     │             │         │
│  │  ingress)   │      │             │     │             │         │
│  └─────────────┘      └─────────────┘     └─────────────┘         │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │          SHARED STORAGE (NFS/Local Path)                  │     │
│  │  /mnt/f/datasets  |  /mnt/f/ml-models  |  /cache         │     │
│  └───────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 KUBERNETES DISTRIBUTION OPTIONS

### **Option A: k3s** ⭐ (RECOMENDADO)
**Por que k3s:**
- ✅ **Lightweight**: 100MB binary (vs 1GB+ kubeadm)
- ✅ **Production-ready**: CNCF certified
- ✅ **Built-in**: Traefik ingress, local-path provisioner
- ✅ **Low overhead**: ~512MB RAM para control plane
- ✅ **Easy setup**: 1 comando para instalar
- ✅ **Perfect for edge/local**: Desenhado para isso

**Installation:**
```bash
# Master node
curl -sfL https://get.k3s.io | sh -

# Get token for workers
sudo cat /var/lib/rancher/k3s/server/node-token

# Worker nodes
curl -sfL https://get.k3s.io | K3S_URL=https://MASTER_IP:6443 \
  K3S_TOKEN=YOUR_TOKEN sh -
```

---

### **Option B: kubeadm** (Production-grade)
**Por que kubeadm:**
- ✅ **Official**: Kubernetes official tool
- ✅ **Full-featured**: All K8s features
- ✅ **Flexible**: Complete control
- ⚠️ **Heavy**: Requires more resources
- ⚠️ **Complex**: More setup steps

**Installation:**
```bash
# All nodes
sudo apt-get update
sudo apt-get install -y apt-transport-https ca-certificates curl
curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo apt-key add -
echo "deb https://apt.kubernetes.io/ kubernetes-xenial main" | sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-get install -y kubelet kubeadm kubectl
sudo apt-mark hold kubelet kubeadm kubectl

# Master node
sudo kubeadm init --pod-network-cidr=10.244.0.0/16

# Setup kubectl
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config

# Install network plugin (Flannel)
kubectl apply -f https://raw.githubusercontent.com/flannel-io/flannel/master/Documentation/kube-flannel.yml

# Worker nodes
sudo kubeadm join MASTER_IP:6443 --token YOUR_TOKEN --discovery-token-ca-cert-hash sha256:YOUR_HASH
```

---

### **Option C: MicroK8s** (Ubuntu-optimized)
**Por que MicroK8s:**
- ✅ **Snap-based**: Easy updates
- ✅ **Addon system**: `microk8s enable dns storage`
- ✅ **Ubuntu-native**: Best on Ubuntu
- ⚠️ **Snap dependency**: Requires snap

**Installation:**
```bash
sudo snap install microk8s --classic
sudo microk8s status --wait-ready
sudo microk8s enable dns storage ingress
```

---

## 💾 STORAGE SETUP

### **Option 1: Local Path Provisioner** (Simple, Fast)
**Ideal para:** Single-node ou cada pod tem seu storage local

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: local-storage
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: WaitForFirstConsumer
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: darwin-datasets-pv
spec:
  capacity:
    storage: 1Ti
  accessModes:
  - ReadWriteOnce
  persistentVolumeReclaimPolicy: Retain
  storageClassName: local-storage
  local:
    path: /mnt/f/datasets
  nodeAffinity:
    required:
      nodeSelectorTerms:
      - matchExpressions:
        - key: kubernetes.io/hostname
          operator: In
          values:
          - YOUR_NODE_NAME  # Node com /mnt/f montado
```

---

### **Option 2: NFS** (Shared Storage) ⭐ (RECOMENDADO)
**Ideal para:** Multi-node, múltiplos pods lendo mesmos datasets

**Setup NFS Server (node com /mnt/f):**
```bash
# Install NFS server
sudo apt-get install -y nfs-kernel-server

# Export /mnt/f
sudo mkdir -p /mnt/f/datasets /mnt/f/ml-models /mnt/f/cache
sudo chown -R nobody:nogroup /mnt/f
sudo chmod -R 777 /mnt/f

# Edit /etc/exports
sudo nano /etc/exports
# Add:
/mnt/f/datasets 192.168.0.0/16(rw,sync,no_subtree_check,no_root_squash)
/mnt/f/ml-models 192.168.0.0/16(rw,sync,no_subtree_check,no_root_squash)
/mnt/f/cache 192.168.0.0/16(rw,sync,no_subtree_check,no_root_squash)

# Apply
sudo exportfs -ra
sudo systemctl restart nfs-kernel-server
```

**NFS Client (all K8s nodes):**
```bash
sudo apt-get install -y nfs-common
```

**Kubernetes PV/PVC:**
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
    server: 192.168.X.X  # NFS server IP
    path: "/mnt/f/datasets"
  persistentVolumeReclaimPolicy: Retain
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: darwin-datasets-pvc
  namespace: darwin
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 1Ti
```

---

### **Option 3: Ceph/Rook** (Distributed Storage)
**Ideal para:** High availability, replicação automática
**Complexidade:** Alta (só se necessário)

---

## 🐳 SIMPLIFIED ARCHITECTURE FOR LOCAL

### **Namespace Structure:**
```bash
kubectl create namespace darwin
kubectl create namespace darwin-db
kubectl create namespace darwin-monitoring
```

### **Core Components:**

```yaml
# darwin-core-api (1 replica, pode escalar)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-core
  namespace: darwin
spec:
  replicas: 1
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
        image: darwin/core:2.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          value: "postgresql://postgres:password@postgres.darwin-db:5432/darwin"
        - name: QDRANT_URL
          value: "http://qdrant.darwin-db:6333"
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
---
apiVersion: v1
kind: Service
metadata:
  name: darwin-core
  namespace: darwin
spec:
  selector:
    app: darwin-core
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```

```yaml
# darwin-pbpk (GPU-enabled se disponível)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-pbpk
  namespace: darwin
spec:
  replicas: 1
  selector:
    matchLabels:
      app: darwin-pbpk
  template:
    metadata:
      labels:
        app: darwin-pbpk
    spec:
      # Pin to GPU node if available
      nodeSelector:
        gpu: "true"  # Label your GPU node: kubectl label node NODE_NAME gpu=true
      containers:
      - name: pbpk-service
        image: darwin/pbpk:1.5.0
        ports:
        - containerPort: 8001
        env:
        - name: CUDA_VISIBLE_DEVICES
          value: "0"  # Use first GPU
        volumeMounts:
        - name: datasets
          mountPath: /data/tdc
          readOnly: true
        - name: models
          mountPath: /models
          readOnly: true
        resources:
          requests:
            memory: "4Gi"
            cpu: "2000m"
          limits:
            memory: "16Gi"
            cpu: "8000m"
            nvidia.com/gpu: "1"  # Request 1 GPU
      volumes:
      - name: datasets
        nfs:
          server: NFS_SERVER_IP
          path: /mnt/f/datasets/pbpk
      - name: models
        nfs:
          server: NFS_SERVER_IP
          path: /mnt/f/ml-models
---
apiVersion: v1
kind: Service
metadata:
  name: darwin-pbpk
  namespace: darwin
spec:
  selector:
    app: darwin-pbpk
  ports:
  - port: 8001
    targetPort: 8001
  type: ClusterIP
```

---

## 🔌 GPU SUPPORT

**NVIDIA GPU Operator:**
```bash
# Install NVIDIA drivers on host (if not already)
sudo ubuntu-drivers autoinstall
sudo reboot

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Install NVIDIA Device Plugin for K8s
kubectl create -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.14.0/nvidia-device-plugin.yml

# Verify
kubectl get nodes "-o=custom-columns=NAME:.metadata.name,GPU:.status.allocatable.nvidia\.com/gpu"
```

---

## 🌐 INGRESS (Local Access)

### **Option A: k3s Traefik** (Built-in with k3s)
**Automatic with k3s, no extra setup!**

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: darwin-ingress
  namespace: darwin
spec:
  rules:
  - host: darwin.local  # Add to /etc/hosts
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: darwin-core
            port:
              number: 8000
      - path: /pbpk
        pathType: Prefix
        backend:
          service:
            name: darwin-pbpk
            port:
              number: 8001
```

**Setup /etc/hosts:**
```bash
# On your workstation
sudo nano /etc/hosts
# Add:
192.168.X.X  darwin.local  # K8s node IP
```

---

### **Option B: MetalLB** (LoadBalancer for bare-metal)
```bash
# Install MetalLB
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.13.12/config/manifests/metallb-native.yaml

# Configure IP pool
cat <<EOF | kubectl apply -f -
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata:
  name: darwin-pool
  namespace: metallb-system
spec:
  addresses:
  - 192.168.1.240-192.168.1.250  # Available IPs in your network
---
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: darwin-l2
  namespace: metallb-system
EOF
```

---

## 📊 MONITORING (Lightweight for Local)

### **Prometheus + Grafana Stack:**
```bash
# Add Helm repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install (with reduced resources for local)
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace darwin-monitoring \
  --create-namespace \
  --set prometheus.prometheusSpec.resources.requests.memory=512Mi \
  --set grafana.resources.requests.memory=256Mi

# Access Grafana
kubectl port-forward -n darwin-monitoring svc/prometheus-grafana 3000:80
# Open http://localhost:3000 (admin/prom-operator)
```

---

## 🚀 COMPLETE SETUP SCRIPT

```bash
#!/bin/bash
# setup-darwin-k8s.sh

set -e

echo "🚀 DARWIN Local Kubernetes Cluster Setup"

# 1. Install k3s (master node)
echo "📦 Installing k3s..."
curl -sfL https://get.k3s.io | sh -

# 2. Setup kubectl
mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $(id -u):$(id -g) ~/.kube/config

# 3. Wait for cluster ready
echo "⏳ Waiting for cluster..."
kubectl wait --for=condition=Ready nodes --all --timeout=300s

# 4. Create namespaces
echo "📁 Creating namespaces..."
kubectl create namespace darwin || true
kubectl create namespace darwin-db || true
kubectl create namespace darwin-monitoring || true

# 5. Setup NFS (if not already)
echo "💾 Setting up NFS storage..."
sudo apt-get install -y nfs-kernel-server nfs-common
sudo mkdir -p /mnt/f/datasets /mnt/f/ml-models /mnt/f/cache
sudo chmod -R 777 /mnt/f

# Export NFS
if ! grep -q "/mnt/f/datasets" /etc/exports; then
  echo "/mnt/f/datasets *(rw,sync,no_subtree_check,no_root_squash)" | sudo tee -a /etc/exports
  echo "/mnt/f/ml-models *(rw,sync,no_subtree_check,no_root_squash)" | sudo tee -a /etc/exports
  echo "/mnt/f/cache *(rw,sync,no_subtree_check,no_root_squash)" | sudo tee -a /etc/exports
  sudo exportfs -ra
  sudo systemctl restart nfs-kernel-server
fi

# 6. Install NVIDIA GPU support (if GPU available)
if lspci | grep -i nvidia > /dev/null; then
  echo "🎮 Installing NVIDIA GPU support..."
  kubectl create -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.14.0/nvidia-device-plugin.yml || true
fi

# 7. Install Helm
echo "📦 Installing Helm..."
if ! command -v helm &> /dev/null; then
  curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

# 8. Install monitoring
echo "📊 Installing Prometheus + Grafana..."
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts || true
helm repo update
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace darwin-monitoring \
  --create-namespace \
  --set prometheus.prometheusSpec.resources.requests.memory=512Mi \
  --set grafana.resources.requests.memory=256Mi || true

echo "✅ Cluster setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Build Docker images: cd darwin && docker build -t darwin/core:2.0.0 ."
echo "2. Deploy DARWIN: kubectl apply -f k8s/"
echo "3. Access Grafana: kubectl port-forward -n darwin-monitoring svc/prometheus-grafana 3000:80"
echo ""
echo "🌐 Cluster info:"
kubectl cluster-info
echo ""
echo "📊 Nodes:"
kubectl get nodes -o wide
```

---

## 📁 DIRECTORY STRUCTURE

```
kec-biomaterials-scaffolds/
├── darwin/
│   ├── backend/
│   │   ├── Dockerfile              # Core API
│   │   ├── requirements.txt
│   │   └── kec_unified_api/
│   │
│   ├── plugins/
│   │   ├── pbpk/
│   │   │   ├── Dockerfile          # PBPK plugin
│   │   │   ├── requirements.txt
│   │   │   └── pbpk/
│   │   │
│   │   └── drug_repurposing/
│   │       ├── Dockerfile
│   │       └── repurposing/
│   │
│   └── k8s/                        # Kubernetes manifests
│       ├── namespaces.yaml
│       ├── core/
│       │   ├── deployment.yaml
│       │   ├── service.yaml
│       │   └── ingress.yaml
│       ├── plugins/
│       │   ├── pbpk/
│       │   │   ├── deployment.yaml
│       │   │   └── service.yaml
│       │   └── drug-repurposing/
│       │       ├── deployment.yaml
│       │       └── service.yaml
│       ├── databases/
│       │   ├── postgres.yaml
│       │   ├── qdrant.yaml
│       │   └── neo4j.yaml
│       ├── storage/
│       │   ├── nfs-pv.yaml
│       │   └── nfs-pvc.yaml
│       └── monitoring/
│           └── prometheus-values.yaml
```

---

## 🎯 HARDWARE RECOMMENDATIONS

### **Minimum (Dev/Test):**
```
Control Plane: 2 CPU, 4GB RAM
Worker Nodes:  4 CPU, 8GB RAM each (2-3 nodes)
Storage:       500GB SSD
GPU:           Optional
Network:       1Gbps
```

### **Recommended (Production):**
```
Control Plane: 4 CPU, 8GB RAM
Worker Nodes:  16 CPU, 64GB RAM each (3-5 nodes)
Storage:       2TB+ NVMe SSD
GPU:           NVIDIA RTX 3090/4090 (1-2 per node)
Network:       10Gbps
```

### **Your Current Setup:**
```
✅ /mnt/f available (datasets + models)
✅ WSL2 (pode usar Docker Desktop K8s ou k3s)
✅ Existing infrastructure

Next: Inventory your hardware!
```

---

## 🔄 DEVELOPMENT WORKFLOW

```bash
# 1. Local development
cd darwin/backend
docker build -t darwin/core:dev .
docker run -p 8000:8000 darwin/core:dev

# 2. Test locally
curl http://localhost:8000/health

# 3. Deploy to K8s
docker build -t darwin/core:2.0.0 .
kubectl apply -f k8s/core/
kubectl rollout status deployment/darwin-core -n darwin

# 4. Watch logs
kubectl logs -f deployment/darwin-core -n darwin

# 5. Update
docker build -t darwin/core:2.0.1 .
kubectl set image deployment/darwin-core core-api=darwin/core:2.0.1 -n darwin
```

---

## ✅ PRÓXIMOS PASSOS

**DECISION REQUIRED:**

1. **K8s Distribution?**
   - **A) k3s** ⭐ (lightweight, recomendado)
   - B) kubeadm (full-featured)
   - C) MicroK8s (Ubuntu-native)

2. **Storage?**
   - A) Local Path (simple, single-node friendly)
   - **B) NFS** ⭐ (shared, multi-node, recomendado)
   - C) Ceph/Rook (distributed, overkill para local)

3. **Start with?**
   - **A) Setup cluster AGORA** ⭐
   - B) Dockerize first, then K8s
   - C) Continue Drug Repurposing, K8s later

**RECOMENDAÇÃO: 1A + 2B + 3A**
- k3s (lightweight, perfect for local)
- NFS (seu /mnt/f já configurado)
- Setup cluster NOW (30min setup script ready!)

---

**Quer que eu:**
1. 🔧 **Rode o setup script** agora (se tem acesso ao cluster)?
2. 🐳 **Crie os Dockerfiles** para core + PBPK?
3. 📋 **Gere os manifestos K8s** completos?

**Qual é seu hardware disponível?** (CPUs, RAM, GPUs, storage?)

---

**Last Updated:** 19 de outubro de 2025  
**Status:** READY FOR LOCAL KUBERNETES! 🚀

