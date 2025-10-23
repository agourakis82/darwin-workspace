# 📚 Guia Completo: Alimentar Base de Conhecimento Darwin

## 🎯 **Visão Geral**

Darwin tem **4 sistemas** de knowledge base que você pode alimentar:

1. **RAG++** - Papers, PDFs, documentos técnicos
2. **Knowledge Graph** - Conexões interdisciplinares
3. **Scientific Discovery** - Monitoramento automático de feeds
4. **Manual Research** - Suas buscas no ChatGPT/Claude web

---

## 📖 **1. RAG++ (Papers & PDFs)**

### **Setup Inicial:**
```bash
# Criar estrutura de pastas
mkdir -p ~/darwin_knowledge/papers/{biomaterials,neuroscience,philosophy,medicine}
mkdir -p ~/darwin_knowledge/books
mkdir -p ~/darwin_knowledge/datasets
```

### **Método A: Upload em Lote (Recomendado)**

```bash
# 1. Baixar seus papers para a estrutura:
~/darwin_knowledge/papers/
  biomaterials/
    paper1_scaffolds.pdf
    paper2_porosity.pdf
  neuroscience/
    paper3_consciousness.pdf
    paper4_pcs.pdf

# 2. Rodar script de ingestão:
cd darwin/scripts
python ingest_knowledge.py ~/darwin_knowledge/papers

# Ou para um domínio específico:
python ingest_knowledge.py ~/darwin_knowledge/papers/biomaterials --domain biomaterials
```

### **Método B: Upload Manual via API**

```bash
# Upload single PDF
curl -X POST http://localhost:8091/api/v1/rag-plus/documents \
  -F "file=@paper.pdf" \
  -F "domain=biomaterials" \
  -F "metadata={\"source\":\"pubmed\",\"year\":2024}"
```

### **Testar Busca:**
```bash
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "optimal porosity for neural scaffolds",
    "domain": "biomaterials",
    "top_k": 10
  }'
```

---

## 🌐 **2. Knowledge Graph (Conexões Interdisciplinares)**

### **Adicionar Conceitos:**
```python
import requests

DARWIN = "http://localhost:8091/api/v1/knowledge-graph"

# Adicionar conceitos de diferentes domínios
concepts = [
    {"term": "scaffold_porosity", "domain": "biomaterials"},
    {"term": "small_world_networks", "domain": "complex_systems"},
    {"term": "neural_connectivity", "domain": "neuroscience"},
    {"term": "information_flow", "domain": "philosophy"}
]

for concept in concepts:
    requests.post(f"{DARWIN}/concepts", json=concept)
```

### **Criar Relações (Analogias Cross-Domain):**
```python
# Conectar conceitos de domínios diferentes
relations = [
    {
        "from": "scaffold_porosity",
        "to": "small_world_networks",
        "type": "structural_analogy",
        "strength": 0.85,
        "rationale": "Both optimize connectivity with minimal path length"
    },
    {
        "from": "neural_connectivity",
        "to": "small_world_networks",
        "type": "instance_of",
        "strength": 0.9
    }
]

for rel in relations:
    requests.post(f"{DARWIN}/relations", json=rel)
```

### **Buscar Caminhos Interdisciplinares:**
```bash
# Encontrar conexões entre biomaterials e consciousness
curl "http://localhost:8091/api/v1/knowledge-graph/paths?from=scaffold_topology&to=consciousness&max_depth=3"
```

---

## 📡 **3. Scientific Discovery (Auto-Monitoring)**

### **Configurar Feeds Automáticos:**

Edite `.env`:
```bash
# arXiv categories
ARXIV_CATEGORIES=q-bio.TO,cond-mat.soft,physics.bio-ph,cs.AI

# PubMed keywords
PUBMED_KEYWORDS=scaffold,tissue engineering,neural regeneration,consciousness,biomaterials

# bioRxiv subjects
BIORXIV_SUBJECTS=bioengineering,neuroscience,systems biology

# Update frequency (hours)
DISCOVERY_UPDATE_INTERVAL=6
```

### **Forçar Busca Manual:**
```bash
# Buscar papers mais recentes
curl -X POST http://localhost:8091/api/v1/scientific-discovery/fetch-latest

# Ver papers descobertos (últimos 7 dias)
curl http://localhost:8091/api/v1/scientific-discovery/papers?days=7

# Insights de novidades
curl http://localhost:8091/api/v1/scientific-discovery/insights
```

---

## 🧠 **4. Manual Research (ChatGPT/Claude Web)**

### **Método A: Exportar ChatGPT**

**1. Exportar conversas:**
- ChatGPT web > Settings > Data Controls > **Export data**
- Baixar `conversations.json`

**2. Importar para Darwin:**
```bash
cd darwin/scripts
python import_manual_research.py chatgpt ~/Downloads/conversations.json
```

### **Método B: Exportar Claude**

**1. Exportar conversa:**
- Conversa no claude.ai
- Botão "..." > **Download as Markdown**

**2. Importar para Darwin:**
```bash
python import_manual_research.py claude ~/Downloads/claude_conversation.md
```

### **Método C: Anotações Manuais**

**1. Criar template:**
```bash
python import_manual_research.py template ~/darwin_knowledge/notes/2024-01-15_experiment.md
```

**2. Editar template:**
```markdown
# Research Note: Neural Scaffold Optimization

**Date**: 2024-01-15
**Domain**: biomaterials
**Keywords**: scaffold, porosity, neural, regeneration

## Context
Investigating optimal porosity for neural tissue scaffolds.
Asked ChatGPT about small-world network topology applications.

## Key Findings
- ChatGPT suggested porosity 85-90% for neural
- Claude mentioned analogy with brain connectivity
- Small-world topology maximizes both local clustering and global reach

## ChatGPT/Claude Insights
[Copy-paste conversation highlights here]

## Connections
- Related to: graph theory, complex systems, neuroscience
- Analogies: brain networks, social networks, internet topology

## Next Steps
- [ ] Test 85% porosity in KEC simulator
- [ ] Literature review on small-world scaffolds
- [ ] Run Darwin discovery with this hypothesis
```

**3. Importar notes:**
```bash
python import_manual_research.py notes ~/darwin_knowledge/notes/
```

---

## 🔄 **Workflow Completo Recomendado:**

### **Diário de Pesquisa:**

**Manhã (30min):**
```bash
# 1. Ver papers novos descobertos automaticamente
curl http://localhost:8091/api/v1/scientific-discovery/papers?days=1

# 2. Fazer buscas manuais no ChatGPT/Claude Pro
#    - Copiar insights importantes
#    - Salvar em notes/2024-XX-XX_topic.md

# 3. Buscar na base Darwin
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{"query": "today's research topic"}'
```

**Tarde (1-2h de pesquisa profunda):**
```bash
# 4. Adicionar novos PDFs encontrados
python ingest_knowledge.py ~/darwin_knowledge/papers/NEW_PAPERS/

# 5. Criar conexões no Knowledge Graph
#    - Anotar analogias entre domínios
#    - Adicionar via API ou script

# 6. Exportar conversas ChatGPT/Claude do dia
python import_manual_research.py claude conversation_today.md
```

**Noite (consolidação):**
```bash
# 7. Rodar Darwin Discovery com conhecimento acumulado
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -d @discovery_request.json

# 8. Revisar resultados e adicionar insights às notes
```

---

## 📊 **Estatísticas da Base:**

```bash
# Ver tamanho da base
curl http://localhost:8091/api/v1/rag-plus/stats

# Response:
{
  "total_documents": 1247,
  "domains": {
    "biomaterials": 423,
    "neuroscience": 318,
    "philosophy": 156,
    "research_notes": 350
  },
  "total_size_mb": 4821,
  "last_updated": "2024-01-15T10:30:00Z"
}
```

---

## 🎯 **Casos de Uso Práticos:**

### **Caso 1: Mestrado em Biomaterials**

**Objetivo:** Construir base completa sobre scaffolds para neural regeneration

**Ação:**
```bash
# 1. Baixar 100 papers relevantes (PubMed, Scopus)
#    Salvar em ~/darwin_knowledge/papers/biomaterials/

# 2. Ingerir tudo
python ingest_knowledge.py ~/darwin_knowledge/papers/biomaterials

# 3. Adicionar suas anotações experimentais
python import_manual_research.py notes ~/experiments/lab_notes/

# 4. Configurar monitoring automático
#    .env > PUBMED_KEYWORDS=neural scaffold,tissue engineering

# 5. Usar no Discovery
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -d '{
    "objective": "Find optimal scaffold for neural regeneration",
    "domain": "biomaterials"
  }'
```

**Resultado:** Darwin tem acesso a TODA sua pesquisa + literatura + experimentos!

---

### **Caso 2: Pesquisa Interdisciplinar**

**Objetivo:** Conectar biomaterials → neuroscience → philosophy

**Ação:**
```bash
# 1. Adicionar papers de TODOS os domínios
python ingest_knowledge.py ~/darwin_knowledge/papers/

# 2. Criar Knowledge Graph cross-domain
python build_knowledge_graph.py  # (script que você cria)

# 3. Suas conversas ChatGPT/Claude sobre conexões
python import_manual_research.py chatgpt conversations.json

# 4. Buscar analogias
curl "http://localhost:8091/api/v1/knowledge-graph/analogies?from=biomaterials&to=consciousness"
```

---

## ✅ **Checklist de Setup Inicial:**

- [ ] Criar estrutura de pastas `~/darwin_knowledge/`
- [ ] Baixar seus papers principais (pelo menos 50)
- [ ] Ingerir papers: `python ingest_knowledge.py`
- [ ] Configurar feeds automáticos (`.env`)
- [ ] Exportar conversas ChatGPT/Claude existentes
- [ ] Importar conversas: `python import_manual_research.py`
- [ ] Criar template de notes: `python import_manual_research.py template`
- [ ] Testar busca: `curl .../rag-plus/search`
- [ ] Rodar primeira discovery com base alimentada!

---

## 🚀 **Próximos Passos:**

**Você agora tem:**
- ✅ Scripts prontos para alimentar base
- ✅ 4 sistemas de knowledge integrados
- ✅ Workflow diário definido
- ✅ Import de ChatGPT/Claude web

**Execute agora:**
```bash
# 1. Criar pasta knowledge
mkdir -p ~/darwin_knowledge/papers/biomaterials

# 2. Adicionar seus papers lá
# (copiar PDFs que você já tem)

# 3. Ingerir
cd darwin/scripts
python ingest_knowledge.py ~/darwin_knowledge/papers/

# 4. Testar
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -H "Content-Type: application/json" \
  -d '{"query": "seu primeiro teste"}'
```

**Sua base de conhecimento está pronta para alimentar discoveries revolucionárias!** 🧠💎🚀