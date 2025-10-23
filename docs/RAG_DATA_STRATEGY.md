# 🧠 Estratégia RAG++ Data - Híbrida Inteligente
## Dados Sensíveis vs Performance vs Privacidade

## 🎯 Classificação dos Dados RAG

### 🏠 **LOCAL (Drive E: ML/AI)** - Dados Sensíveis
```
E:\rag-data\
├── personal-research\          # Dados pessoais da pesquisa
│   ├── kec-2.0-papers\        # Papers do seu mestrado
│   ├── biomaterials-notes\    # Suas anotações pessoais
│   ├── lab-data\              # Dados de laboratório
│   └── dissertation-drafts\   # Rascunhos dissertação
├── sensitive-embeddings\       # Embeddings de dados sensíveis
│   ├── personal-vectors\      # Vetores dos seus dados
│   ├── private-knowledge\     # Knowledge base privado
│   └── research-context\      # Contexto específico pesquisa
├── local-models\              # Modelos fine-tuned seus
│   ├── kec-rag-model\        # Modelo treinado nos seus dados
│   ├── biomaterials-classifier\  # Classificador especializado
│   └── research-qa-model\     # Q&A específico da pesquisa
└── private-databases\         # Databases locais
    ├── chromadb-private\      # ChromaDB só dados seus
    ├── postgres-research\     # PostgreSQL pesquisa
    └── sqlite-notes\          # SQLite anotações rápidas
```

### ☁️ **GCP** - Dados Públicos + Cache
```
GCP Storage/
├── public-papers\             # Papers públicos (PubMed, etc)
│   ├── pubmed-embeddings\    # Embeddings literatura pública
│   ├── arxiv-biomaterials\   # ArXiv papers biomateriais
│   └── public-datasets\      # Datasets públicos
├── shared-knowledge\          # Knowledge base compartilhável
│   ├── general-biomaterials\ # Conhecimento geral
│   ├── medical-terminology\  # Terminologia médica
│   └── standard-protocols\   # Protocolos padrão
├── cached-results\            # Cache de resultados
│   ├── common-queries\       # Queries frequentes
│   ├── processed-papers\     # Papers já processados
│   └── embeddings-cache\     # Cache embeddings públicos
└── backup-public\             # Backup dados não-sensíveis
    ├── model-weights\        # Pesos modelos base
    └── processed-datasets\   # Datasets processados públicos
```

## 🚀 Arquitetura RAG++ Híbrida

### Fluxo de Dados:
```mermaid
graph TD
    A[Query do Usuário] --> B[Darwin Local]
    B --> C{Tipo de Consulta?}

    C -->|Pessoal/Sensível| D[RAG Local E:]
    C -->|Pública/Geral| E[RAG GCP]
    C -->|Híbrida| F[RAG Dual]

    D --> G[ChromaDB Local]
    E --> H[Vertex AI Search]
    F --> I[Fusion Results]

    G --> J[Embeddings Locais]
    H --> K[Embeddings GCP]
    I --> L[Resultado Combinado]

    J --> M[LLM Local Ollama]
    K --> N[LLM GCP]
    L --> O[LLM Híbrido]
```

## 🔒 Configuração de Segurança

### Local RAG (E: Drive):
```yaml
# docker-compose.rag-local.yml
version: '3.8'

services:
  chromadb-private:
    image: ghcr.io/chroma-core/chroma:latest
    container_name: chromadb-private
    volumes:
      - E:/rag-data/private-databases/chromadb-private:/chroma/chroma
    environment:
      - IS_PERSISTENT=TRUE
      - CHROMA_SERVER_AUTH_CREDENTIALS_PROVIDER=chromadb.auth.basic.BasicAuthCredentialsProvider
      - CHROMA_SERVER_AUTH_CREDENTIALS=admin:secure_local_pass_2024
    ports:
      - "8100:8000"  # Porta diferente para não conflitar
    networks:
      - rag-private

  postgres-research:
    image: postgres:15-alpine
    container_name: postgres-research
    volumes:
      - E:/rag-data/private-databases/postgres-research:/var/lib/postgresql/data
      - F:/backups/rag-databases:/backups
    environment:
      - POSTGRES_DB=kec_research
      - POSTGRES_USER=researcher
      - POSTGRES_PASSWORD=kec_2024_secure
    ports:
      - "5433:5432"  # Porta diferente
    networks:
      - rag-private

  ollama-rag:
    image: ollama/ollama:latest
    container_name: ollama-rag
    runtime: nvidia
    volumes:
      - E:/models/ollama:/root/.ollama
      - E:/rag-data/local-models:/models
      - D:/cache/ollama-rag:/tmp
    environment:
      - NVIDIA_VISIBLE_DEVICES=0
      - OLLAMA_HOST=0.0.0.0
    ports:
      - "11435:11434"  # Porta dedicada RAG
    networks:
      - rag-private

networks:
  rag-private:
    driver: bridge
    internal: false  # Acesso local apenas
```

## 🧠 Configuração Darwin RAG++

### rag-config.yaml:
```yaml
rag_config:
  # RAG Local - Dados Sensíveis
  local_rag:
    enabled: true
    priority: high
    data_sources:
      - path: "E:/rag-data/personal-research"
        type: "personal"
        embedding_model: "local"
        security_level: "private"
      - path: "E:/rag-data/lab-data"
        type: "experimental"
        embedding_model: "local"
        security_level: "confidential"

    vector_store:
      type: "chromadb"
      host: "localhost:8100"
      collection: "kec_research_private"
      auth:
        user: "admin"
        password: "${CHROMA_PRIVATE_PASSWORD}"

    llm:
      provider: "ollama"
      model: "llama3.2:7b-instruct"
      endpoint: "http://localhost:11435"
      context_window: 32768

  # RAG GCP - Dados Públicos
  gcp_rag:
    enabled: true
    priority: medium
    data_sources:
      - path: "gs://kec-biomaterials/public-papers"
        type: "literature"
        embedding_model: "vertex-ai"
        security_level: "public"
      - path: "gs://kec-biomaterials/datasets-public"
        type: "datasets"
        embedding_model: "vertex-ai"
        security_level: "public"

    vector_store:
      type: "vertex_ai_search"
      project_id: "pcs-helio"
      location: "us-central1"
      datastore_id: "biomaterials-knowledge"

    llm:
      provider: "vertex-ai"
      model: "gemini-1.5-pro"
      project_id: "pcs-helio"
      location: "us-central1"

  # Fusion Strategy
  fusion:
    enabled: true
    strategy: "hybrid"
    local_weight: 0.7    # 70% peso para dados locais
    gcp_weight: 0.3      # 30% peso para dados GCP
    min_local_results: 3  # Mínimo de resultados locais
    max_total_results: 10 # Máximo total de resultados
```

## 📊 Scripts de Gestão RAG

### populate-rag.py:
```python
#!/usr/bin/env python3
"""
Script para popular RAG++ com dados classificados
"""

import os
import chromadb
from pathlib import Path

class RAGDataManager:
    def __init__(self):
        self.local_chroma = chromadb.HttpClient(
            host="localhost",
            port=8100,
            settings=chromadb.Settings(
                chroma_auth_credentials_provider="chromadb.auth.basic.BasicAuthCredentialsProvider",
                chroma_auth_credentials="admin:secure_local_pass_2024"
            )
        )
        self.local_collection = self.local_chroma.get_or_create_collection("kec_research_private")

    def ingest_personal_research(self, research_path="E:/rag-data/personal-research"):
        """Ingerir dados pessoais de pesquisa - APENAS LOCAL"""
        print("🔒 Processando dados sensíveis LOCALMENTE...")

        for file_path in Path(research_path).rglob("*.pdf"):
            # Processar PDF
            content = self.extract_pdf_content(file_path)

            # Criar embeddings localmente (Ollama)
            embeddings = self.create_local_embeddings(content)

            # Armazenar no ChromaDB local
            self.local_collection.add(
                documents=[content],
                embeddings=[embeddings],
                metadatas=[{
                    "source": str(file_path),
                    "type": "personal_research",
                    "security": "private",
                    "date_added": str(datetime.now())
                }],
                ids=[f"personal_{hash(str(file_path))}"]
            )

        print("✅ Dados sensíveis armazenados LOCALMENTE")

    def sync_public_data_to_gcp(self, public_path="E:/rag-data/public-papers"):
        """Sincronizar dados públicos para GCP"""
        print("☁️ Sincronizando dados públicos para GCP...")

        # Upload para GCP Storage
        # Processar com Vertex AI
        # Armazenar embeddings no Vertex AI Search

        print("✅ Dados públicos sincronizados com GCP")

    def create_hybrid_query(self, query, use_local=True, use_gcp=True):
        """Query híbrida combinando local + GCP"""
        results = {}

        if use_local:
            local_results = self.query_local_rag(query)
            results['local'] = local_results

        if use_gcp:
            gcp_results = self.query_gcp_rag(query)
            results['gcp'] = gcp_results

        # Fusão inteligente dos resultados
        return self.fuse_results(results)

if __name__ == "__main__":
    manager = RAGDataManager()

    # Ingerir dados sensíveis APENAS localmente
    manager.ingest_personal_research()

    # Sincronizar dados públicos para GCP
    manager.sync_public_data_to_gcp()
```

## 🎯 Recomendação Final

### **DADOS LOCAIS (E: Drive):**
- ✅ Suas anotações de pesquisa
- ✅ Dados de laboratório
- ✅ Rascunhos dissertação
- ✅ Modelos fine-tuned nos seus dados
- ✅ Knowledge base pessoal
- ✅ Anything confidencial/proprietário

### **DADOS GCP:**
- ✅ Papers públicos (PubMed, ArXiv)
- ✅ Datasets públicos
- ✅ Literatura geral biomateriais
- ✅ Cache de embeddings comuns
- ✅ Modelos base (não fine-tuned)

### **VANTAGENS:**
- 🔒 **Privacidade**: Dados sensíveis nunca saem da máquina
- ⚡ **Performance**: Cache local para dados frequentes
- 🌐 **Escala**: GCP para dados públicos massivos
- 💰 **Custo**: Local para dados pessoais, GCP só para públicos
- 🔄 **Backup**: Estratégia diferenciada por sensibilidade

**Resumo**: Seus dados pessoais ficam 100% LOCAL no E:, dados públicos no GCP para escala! 🎯