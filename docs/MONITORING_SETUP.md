# 📊 Monitoring Setup - Darwin Core

## Visão Geral

O Darwin Core utiliza um stack completo de monitoring com:

- **Prometheus**: Coleta de métricas
- **Grafana**: Visualização e dashboards
- **Loki**: Agregação de logs (opcional)

## 🚀 Deploy Rápido

### 1. Deploy do Stack Completo

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./scripts/deploy-monitoring.sh
```

### 2. Acesso aos Serviços

#### Prometheus

```bash
kubectl port-forward -n monitoring svc/prometheus 9090:9090
```

Acesse: http://localhost:9090

**Principais queries**:
- Total de requests: `rate(http_requests_total{namespace="darwin"}[5m])`
- Response time p95: `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{namespace="darwin"}[5m]))`
- Error rate: `rate(http_requests_total{namespace="darwin",status=~"5.."}[5m])`

#### Grafana

```bash
kubectl port-forward -n monitoring svc/grafana 3000:3000
```

Acesse: http://localhost:3000
- **User**: `admin`
- **Password**: `darwin123` (⚠️ **mudar em produção!**)

#### Loki (logs)

```bash
kubectl port-forward -n monitoring svc/loki 3100:3100
```

Acesse: http://localhost:3100/ready

## 📈 Dashboards Grafana

### Dashboard: Darwin Core - Metrics

O dashboard padrão inclui:

1. **Request Rate**: Taxa de requisições por endpoint
2. **Response Time (p95)**: Latência no percentil 95
3. **Error Rate**: Taxa de erros 5xx
4. **Memory Usage**: Uso de memória por pod
5. **CPU Usage**: Uso de CPU por pod
6. **Active Connections**: Conexões ativas

### Importar Dashboards Adicionais

```bash
# Dashboard Kubernetes Cluster Monitoring
# ID: 315
# https://grafana.com/grafana/dashboards/315

# Dashboard Kubernetes Pod Monitoring
# ID: 6417
# https://grafana.com/grafana/dashboards/6417
```

No Grafana: **+ > Import > Enter ID**

## 🔍 Métricas Expostas pelo Darwin Core

### HTTP Metrics (via FastAPI Instrumentator)

```python
# Total de requests
http_requests_total{method="GET",path="/api/v1/health",status="200"}

# Duração de requests (histogram)
http_request_duration_seconds_bucket{le="0.1"}
http_request_duration_seconds_bucket{le="0.5"}
http_request_duration_seconds_bucket{le="1.0"}

# Tamanho de requests/responses
http_request_size_bytes
http_response_size_bytes
```

### Application Metrics (custom)

```python
# Operações Darwin específicas
darwin_rag_queries_total
darwin_kec_analyses_total
darwin_eeg_predictions_total

# Cache hits/misses
darwin_cache_hits_total
darwin_cache_misses_total

# Duração de operações específicas
darwin_operation_duration_seconds{operation="rag_query"}
darwin_operation_duration_seconds{operation="kec_analysis"}
```

### System Metrics (Python)

```python
# Processo
process_resident_memory_bytes
process_virtual_memory_bytes
process_cpu_seconds_total
process_open_fds

# Python GC
python_gc_objects_collected_total
python_gc_collections_total
```

## ⚙️ Configuração Avançada

### 1. Persistent Storage para Prometheus

```yaml
# k8s/monitoring/prometheus-pvc.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: prometheus-storage
  namespace: monitoring
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: local-path
  resources:
    requests:
      storage: 50Gi
```

Aplicar no deployment:
```yaml
volumes:
  - name: storage
    persistentVolumeClaim:
      claimName: prometheus-storage
```

### 2. Alertas no Prometheus

Criar `k8s/monitoring/prometheus-rules.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-rules
  namespace: monitoring
data:
  alerts.yml: |
    groups:
      - name: darwin_core
        interval: 30s
        rules:
          # Alta taxa de erro
          - alert: HighErrorRate
            expr: rate(http_requests_total{namespace="darwin",status=~"5.."}[5m]) > 0.05
            for: 5m
            labels:
              severity: critical
            annotations:
              summary: "Alta taxa de erro no Darwin Core"
              description: "{{ $value }}% de requests retornando 5xx"
          
          # Alto uso de memória
          - alert: HighMemoryUsage
            expr: process_resident_memory_bytes{namespace="darwin"} > 14e9
            for: 5m
            labels:
              severity: warning
            annotations:
              summary: "Alto uso de memória"
              description: "Pod {{ $labels.pod }} usando {{ humanize $value }} bytes"
          
          # Pod down
          - alert: PodDown
            expr: up{namespace="darwin",job="darwin-core"} == 0
            for: 2m
            labels:
              severity: critical
            annotations:
              summary: "Pod Darwin Core está down"
```

### 3. Integração com Slack/Discord

```yaml
# alertmanager.yaml
global:
  slack_api_url: 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL'

route:
  receiver: 'slack-notifications'
  group_by: ['alertname', 'cluster', 'service']

receivers:
  - name: 'slack-notifications'
    slack_configs:
      - channel: '#darwin-alerts'
        title: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

## 🔧 ServiceMonitor (Prometheus Operator)

Se usar Prometheus Operator, o Darwin Core Helm chart já inclui um ServiceMonitor:

```yaml
# helm/darwin-core/values.yaml
serviceMonitor:
  enabled: true
  namespace: monitoring
  interval: 30s
  scrapeTimeout: 10s
```

Deploy:
```bash
helm upgrade darwin-prod ./helm/darwin-core \
  -f ./helm/darwin-core/values-prod.yaml \
  --set serviceMonitor.enabled=true
```

## 📝 Logs com Loki

### Query de Logs no Grafana

1. Adicionar Loki como datasource (já configurado)
2. Explore > Selecionar "Loki"
3. Queries exemplo:

```logql
# Todos os logs do Darwin Core
{namespace="darwin", app="darwin-core"}

# Apenas erros
{namespace="darwin"} |= "ERROR"

# Logs de um endpoint específico
{namespace="darwin"} |= "/api/v1/gpt/analyze"

# Rate de logs de erro
rate({namespace="darwin"} |= "ERROR" [5m])
```

### Instalar Promtail (log shipper)

```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

helm install promtail grafana/promtail \
  --namespace monitoring \
  --set config.lokiAddress=http://loki:3100/loki/api/v1/push
```

## 🎯 Métricas-chave para Darwin Core

### SLIs (Service Level Indicators)

| Métrica | Target | Query |
|---------|--------|-------|
| Availability | 99.5% | `up{job="darwin-core"}` |
| Latency (p95) | < 500ms | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))` |
| Error Rate | < 1% | `rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])` |
| Throughput | - | `rate(http_requests_total[5m])` |

### Alertas Recomendados

1. **Critical**:
   - Pod down por > 2min
   - Error rate > 5% por > 5min
   - Memória > 90% por > 5min

2. **Warning**:
   - Latency p95 > 1s por > 5min
   - CPU > 80% por > 10min
   - Disk > 80%

## 🧪 Testes

### 1. Verificar se métricas estão sendo coletadas

```bash
# Port-forward Darwin Core
kubectl port-forward -n darwin svc/darwin-core 8090:8090 &

# Ver métricas raw
curl http://localhost:8090/metrics

# Verificar no Prometheus
# Prometheus UI > Status > Targets
# Procurar por "darwin-core" (deve estar UP)
```

### 2. Gerar tráfego para teste

```bash
# Instalar hey (load testing)
go install github.com/rakyll/hey@latest

# Gerar requests
hey -n 1000 -c 10 http://localhost:8090/health

# Ver métricas no Grafana
```

## 📚 Recursos Adicionais

- [Prometheus Docs](https://prometheus.io/docs/)
- [Grafana Docs](https://grafana.com/docs/)
- [FastAPI Instrumentator](https://github.com/trallnag/prometheus-fastapi-instrumentator)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/naming/)

## ✅ Checklist

- [ ] Stack de monitoring deployado
- [ ] Prometheus coletando métricas do Darwin Core
- [ ] Grafana acessível com dashboard Darwin Core
- [ ] Loki configurado (opcional)
- [ ] Alertas configurados (recomendado para prod)
- [ ] Persistent storage configurado (recomendado para prod)
- [ ] ServiceMonitor ativo (se usando Prometheus Operator)

---

**Última atualização**: 2025-10-27  
**Versão**: 2025.1.0

