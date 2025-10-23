# DARWIN Kubernetes Deployment

**Production-ready Kubernetes deployment for DARWIN Meta-Research Brain**

Author: Dr. Demetrios Chiuratto Agourakis  
Version: 2.0.0-alpha  
License: MIT

---

## 🎯 Quick Start (3 Commands)

```bash
# 1. Setup k3s master
sudo ./scripts/setup-k3s-master.sh

# 2. Install infrastructure (NFS, MetalLB, GPU)
sudo ./scripts/install-nfs-server.sh
sudo ./scripts/install-nfs-subdir-provisioner.sh
sudo ./scripts/install-metallb.sh
sudo ./scripts/install-nvidia-plugin.sh

# 3. Deploy DARWIN
./scripts/deploy-darwin.sh
```

---

## 📋 Prerequisites

### Hardware Requirements
- **Master Node:** 4 CPU, 8GB RAM, 100GB storage
- **Worker Node (GPU):** 8 CPU, 32GB RAM, 500GB storage, NVIDIA GPU (CUDA 12.2+)
- **Network:** L2 connectivity between nodes (for host-gw flannel)

### Software Requirements
- Ubuntu 22.04 / Debian 12 / RHEL 8+
- NVIDIA drivers installed (515.x+)
- Internet access for installation

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      DARWIN K8s Cluster                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐       ┌──────────────┐      ┌──────────────┐ │
│  │   Ingress    │       │ darwin-core  │      │ darwin-pbpk  │ │
│  │   (Traefik)  │──────▶│   (API)      │◀────▶│   (GPU)      │ │
│  └──────────────┘       └──────────────┘      └──────────────┘ │
│         │                       │                      │         │
│         │                       ▼                      ▼         │
│         │              ┌──────────────┐      ┌──────────────┐  │
│         │              │  PostgreSQL  │      │   Datasets   │  │
│         │              │  (darwin-db) │      │     (NFS)    │  │
│         │              └──────────────┘      └──────────────┘  │
│         │                       │                                │
│         │              ┌──────────────┐                         │
│         │              │   Qdrant     │                         │
│         │              │  (Vectors)   │                         │
│         │              └──────────────┘                         │
│         │                                                        │
│         ▼                                                        │
│  ┌──────────────────────────────────────────┐                  │
│  │   Prometheus + Grafana Monitoring        │                  │
│  └──────────────────────────────────────────┘                  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📖 Step-by-Step Setup

### 1. K3s Master Node Setup

```bash
sudo ./scripts/setup-k3s-master.sh
```

**What it does:**
- Installs k3s with Flannel CNI
- Configures kubeconfig
- Generates worker join token

**Output:** Join command for worker nodes

### 2. Join Worker Nodes

```bash
# On each worker node:
sudo ./scripts/join-worker.sh
```

**Input:** Master IP and token from step 1

### 3. NFS Storage Setup

```bash
# On NFS server node (can be master):
sudo ./scripts/install-nfs-server.sh

# On master:
sudo ./scripts/install-nfs-subdir-provisioner.sh
```

**What it does:**
- Creates `/mnt/darwin-data` directory structure
- Installs NFS server
- Deploys dynamic provisioner (Helm)

### 4. MetalLB LoadBalancer

```bash
sudo ./scripts/install-metallb.sh
```

**Input:** IP range for LoadBalancer (e.g., `192.168.1.240-250`)

### 5. NVIDIA GPU Plugin

```bash
sudo ./scripts/install-nvidia-plugin.sh
```

**Prerequisites:** `nvidia-smi` working on GPU nodes

### 6. Monitoring (Optional)

```bash
sudo ./scripts/install-kube-prom-stack.sh
```

**Access Grafana:**
```bash
kubectl port-forward -n darwin-monitoring svc/kube-prometheus-stack-grafana 3000:80
# Open http://localhost:3000 (admin / [see script output])
```

### 7. Deploy DARWIN

```bash
./scripts/deploy-darwin.sh
```

**What it does:**
- Creates namespaces
- Deploys PostgreSQL + Qdrant
- Deploys DARWIN Core API
- Deploys PBPK Plugin (GPU)

---

## ✅ Validation

### Check Cluster Status
```bash
kubectl get nodes
kubectl get pods -A
```

### Check DARWIN Services
```bash
kubectl get pods -n darwin
kubectl get svc -n darwin
kubectl get ingress -n darwin
```

### Test GPU
```bash
kubectl apply -f k8s/gpu/nvidia-smi-job.yaml
kubectl logs -n darwin job/gpu-test
```

### Test DARWIN API
```bash
# Port-forward
kubectl port-forward -n darwin svc/darwin-core 8000:8000

# Test
curl http://localhost:8000/health
```

---

## 🔧 Troubleshooting

### DNS Not Working
```bash
# Check CoreDNS
kubectl get pods -n kube-system | grep coredns

# Restart if needed
kubectl rollout restart -n kube-system deployment/coredns
```

### NFS Mounting Issues
```bash
# On NFS server, check exports
exportfs -v

# Test mount from worker
sudo mount -t nfs <NFS_SERVER_IP>:/mnt/darwin-data /mnt/test
```

### GPU Not Detected
```bash
# Check nvidia-device-plugin
kubectl get pods -n kube-system | grep nvidia

# Check node labels
kubectl get nodes -L gpu

# Verify GPU on node
nvidia-smi
```

### Pod Pending (No GPU)
```bash
# Check GPU allocation
kubectl describe node <NODE_NAME> | grep nvidia.com/gpu

# Check pod events
kubectl describe pod -n darwin <POD_NAME>
```

### Database Connection Issues
```bash
# Check PostgreSQL
kubectl logs -n darwin-db statefulset/postgres

# Check Qdrant
kubectl logs -n darwin-db statefulset/qdrant

# Test connection from Core pod
kubectl exec -it -n darwin <CORE_POD> -- curl http://qdrant.darwin-db:6333
```

---

## 🚀 Next Steps

1. **Configure Ingress:** Update `k8s/core/ingress.yaml` with your domain
2. **SSL/TLS:** Add cert-manager for HTTPS
3. **Monitoring:** Explore Grafana dashboards
4. **Backups:** Setup Velero for cluster backups
5. **Scaling:** Increase replicas for HA

---

## 📚 Additional Resources

- [K3s Documentation](https://docs.k3s.io/)
- [MetalLB Documentation](https://metallb.universe.tf/)
- [NVIDIA Device Plugin](https://github.com/NVIDIA/k8s-device-plugin)
- [NFS Subdir Provisioner](https://github.com/kubernetes-sigs/nfs-subdir-external-provisioner)

---

## 🤝 Support

- **Issues:** GitHub Issues
- **Discussions:** GitHub Discussions
- **Contact:** Dr. Demetrios Chiuratto Agourakis

---

**License:** MIT  
**Copyright:** 2025 Dr. Demetrios Chiuratto Agourakis



