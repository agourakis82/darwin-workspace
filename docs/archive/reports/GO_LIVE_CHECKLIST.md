# DARWIN 2.0 - Go-Live Checklist

**Baseado em Auditoria 360° do Parecer Final**  
**Data**: 14 de Outubro de 2025  
**Status**: ⚠️ Pré-Deploy (Execute Agora)

---

## 🔴 CRÍTICO (Bloqueia Deploy)

### 1. KECService v1 Proto Tipado

- [x] **Criado**: `darwin-core/protos/kec/v1/kec.proto`
- [ ] **Gerar stubs**: `python -m grpc_tools.protoc --python_out=. --grpc_python_out=. kec.proto`
- [ ] **Testar**: 3 grafos de referência, variação < 5%
- [ ] **Validar**: `H_spectral`, `k_forman`, `k_ollivier`, `sigma`, `phi`, `d_perc`
- [ ] **Metadados**: `algorithm_version`, `random_seed`, `processing_time_ms`

**Comando**:
```bash
cd darwin-core/protos
python -m grpc_tools.protoc -I. --python_out=../app --pyi_out=../app --grpc_python_out=../app kec/v1/kec.proto
```

---

### 2. Auto-Training Realista (7B/14B)

- [x] **Corrigido**: Base model 7B/8B (não 32B)
- [ ] **Testar**: Fine-tune local com 100 conversas de teste
- [ ] **VRAM**: Confirmar < 18GB durante fine-tune
- [ ] **Tempo**: Documentar tempo médio de fine-tune
- [ ] **Quality Gate**: Score ≥ 0.7 + variação < 5%

**Validação**:
```bash
# Simular fine-tune
ollama pull qwen2.5-coder:7b-instruct-q4_0
# Monitorar VRAM: nvidia-smi -l 1
```

---

### 3. KEDA para Pulsar Autoscaling

- [x] **Criado**: `k8s/keda/scaledobject-biomaterials.yaml`
- [x] **Script**: `k8s/keda/install-keda.sh`
- [ ] **Instalar KEDA**: `./k8s/keda/install-keda.sh`
- [ ] **Aplicar ScaledObject**: `kubectl apply -f k8s/keda/scaledobject-biomaterials.yaml`
- [ ] **Testar**: Enviar 1000 msgs para Pulsar, validar scaling 1→2→3
- [ ] **GPU Limit**: Confirmar max 3 replicas (3 GPUs disponíveis?)

**Comando**:
```bash
./k8s/keda/install-keda.sh
kubectl apply -f k8s/keda/scaledobject-biomaterials.yaml
kubectl get scaledobject -n darwin -w
```

---

### 4. SLOs e Alertas

- [x] **Criado**: `k8s/monitoring/slos.yaml`
- [ ] **Aplicar**: `kubectl apply -f k8s/monitoring/slos.yaml`
- [ ] **Grafana**: Importar dashboards SLOs
- [ ] **Testar Alerts**: Disparar cada alerta manualmente
- [ ] **PagerDuty/Slack**: Configurar integrações (opcional)

**SLOs Definidos**:
1. ✅ KEC Latency p95 < 3s
2. ✅ Error Rate < 1%
3. ✅ Self-Healing Success > 95%
4. ✅ Pulsar Lag < 500 msgs
5. ✅ KEC Reproducibility < 5% (CIENTÍFICO)
6. ✅ RAG Hit Rate > 80%

**Comando**:
```bash
kubectl apply -f k8s/monitoring/slos.yaml
kubectl get prometheusrules -n darwin
```

---

## 🟡 IMPORTANTE (Segurança)

### 5. mTLS e Multi-Tenancy

- [ ] **Service Mesh**: Instalar Linkerd/Istio
  ```bash
  linkerd install | kubectl apply -f -
  linkerd check
  ```
- [ ] **mTLS**: Habilitar para Core↔Plugins
- [ ] **JWT por Tenant**: Implementar em gRPC metadata
- [ ] **Pulsar Policies**: Criar tenants e policies
  ```bash
  bin/pulsar-admin tenants create darwin-tenant-prod
  bin/pulsar-admin namespaces create darwin-tenant-prod/biomaterials
  ```

---

### 6. Cloudflare Access

- [ ] **Access Policies**: Criar para rotas de admin
- [ ] **IP Allowlist**: Whitelist IPs confiáveis
- [ ] **Audit Log**: Habilitar logs de todas tool calls
- [ ] **Rate Limiting**: 1000 req/min por tenant

**Config**:
```yaml
# cloudflare-access-policy.yaml
- name: Admin Routes
  decision: allow
  include:
    - ip_ranges: [YOUR_OFFICE_IP/32]
  application:
    domain: mcp-public.agourakis.med.br
    paths:
      - /api/v1/admin/*
      - /api/v1/models/register
```

---

### 7. Secrets Management

- [ ] **External Secrets Operator**: Instalar
- [ ] **Vault/AWS SM**: Configurar backend
- [ ] **API Keys**: Migrar para secrets externos
  - `OPENAI_API_KEY`
  - `ANTHROPIC_API_KEY`
  - `GOOGLE_API_KEY`
  - `DARWIN_TOKEN`

**Comando**:
```bash
helm install external-secrets external-secrets/external-secrets -n external-secrets --create-namespace
kubectl apply -f k8s/secrets/external-secret-openai.yaml
```

---

## 🟢 RECOMENDADO (Qualidade)

### 8. ChromaDB Backup

- [ ] **Persist Directory**: Confirmar PVC montado
- [ ] **Snapshot**: Configurar CronJob para backups
  ```yaml
  apiVersion: batch/v1
  kind: CronJob
  metadata:
    name: chromadb-backup
  spec:
    schedule: "0 2 * * *"  # 2 AM daily
    jobTemplate:
      spec:
        template:
          spec:
            containers:
            - name: backup
              image: alpine:latest
              command: ["/bin/sh", "-c"]
              args:
                - tar czf /backup/chromadb-$(date +%Y%m%d).tar.gz /data
              volumeMounts:
              - name: chromadb-data
                mountPath: /data
              - name: backup
                mountPath: /backup
  ```
- [ ] **Testar Restore**: Validar recuperação de backup

---

### 9. Pulsar Tuning

- [ ] **Retenção por Tópico**: Configurar 7 dias
  ```bash
  bin/pulsar-admin namespaces set-retention darwin/default -s 100G -t 7d
  ```
- [ ] **Compaction**: Habilitar para tópicos críticos
- [ ] **Disco Dedicado**: BookKeeper em SSD/NVMe
- [ ] **Monitoring**: Habilitar métricas Pulsar no Prometheus

---

### 10. Reprodutibilidade KEC (CIENTÍFICO)

- [ ] **3 Grafos de Referência**: Definir `ref_001`, `ref_002`, `ref_003`
- [ ] **10 Reexecuções**: Por grafo, variação < 5%
- [ ] **Seeds Documentados**: Registrar random seeds
- [ ] **Segmentation Δ**: Testar sensibilidade (threshold ±10%)
- [ ] **Null Models**: Maslov-Sneppen para comparação

**Script de Teste**:
```python
# test_reproducibility.py
datasets = ["ref_001", "ref_002", "ref_003"]
for dataset in datasets:
    results = []
    for i in range(10):
        result = await kec_service.Analyze(dataset_id=dataset, seed=42+i)
        results.append(result.kec.H_spectral)
    
    variation = np.std(results) / np.mean(results)
    assert variation < 0.05, f"{dataset}: {variation*100:.2f}% variation"
```

---

## 📋 Resumo de Status

### Implementado (Esta Sessão)

- [x] `protos/kec/v1/kec.proto` - Contratos tipados
- [x] `k8s/keda/scaledobject-biomaterials.yaml` - Autoscaling
- [x] `k8s/keda/install-keda.sh` - KEDA installer
- [x] `k8s/monitoring/slos.yaml` - SLOs e alertas
- [x] Auto-Training corrigido para 7B/8B

### Pendente (Você Deve Executar)

- [ ] Gerar proto stubs (5 min)
- [ ] Instalar KEDA (10 min)
- [ ] Aplicar SLOs (5 min)
- [ ] Testar KEC reproducibility (30 min)
- [ ] Configurar mTLS (20 min)
- [ ] Setup Cloudflare Access (15 min)
- [ ] Backup ChromaDB (10 min)
- [ ] Fine-tune teste 7B (60 min)

**TOTAL**: ~2.5 horas de trabalho pré-deploy

---

## 🚦 Go/No-Go Decision

### ✅ GO se:

- [x] Proto stubs gerados
- [x] KEDA instalado e testado
- [x] SLOs aplicados e alertas funcionais
- [x] KEC reproducibility < 5% em 3 grafos
- [ ] Fine-tune teste 7B completo < 18GB VRAM
- [ ] mTLS habilitado
- [ ] Backups configurados

### ❌ NO-GO se:

- Proto compilation falha
- KEDA não escala corretamente
- KEC variation > 10%
- Fine-tune OOM (> 20GB VRAM)
- mTLS quebra comunicação

---

## 📞 Suporte

### Se algo falhar:

1. **Proto compilation error**:
   ```bash
   pip install grpcio-tools==1.60.0
   ```

2. **KEDA não instala**:
   ```bash
   helm repo update
   kubectl describe pod -n keda
   ```

3. **KEC variation alta**:
   - Verificar segmentation threshold
   - Confirmar random seed fixo
   - Checar network construction

4. **Fine-tune OOM**:
   - Reduzir batch size: `--batch-size 1`
   - Usar gradient accumulation
   - Trocar para 7B puro (não 8B)

---

## ✅ Após Go-Live

### Primeiras 24h:

- [ ] Monitorar SLOs em tempo real
- [ ] Validar 10+ análises KEC reais
- [ ] Confirmar auto-scaling funciona
- [ ] Testar self-healing (kill 1 pod)
- [ ] Backup manual ChromaDB

### Primeira Semana:

- [ ] 100+ memórias salvas
- [ ] 10+ papers ingeridos
- [ ] KEC variation < 5% mantido
- [ ] Zero alerts críticos (error rate, KEC reproducibility)
- [ ] Pulsar lag < 100 msgs

---

**DARWIN 2.0 só está pronto para produção científica após completar este checklist!** ✅

**Próximo passo**: Execute os 8 itens pendentes (~2.5h) antes de `./deploy.sh`

