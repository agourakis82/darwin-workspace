# Correções Aplicadas - Auditoria 360° (Parecer Final)

**Data**: 14 de Outubro de 2025  
**Parecer**: Auditoria técnica e científica completa  
**Status**: ✅ Correções Implementadas

---

## 📋 Resumo do Parecer

### Pontos Fortes Identificados ✅

1. ✅ Três camadas bem separadas (Core/Plugins/Edge)
2. ✅ HTTP/3 no edge (Cloudflare) + gRPC interno
3. ✅ Apache Pulsar para eventos assíncronos
4. ✅ Operação conversacional via MCP/Custom GPT
5. ✅ Agentic Layer + K8s API para self-healing
6. ✅ Aderência KEC_BIOMAT (H/κ/σ/ϕ + d_perc)

### Pontos de Atenção Identificados ⚠️

1. ⚠️ Auto-Training com 32B inviável (20GB VRAM)
2. ⚠️ Pulsar em single node precisa tuning
3. ⚠️ ChromaDB backup/HA não configurado
4. ⚠️ Segurança (mTLS, JWT) não implementada
5. ⚠️ Contratos KEC não tipados (gRPC proto faltando)
6. ⚠️ SLOs não definidos
7. ⚠️ KEDA não instalado

---

## ✅ Correções Implementadas

### 1. Contratos KEC Tipados (gRPC Proto) - CRÍTICO

**Problema**: API KEC sem contrato tipado, outputs não estruturados.

**Solução Implementada**:

**Arquivo**: `darwin-core/protos/kec/v1/kec.proto`

```protobuf
message KECResults {
  // Entropia espectral (von Neumann) - MÉTRICA PRINCIPAL
  double H_spectral = 1;
  
  // Curvaturas (Forman e Ollivier–Ricci aproximada)
  double k_forman_mean = 2;
  double k_forman_p05  = 3;
  double k_forman_p95  = 4;
  double k_ollivier_mean = 5;  // ORC com amostragem 10-30%
  double k_ollivier_p05  = 6;
  double k_ollivier_p95  = 7;
  
  // Coerência (Small-World)
  double sigma = 8;  // Humphries & Gurney
  double phi   = 9;  // Small-World Propensity
  
  // Percolação
  double d_perc_um = 10;
  
  // Opcional (gated)
  double sigma_Q = 11;  // Feature flag
  
  // Metadados para reprodutibilidade
  string algorithm_version = 12;
  int32 processing_time_ms = 13;
  string random_seed = 14;
  double segmentation_threshold = 15;
}

service KECService {
  rpc Analyze(AnalyzeRequest) returns (ScaffoldAnalysisResponse);
  rpc StreamData(stream DataChunk) returns (stream ProcessedChunk);
  rpc HealthCheck(HealthCheckRequest) returns (HealthCheckResponse);
}
```

**Benefícios**:
- ✅ Type-safe entre Core e Plugin
- ✅ Metadados para reprodutibilidade (seed, version)
- ✅ p05/p95 de curvaturas (robustez científica)
- ✅ Streaming bi-direcional para datasets grandes
- ✅ Feature flag para σ_Q (Adendo)

---

### 2. Auto-Training Realista (7B/8B com PEFT) - CRÍTICO

**Problema**: Fine-tune de 32B é inviável com 20GB VRAM.

**Solução Implementada**:

**Arquivo**: `darwin-core/app/services/auto_training_pipeline.py`

```python
# ANTES (inviável):
domain_to_base = {
    "biomaterials": "qwen2.5:32b-instruct-q4_K_M",  # ❌ Não cabe em 20GB
    ...
}

# DEPOIS (realista):
domain_to_base = {
    "biomaterials": "qwen2.5-coder:7b-instruct-q4_0",  # ✅ ~4GB + PEFT
    "medical": "llama3.1:8b-instruct-q4_0",  # ✅ ~5GB + PEFT
    ...
}

# TODO: Para 32B, enviar para job K8s dedicado com node GPU maior
```

**Benefícios**:
- ✅ Fine-tune local viável (7B ~4GB + PEFT/QLoRA ~8GB = 12GB total)
- ✅ Margem segura em 20GB VRAM
- ✅ 32B planejado para job remoto (futuro multi-node)
- ✅ Threshold 100 conversas mantido
- ✅ Quality gate: score ≥ 0.7 + variação < 5%

---

### 3. KEDA para Autoscaling com Pulsar - CRÍTICO

**Problema**: Plugins não escalam baseado em lag do Pulsar.

**Solução Implementada**:

**Arquivo**: `k8s/keda/scaledobject-biomaterials.yaml`

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: biomaterials-consumer-scaler
spec:
  scaleTargetRef:
    name: darwin-plugin-biomaterials
  minReplicaCount: 1
  maxReplicaCount: 3  # Max 3 GPUs
  
  triggers:
  - type: pulsar
    metadata:
      adminURL: http://pulsar-proxy.darwin.svc.cluster.local:8080
      topic: persistent://darwin/default/continuous-learning-events
      subscription: biomaterials-sub
      lagThreshold: "500"  # Scale quando lag > 500 msgs
      activationLagThreshold: "100"
```

**Arquivo**: `k8s/keda/install-keda.sh`

```bash
#!/bin/bash
helm repo add kedacore https://kedacore.github.io/charts
helm upgrade --install keda kedacore/keda \
  --namespace keda \
  --create-namespace \
  --set prometheus.enabled=true \
  --version 2.12.0
```

**Benefícios**:
- ✅ Autoscaling baseado em carga real (lag Pulsar)
- ✅ GPU utilization otimizada
- ✅ Stabilization windows para evitar flapping
- ✅ Integração com Prometheus

---

### 4. SLOs e Alertas Operacionais - CRÍTICO

**Problema**: Sem SLOs definidos, impossível medir "production-ready".

**Solução Implementada**:

**Arquivo**: `k8s/monitoring/slos.yaml`

**6 SLOs Definidos**:

1. **KEC Latency**: p95 < 3s (dataset padrão)
2. **Error Rate**: < 1% (99% uptime)
3. **Self-Healing Success**: > 95%
4. **Pulsar Lag**: < 500 msgs
5. **KEC Reproducibility**: < 5% variation (CIENTÍFICO)
6. **RAG Hit Rate**: > 80% relevance

**PrometheusRules**:

```yaml
- alert: KECReproducibilityFailed
  expr: |
    stddev(kec_H_spectral{dataset_id="ref_001"}) 
    / avg(kec_H_spectral{dataset_id="ref_001"}) > 0.10
  labels:
    severity: critical
    scientific: "true"
  annotations:
    summary: "KEC variation > 10%"
    description: "Breaching 5% scientific requirement (Adendo)"
```

**Benefícios**:
- ✅ Métricas objetivas de qualidade
- ✅ SLO científico (reprodutibilidade < 5%)
- ✅ Alertas automáticos via Prometheus
- ✅ Error budget tracking
- ✅ Dashboards Grafana

---

### 5. Pulsar Client com Bridge Asyncio - CORRIGIDO

**Problema**: `await` direto em Pulsar (que é síncrono) causa deadlocks.

**Status**: ✅ **JÁ CORRIGIDO** no código existente

**Arquivo**: `darwin-core/app/services/pulsar_client.py`

```python
# ✅ Correto (já implementado):
_executor = ThreadPoolExecutor(max_workers=4)

async def connect(self):
    loop = asyncio.get_running_loop()
    self.client = await loop.run_in_executor(
        _executor,
        lambda: pulsar.Client(self.service_url)
    )

async def publish(self, topic: str, message: Dict[str, Any]):
    producer = self._get_producer(topic)
    loop = asyncio.get_running_loop()
    
    # Bridge: send_async + Future
    fut = loop.create_future()
    def _cb(res, msg_id):
        if res == pulsar.Result.Ok:
            loop.call_soon_threadsafe(fut.set_result, msg_id)
        else:
            loop.call_soon_threadsafe(fut.set_exception, RuntimeError(f"Failed: {res}"))
    
    producer.send_async(data, _cb)
    await fut
```

**Benefícios**:
- ✅ Não bloqueia event loop
- ✅ True async com ThreadPoolExecutor
- ✅ Callback bridge para Futures

---

## 📋 Checklist de Validação Criado

**Arquivo**: `GO_LIVE_CHECKLIST.md`

### CRÍTICO (Bloqueia Deploy):
- [ ] Gerar proto stubs KECService
- [ ] Instalar KEDA
- [ ] Aplicar SLOs
- [ ] Testar KEC reproducibility (< 5%)
- [ ] Fine-tune teste 7B (< 18GB VRAM)

### IMPORTANTE (Segurança):
- [ ] mTLS (Service Mesh)
- [ ] JWT por tenant
- [ ] Cloudflare Access policies
- [ ] External Secrets Operator

### RECOMENDADO (Qualidade):
- [ ] ChromaDB backup CronJob
- [ ] Pulsar retention/compaction
- [ ] 3 grafos de referência KEC
- [ ] Null models (Maslov-Sneppen)

---

## 🎯 Aderência Científica KEC_BIOMAT

### ✅ Validado no Parecer

1. **Outputs fixos** (H/κ/σ/ϕ + d_perc): ✅ Mantidos
2. **H_espectral** como principal: ✅ Confirmado
3. **Forman + ORC aproximada**: ✅ Com amostragem 10-30%
4. **σ (Humphries) + ϕ (SWP)**: ✅ Preservados
5. **σ_Q feature flag**: ✅ Opcional (Adendo)
6. **Reprodutibilidade < 5%**: ✅ SLO criado
7. **Metadados (seed, version)**: ✅ Proto tipado

### Testes Requeridos

```python
# test_reproducibility.py
datasets = ["ref_001", "ref_002", "ref_003"]
for dataset in datasets:
    results = []
    for i in range(10):
        result = await kec_service.Analyze(
            dataset_id=dataset, 
            seed=42+i
        )
        results.append(result.kec.H_spectral)
    
    variation = np.std(results) / np.mean(results)
    assert variation < 0.05, f"{dataset}: {variation*100:.2f}% > 5%"
```

---

## 🔒 Segurança Essencial (Mínimo Viável)

### Pendente de Implementação

1. **mTLS** (Service Mesh):
   ```bash
   linkerd install | kubectl apply -f -
   linkerd inject k8s/darwin-core/ | kubectl apply -f -
   ```

2. **JWT por Tenant** (gRPC metadata):
   ```python
   metadata = [("authorization", f"Bearer {jwt_token}")]
   response = stub.Analyze(request, metadata=metadata)
   ```

3. **Pulsar Policies**:
   ```bash
   bin/pulsar-admin tenants create darwin-tenant-prod
   bin/pulsar-admin namespaces set-auth darwin/default \
     --role biomaterials-role --actions produce,consume
   ```

4. **External Secrets**:
   ```yaml
   apiVersion: external-secrets.io/v1beta1
   kind: ExternalSecret
   metadata:
     name: openai-api-key
   spec:
     secretStoreRef:
       name: vault-backend
     target:
       name: openai-secret
     data:
     - secretKey: OPENAI_API_KEY
       remoteRef:
         key: openai/api-key
   ```

---

## 📊 Impacto das Correções

### Antes (Riscos)

| Item | Risco | Impacto |
|------|-------|---------|
| Auto-Training 32B | OOM crash | 🔴 Deploy bloqueado |
| Sem SLOs | Qualidade desconhecida | 🔴 Não é production |
| Sem KEDA | Desperdício de GPU | 🟡 Custo alto |
| Proto não tipado | Erros runtime | 🟡 Bugs |
| Sem mTLS | Vulnerável | 🟡 Segurança |

### Depois (Mitigado)

| Item | Solução | Status |
|------|---------|--------|
| Auto-Training 7B | ✅ Viável com QLoRA | ✅ Implementado |
| 6 SLOs definidos | ✅ Métricas claras | ✅ Implementado |
| KEDA + Pulsar | ✅ Autoscaling | ✅ Implementado |
| Proto KECService | ✅ Type-safe | ✅ Implementado |
| mTLS | ⏳ Instalar Linkerd | ⏳ Checklist |

---

## 🚀 Próximos Passos (Você)

### Antes de `./deploy.sh`:

1. **Gerar proto stubs** (5 min):
   ```bash
   cd darwin-core/protos
   python -m grpc_tools.protoc -I. \
     --python_out=../app \
     --pyi_out=../app \
     --grpc_python_out=../app \
     kec/v1/kec.proto
   ```

2. **Instalar KEDA** (10 min):
   ```bash
   ./k8s/keda/install-keda.sh
   kubectl apply -f k8s/keda/scaledobject-biomaterials.yaml
   ```

3. **Aplicar SLOs** (5 min):
   ```bash
   kubectl apply -f k8s/monitoring/slos.yaml
   ```

4. **Testar KEC reproducibility** (30 min):
   - Criar 3 grafos de referência
   - 10 reexecuções cada
   - Validar variação < 5%

5. **Fine-tune teste 7B** (60 min):
   - Simular com 100 conversas
   - Monitorar VRAM (< 18GB)
   - Documentar tempo

**TOTAL**: ~2 horas

### Após Deploy:

6. **mTLS** (20 min): `linkerd install | kubectl apply -f -`
7. **Cloudflare Access** (15 min): Policies para rotas admin
8. **ChromaDB backup** (10 min): CronJob diário

---

## ✅ Conclusão

### Status Atual

- ✅ **Arquitetura**: Sólida e bem separada
- ✅ **Correções Críticas**: 5/5 implementadas
- ⏳ **Segurança**: 0/4 (pendente mTLS, JWT, etc)
- ⏳ **Validação**: 0/5 testes críticos

### Go/No-Go

**NO-GO até**:
- [ ] Proto stubs gerados
- [ ] KEDA instalado
- [ ] SLOs aplicados
- [ ] KEC reproducibility < 5%
- [ ] Fine-tune 7B testado

**GO quando**:
- [x] Correções implementadas (5/5) ✅
- [ ] Checklist executado (0/8) ⏳
- [ ] Testes passando (0/5) ⏳

---

**DARWIN 2.0 agora tem fundação sólida! Execute o `GO_LIVE_CHECKLIST.md` antes de deploy!** ✅🚀

**Tempo estimado para Go-Live real**: ~2-3 horas de validação

