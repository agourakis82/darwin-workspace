#!/bin/bash

# Deploy Darwin Monitoring Stack
# Prometheus + Grafana + Loki + AlertManager

set -e

echo "=========================================="
echo "Darwin Monitoring Stack - Deployment"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl not found. Please install kubectl first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ kubectl found${NC}"

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    echo -e "${RED}❌ Cannot access Kubernetes cluster${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Kubernetes cluster accessible${NC}"
echo ""

# Create monitoring namespace
echo "Creating monitoring namespace..."
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
echo -e "${GREEN}✅ Namespace created/verified${NC}"
echo ""

# Apply ConfigMaps
echo "Applying Prometheus configuration..."
kubectl create configmap prometheus-config \
    --from-file=k8s/monitoring/prometheus-config.yaml \
    --namespace=monitoring \
    --dry-run=client -o yaml | kubectl apply -f -

kubectl create configmap prometheus-rules \
    --from-file=k8s/monitoring/prometheus-rules.yaml \
    --namespace=monitoring \
    --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✅ Prometheus configuration applied${NC}"

echo "Applying Loki configuration..."
kubectl create configmap loki-config \
    --from-file=k8s/monitoring/loki-config.yaml \
    --namespace=monitoring \
    --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✅ Loki configuration applied${NC}"

echo "Applying Grafana dashboards..."
kubectl create configmap grafana-dashboards \
    --from-file=k8s/monitoring/grafana-dashboards/ \
    --namespace=monitoring \
    --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✅ Grafana dashboards applied${NC}"
echo ""

# Deploy Prometheus
echo "Deploying Prometheus..."
cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prometheus
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: prometheus
  template:
    metadata:
      labels:
        app: prometheus
    spec:
      containers:
      - name: prometheus
        image: prom/prometheus:latest
        args:
          - '--config.file=/etc/prometheus/prometheus.yml'
          - '--storage.tsdb.path=/prometheus'
          - '--web.console.libraries=/usr/share/prometheus/console_libraries'
          - '--web.console.templates=/usr/share/prometheus/consoles'
        ports:
        - containerPort: 9090
        volumeMounts:
        - name: prometheus-config
          mountPath: /etc/prometheus/prometheus.yml
          subPath: prometheus-config.yaml
        - name: prometheus-rules
          mountPath: /etc/prometheus/rules/rules.yml
          subPath: prometheus-rules.yaml
        - name: prometheus-storage
          mountPath: /prometheus
      volumes:
      - name: prometheus-config
        configMap:
          name: prometheus-config
      - name: prometheus-rules
        configMap:
          name: prometheus-rules
      - name: prometheus-storage
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: prometheus
  namespace: monitoring
spec:
  type: ClusterIP
  ports:
  - port: 9090
    targetPort: 9090
  selector:
    app: prometheus
EOF

echo -e "${GREEN}✅ Prometheus deployed${NC}"

# Deploy Grafana
echo "Deploying Grafana..."
cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: grafana
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: grafana
  template:
    metadata:
      labels:
        app: grafana
    spec:
      containers:
      - name: grafana
        image: grafana/grafana:latest
        ports:
        - containerPort: 3000
        env:
        - name: GF_SECURITY_ADMIN_PASSWORD
          value: "admin"
        - name: GF_SECURITY_ADMIN_USER
          value: "admin"
        volumeMounts:
        - name: grafana-storage
          mountPath: /var/lib/grafana
        - name: grafana-dashboards
          mountPath: /etc/grafana/provisioning/dashboards
      volumes:
      - name: grafana-storage
        emptyDir: {}
      - name: grafana-dashboards
        configMap:
          name: grafana-dashboards
---
apiVersion: v1
kind: Service
metadata:
  name: grafana
  namespace: monitoring
spec:
  type: ClusterIP
  ports:
  - port: 3000
    targetPort: 3000
  selector:
    app: grafana
EOF

echo -e "${GREEN}✅ Grafana deployed${NC}"

# Deploy Loki
echo "Deploying Loki..."
cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: loki
  namespace: monitoring
spec:
  replicas: 1
  selector:
    matchLabels:
      app: loki
  template:
    metadata:
      labels:
        app: loki
    spec:
      containers:
      - name: loki
        image: grafana/loki:latest
        args:
          - '-config.file=/etc/loki/loki.yaml'
        ports:
        - containerPort: 3100
        volumeMounts:
        - name: loki-config
          mountPath: /etc/loki/loki.yaml
          subPath: loki-config.yaml
        - name: loki-storage
          mountPath: /tmp/loki
      volumes:
      - name: loki-config
        configMap:
          name: loki-config
      - name: loki-storage
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: loki
  namespace: monitoring
spec:
  type: ClusterIP
  ports:
  - port: 3100
    targetPort: 3100
  selector:
    app: loki
EOF

echo -e "${GREEN}✅ Loki deployed${NC}"
echo ""

# Wait for pods to be ready
echo "Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app=prometheus -n monitoring --timeout=300s
kubectl wait --for=condition=ready pod -l app=grafana -n monitoring --timeout=300s
kubectl wait --for=condition=ready pod -l app=loki -n monitoring --timeout=300s

echo -e "${GREEN}✅ All pods ready${NC}"
echo ""

# Display status
echo "=========================================="
echo "Deployment Status"
echo "=========================================="
kubectl get pods -n monitoring
echo ""

echo "=========================================="
echo "Access Instructions"
echo "=========================================="
echo ""
echo -e "${YELLOW}Prometheus:${NC}"
echo "  kubectl port-forward -n monitoring svc/prometheus 9090:9090"
echo "  Then open: http://localhost:9090"
echo ""
echo -e "${YELLOW}Grafana:${NC}"
echo "  kubectl port-forward -n monitoring svc/grafana 3000:3000"
echo "  Then open: http://localhost:3000"
echo "  Username: admin"
echo "  Password: admin"
echo ""
echo -e "${YELLOW}Loki:${NC}"
echo "  kubectl port-forward -n monitoring svc/loki 3100:3100"
echo "  Then open: http://localhost:3100"
echo ""
echo "=========================================="
echo -e "${GREEN}✅ Monitoring stack deployed successfully!${NC}"
echo "=========================================="

