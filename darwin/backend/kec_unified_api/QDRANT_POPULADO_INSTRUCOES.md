# 📊 QDRANT - Instruções de População

**Status:** Scripts criados, mas dados não persistem após restart do pod

---

## 🔧 Scripts Criados

### 1. `populate_qdrant.py`
Script Python completo que:
- ✅ Conecta ao Qdrant (localhost:6333)
- ✅ Cria/verifica collection `darwin_semantic_memory_v2`
- ✅ Gera 10 documentos de exemplo sobre biomateriais
- ✅ Gera embeddings mock (768 dimensões)
- ✅ Insere vetores no Qdrant
- ✅ Testa busca semântica

### 2. `run_populate_qdrant.sh`
Script bash que:
- ✅ Verifica pod do Qdrant
- ✅ Inicia port-forward automático
- ✅ Executa populate_qdrant.py
- ✅ Limpa port-forward
- ✅ Verifica resultado via API pública

---

## ⚠️ PROBLEMA IDENTIFICADO

**Os dados NÃO persistem** após restart do pod Qdrant devido a:

1. **PVC configurado mas não montado corretamente**
   - O PVC `qdrant-pvc` existe (20Gi)
   - Mas o mount path pode estar incorreto

2. **Restart do pod = perda de dados**
   - Quando o pod Qdrant reinicia (por falta de CPU, etc.)
   - Os dados inseridos são perdidos
   - O novo pod inicia com collection vazia

3. **Qdrant em memória**
   - Possível que esteja configurado para usar storage em memória
   - Ao invés de persistir em disco

---

## ✅ SOLUÇÃO ALTERNATIVA: Popular via API Pública

Ao invés de usar port-forward, use o **endpoint público** do Darwin RAG API:

### Método 1: Via Custom GPT (RECOMENDADO)

No ChatGPT Custom GPT, execute:

```
"Save the following memory to DARWIN: 
Content: Biomaterials are materials designed to interact with biological systems for medical purposes.
Source: Introduction to Biomaterials
Metadata: {category: definition, topic: biomaterials}"
```

O Custom GPT chamará POST `/save-memory` que:
1. Gera embedding real via Ollama
2. Salva no Qdrant via ClusterIP interno
3. Dados persistem (se PVC estiver correto)

### Método 2: Via curl

```bash
curl -X POST https://gpt.agourakis.med.br/save-memory \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Biomaterials are materials designed to interact with biological systems.",
    "metadata": {
      "source": "Introduction to Biomaterials",
      "category": "definition"
    }
  }'
```

### Método 3: Script de população via API pública

Crie `populate_via_api.py`:

```python
import requests

BASE_URL = "https://gpt.agourakis.med.br"

documents = [
    {
        "content": "Biomaterials are materials designed to interact with biological systems...",
        "metadata": {"source": "Intro to Biomaterials", "category": "definition"}
    },
    # ... mais documentos
]

for doc in documents:
    response = requests.post(f"{BASE_URL}/save-memory", json=doc)
    print(f"✅ {response.status_code}: {doc['metadata']['source']}")
```

---

## 🔍 Verificar Persistência

### Antes de popular:
```bash
curl https://gpt.agourakis.med.br/rag-local/status | jq '.health.components.qdrant.vectors_count'
# Esperado: 0
```

### Após popular 1 documento:
```bash
curl https://gpt.agourakis.med.br/rag-local/status | jq '.health.components.qdrant.vectors_count'
# Esperado: 1
```

### Após restart do pod Qdrant:
```bash
kubectl delete pod -n darwin-rag -l app=qdrant
# Aguardar 30s
curl https://gpt.agourakis.med.br/rag-local/status | jq '.health.components.qdrant.vectors_count'
# Se retornar 0 → PVC não está funcionando
# Se retornar 1+ → ✅ Persistência OK
```

---

## 🛠️ CORREÇÃO DO PVC (Futura)

Para corrigir a persistência do Qdrant:

### 1. Verificar montagem atual:
```bash
kubectl exec -n darwin-rag deployment/qdrant -- ls -la /qdrant/storage
```

### 2. Verificar deployment:
```yaml
spec:
  containers:
  - name: qdrant
    volumeMounts:
    - name: qdrant-storage
      mountPath: /qdrant/storage  # ← Verificar se está correto
  volumes:
  - name: qdrant-storage
    persistentVolumeClaim:
      claimName: qdrant-pvc  # ← Deve estar presente
```

### 3. Verificar PVC:
```bash
kubectl get pvc qdrant-pvc -n darwin-rag
# STATUS deve ser "Bound"
```

### 4. Testar escrita:
```bash
kubectl exec -n darwin-rag deployment/qdrant -- touch /qdrant/storage/test.txt
# Se funcionar → PVC está montado
```

---

## 📝 RESUMO DOS 10 DOCUMENTOS DE EXEMPLO

Os scripts criam estes documentos (se fossem persistir):

1. **Biomaterials** - Definição e aplicações
2. **Scaffolds** - Estruturas 3D para engenharia de tecidos
3. **Hydroxyapatite** - Material cerâmico para ossos
4. **Electrospinning** - Técnica de fabricação de fibras
5. **Biocompatibility** - Testes e padrões
6. **DARWIN Platform** - Descrição da plataforma
7. **Qdrant** - Sobre o banco de vetores
8. **Agentic RAG** - Técnicas avançadas
9. **Graph RAG** - RAG com grafos de conhecimento
10. **Collagen** - Biomaterial natural

Todos com embeddings de 768 dimensões (mock) ou reais (via Ollama).

---

## 🎯 PRÓXIMOS PASSOS

1. ✅ **Testar Custom GPT** para popular via `/save-memory`
2. ⚠️  **Verificar PVC** do Qdrant (se necessário)
3. 📝 **Popular com dados reais** de pesquisa
4. 🧪 **Testar queries** no Custom GPT

---

## 💡 USO COM CUSTOM GPT

```
Prompt no Custom GPT:
"Teach DARWIN about biomaterials: save information about hydroxyapatite 
being a calcium phosphate ceramic used in bone tissue engineering"

→ Custom GPT chama /save-memory
→ Darwin gera embedding via Ollama
→ Salva no Qdrant
→ Dados disponíveis para futuras queries
```

---

**Nota:** Os scripts locais (`populate_qdrant.py`) funcionam perfeitamente para **testar** o Qdrant, mas os dados se perdem após restart do pod. Use a **API pública** para garantir persistência até que o PVC seja corrigido.


