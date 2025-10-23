# 🎯 Próximos Passos - RAG++ DARWIN

## 1️⃣ TESTAR AGORA (5 minutos)

### Verificar serviços rodando
```bash
# Qdrant
docker ps | grep qdrant
# Se não estiver: docker run -d -p 6333:6333 qdrant/qdrant

# Ollama
curl http://localhost:11434/api/tags
# Se não estiver: ollama serve

# Modelos
ollama list | grep qwen2.5-coder
# Se não tiver: ollama pull qwen2.5-coder:7b
```

### Executar teste rápido
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Rodar teste
python3 test_ultimate_rag_quick.py
```

**Resultado esperado:**
```
✅ Imports OK
✅ Initialization OK
✅ Health check OK
   - Ollama: True
   - Qdrant: True
   - Vectors: 0 (ou número de docs existentes)
✅ Document indexed: mem_xxx
✅ Query OK
   - Confidence: 0.85
   - Sources: 3
   - Latency: 1847ms
```

---

## 2️⃣ TESTAR MCP ENDPOINT (5 minutos)

### Subir backend (se não estiver rodando)
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Método 1: Direto
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8091 --reload

# Método 2: Script (se houver)
./start.sh
```

### Testar endpoints
```bash
# 1. Status geral
curl http://localhost:8091/api/v1/mcp/status

# 2. Status RAG Local
curl http://localhost:8091/api/v1/mcp/rag-local/status

# 3. Query
curl -X POST http://localhost:8091/api/v1/mcp/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{
    "query": "PCL scaffold porosity",
    "limit": 5
  }'
```

---

## 3️⃣ POPULAR QDRANT (15 minutos)

### Script de indexação em lote
```python
# index_initial_documents.py
import asyncio
from app.services.ultimate_rag_local import get_ultimate_rag_local

INITIAL_DOCUMENTS = [
    {
        "content": "PCL scaffolds with 80-85% porosity show optimal cell proliferation...",
        "metadata": {"title": "PCL Porosity Study", "domain": "biomaterials"}
    },
    {
        "content": "PBPK models require validation with independent test sets...",
        "metadata": {"title": "PBPK Validation", "domain": "pharmacology"}
    },
    # Adicione mais documentos aqui
]

async def index_all():
    rag = await get_ultimate_rag_local()
    
    for doc in INITIAL_DOCUMENTS:
        doc_id = await rag.index_document(doc["content"], doc["metadata"])
        print(f"✅ Indexed: {doc_id}")

asyncio.run(index_all())
```

---

## 4️⃣ CONFIGURAR CUSTOM GPT (10 minutos)

### Passos:
1. Vá para https://chat.openai.com/gpts/editor
2. Clique em **"Create a GPT"**
3. Configure conforme `CUSTOM_GPT_SETUP_GUIDE.md`
4. Importe schema: `CUSTOM_GPT_ACTIONS_RAG_LOCAL.json`
5. Teste com: "Search my memories about PCL"

**Resultado esperado:**
- Custom GPT chama `darwinSearchMemory`
- Retorna documentos + resposta gerada
- Cita fontes corretamente

---

## 5️⃣ CONFIGURAR CLAUDE DESKTOP (10 minutos)

### Editar config
```bash
# Windows
notepad %APPDATA%\Claude\claude_desktop_config.json

# Linux/Mac
nano ~/.config/Claude/claude_desktop_config.json
```

### Adicionar:
```json
{
  "mcpServers": {
    "darwin-rag-local": {
      "command": "python",
      "args": [
        "/path/to/darwin-mcp-connector.py"
      ],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091",
        "QDRANT_URL": "localhost",
        "QDRANT_PORT": "6333",
        "OLLAMA_URL": "http://localhost:11434"
      }
    }
  }
}
```

### Reiniciar Claude Desktop

---

## 6️⃣ BENCHMARK PERFORMANCE (15 minutos)

### Script de benchmark
```python
# benchmark_rag_local.py
import asyncio
import time
from app.services.ultimate_rag_local import get_ultimate_rag_local
from app.models.rag_models import UnifiedRAGRequest

TEST_QUERIES = [
    "What is PCL scaffold porosity?",
    "How does PBPK validation work?",
    "Explain tissue engineering principles",
    # ... mais queries
]

async def benchmark():
    rag = await get_ultimate_rag_local()
    
    latencies = []
    confidences = []
    
    for query in TEST_QUERIES:
        start = time.time()
        
        request = UnifiedRAGRequest(query=query, top_k=5, include_sources=True)
        response = await rag.unified_query(request)
        
        latency = (time.time() - start) * 1000
        latencies.append(latency)
        confidences.append(response.confidence_score)
        
        print(f"Query: {query[:50]}...")
        print(f"  Latency: {latency:.0f}ms")
        print(f"  Confidence: {response.confidence_score:.2f}")
    
    print(f"\nAVERAGES:")
    print(f"  Latency: {sum(latencies)/len(latencies):.0f}ms")
    print(f"  Confidence: {sum(confidences)/len(confidences):.2f}")

asyncio.run(benchmark())
```

---

## 7️⃣ MIGRAR DADOS ANTIGOS (se necessário)

### Se tiver dados em Qdrant
```python
# migrate_qdrant_to_qdrant.py
import asyncio
import qdrant
from app.services.ultimate_rag_local import get_ultimate_rag_local

async def migrate():
    # Connect to Qdrant
    chroma = qdrant.HttpClient(host="localhost", port=8001)
    collection = chroma.get_collection("darwin_memories")
    
    # Get all documents
    results = collection.get()
    
    # Connect to RAG Local (Qdrant)
    rag = await get_ultimate_rag_local()
    
    # Index all
    for i, (doc, meta) in enumerate(zip(results['documents'], results['metadatas'])):
        doc_id = await rag.index_document(doc, meta)
        print(f"✅ Migrated {i+1}/{len(results['documents'])}: {doc_id}")
    
    print(f"\n🎉 Migrated {len(results['documents'])} documents!")

asyncio.run(migrate())
```

---

## 8️⃣ FINE-TUNE OLLAMA (opcional, 30+ minutos)

### Criar Modelfile para domínio específico
```
# biomaterials.Modelfile
FROM qwen2.5-coder:7b

SYSTEM """
You are a biomaterials research expert specializing in:
- PCL, PLGA, PLA scaffolds
- Porosity and mechanical properties
- Tissue engineering
- KEC metrics (curvature, entropy, coherence)

Always cite sources and use technical terminology.
"""

PARAMETER temperature 0.2
PARAMETER top_p 0.9
```

### Criar modelo
```bash
ollama create darwin-biomaterials -f biomaterials.Modelfile
```

### Atualizar config
```python
# Em LocalRAGConfig
generation_model = "darwin-biomaterials"  # em vez de qwen2.5-coder:7b
```

---

## 9️⃣ MONITORAMENTO CONTÍNUO

### Script de health check periódico
```python
# health_monitor.py
import asyncio
import time
from app.services.ultimate_rag_local import get_ultimate_rag_local

async def monitor():
    while True:
        try:
            rag = await get_ultimate_rag_local()
            health = await rag.get_health_status()
            
            print(f"[{time.strftime('%H:%M:%S')}] Health:")
            print(f"  Ollama: {'✅' if health['components']['ollama']['healthy'] else '❌'}")
            print(f"  Qdrant: {'✅' if health['components']['qdrant']['healthy'] else '❌'}")
            print(f"  Vectors: {health['components']['qdrant'].get('vectors_count', 0)}")
            
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] ❌ Error: {e}")
        
        await asyncio.sleep(60)  # Check every minute

asyncio.run(monitor())
```

---

## 🔟 INTEGRAÇÃO COM PBPK (conectar tudo!)

### Usar RAG Local para buscar dados PBPK
```python
# pbpk_with_rag.py
from app.services.ultimate_rag_local import get_ultimate_rag_local
from app.models.rag_models import UnifiedRAGRequest

async def pbpk_query_with_rag(drug_name: str):
    """
    Busca informações de PBPK usando RAG Local
    """
    rag = await get_ultimate_rag_local()
    
    request = UnifiedRAGRequest(
        query=f"PBPK parameters for {drug_name}",
        domain="pharmacology",
        top_k=5,
        include_sources=True
    )
    
    response = await rag.unified_query(request)
    
    return {
        "drug": drug_name,
        "pbpk_info": response.answer,
        "confidence": response.confidence_score,
        "sources": response.sources
    }
```

---

## 📋 CHECKLIST FINAL

### Antes de considerar 100% completo:
- [ ] Qdrant rodando e acessível
- [ ] Ollama rodando com modelo qwen2.5-coder:7b
- [ ] Backend FastAPI rodando
- [ ] Teste rápido (`test_ultimate_rag_quick.py`) passa
- [ ] MCP endpoints respondem corretamente
- [ ] Custom GPT configurado e testado
- [ ] Claude Desktop MCP configurado (opcional)
- [ ] Pelo menos 10 documentos indexados no Qdrant
- [ ] Benchmark mostra latência < 3s
- [ ] Confidence média > 0.75
- [ ] Documentação completa e atualizada

---

## 🎯 SUCESSO SIGNIFICA:

1. **Query no Custom GPT:**
   - User: "What do I know about PCL scaffolds?"
   - GPT chama `darwinSearchMemory`
   - Retorna resposta gerada + sources
   - Latência < 3s
   - Confidence > 0.8

2. **Query via API:**
   ```bash
   curl -X POST http://localhost:8091/api/v1/mcp/darwinSearchMemory \
     -d '{"query": "PCL scaffold porosity", "limit": 5}'
   ```
   - Status 200
   - `"engine": "ultimate_rag_local_qdrant"`
   - `"answer"` presente
   - `"confidence"` > 0.8

3. **Health Check:**
   ```bash
   curl http://localhost:8091/api/v1/mcp/rag-local/status
   ```
   - `"available": true`
   - `"ollama.healthy": true`
   - `"qdrant.healthy": true`
   - `"vectors_count" > 0`

---

**COMECE POR:** Teste rápido (`test_ultimate_rag_quick.py`)  
**TEMPO ESTIMADO TOTAL:** 1-2 horas  
**BLOQUEADORES:** Qdrant e Ollama precisam estar instalados e rodando




