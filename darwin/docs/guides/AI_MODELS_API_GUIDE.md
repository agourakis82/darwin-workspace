# DARWIN AI Models API Guide

## 🤖 REST API para Modelos Especializados

API REST completa para acessar os 6 modelos DARWIN especializados + code generation.

---

## 📍 Base URL

```
http://localhost:8091/api/v1/ai
```

---

## 🎯 Endpoints

### 1. Biomaterials Expert

**POST** `/api/v1/ai/biomaterials`

Expert em scaffolds, KEC metrics, tissue engineering.

**Request Body:**
```json
{
  "query": "What are optimal KEC metrics for bone scaffolds?",
  "context": "Clinical application for maxillofacial reconstruction",
  "temperature": 0.6,
  "max_tokens": 512
}
```

**Response:**
```json
{
  "success": true,
  "model_used": "darwin-biomaterials-local",
  "content": "For bone tissue engineering scaffolds: H_spectral 7.0-8.5...",
  "tokens_generated": 145,
  "response_time_ms": 2500.5,
  "timestamp": "2025-10-02T17:45:00Z"
}
```

---

### 2. Medical Expert

**POST** `/api/v1/ai/medical`

Clinical diagnosis, treatment planning, EBM.

**Request:**
```json
{
  "query": "Differential diagnosis for patient with chest pain and elevated troponin",
  "context": "58yo male, hypertension, smoker, troponin 0.8 ng/mL",
  "temperature": 0.5,
  "max_tokens": 512
}
```

---

### 3. Pharmacology Expert

**POST** `/api/v1/ai/pharmacology`

Pharmacogenomics, precision dosing, drug interactions.

**Request:**
```json
{
  "query": "How to dose fluoxetine for CYP2D6 poor metabolizer?",
  "context": "CYP2D6 *4/*4 genotype",
  "temperature": 0.6,
  "max_tokens": 512
}
```

---

### 4. Quantum Expert

**POST** `/api/v1/ai/quantum`

Quantum mechanics, quantum biology, theoretical physics.

**Request:**
```json
{
  "query": "Explain quantum coherence in biomaterial scaffolds",
  "temperature": 0.7,
  "max_tokens": 512
}
```

---

### 5. Philosophy Expert

**POST** `/api/v1/ai/philosophy`

Philosophy of mind, consciousness, epistemology.

**Request:**
```json
{
  "query": "What is the hard problem of consciousness?",
  "temperature": 0.75,
  "max_tokens": 512
}
```

---

### 6. Mathematics Expert

**POST** `/api/v1/ai/mathematics`

Mathematical proofs, spectral analysis, topology.

**Request:**
```json
{
  "query": "Prove the Perron-Frobenius theorem",
  "temperature": 0.4,
  "max_tokens": 512
}
```

---

### 7. Code Generation

**POST** `/api/v1/ai/code`

Code generation with Qwen2.5-Coder.

**Request:**
```json
{
  "task": "Create a function to calculate H_spectral for a graph",
  "language": "python",
  "temperature": 0.3
}
```

---

### 8. Auto-Select Model

**POST** `/api/v1/ai/auto`

Automatically selects best model based on query keywords.

**Request:**
```json
{
  "query": "What is optimal porosity for neural scaffolds?",
  "temperature": 0.7,
  "max_tokens": 512
}
```

**Routing Logic:**
- `scaffold, porosity, kec` → Biomaterials
- `diagnosis, treatment, clinical` → Medical
- `cyp, drug, dosing` → Pharmacology
- `quantum, coherence` → Quantum
- `consciousness, ethics` → Philosophy
- `proof, theorem, spectral` → Mathematics
- Default → Llama 3.1 8B

---

### 9. List Models

**GET** `/api/v1/ai/models`

List all available models with metadata.

**Response:**
```json
{
  "total_models": 8,
  "base_models": 2,
  "specialized_models": 6,
  "models": [
    {
      "name": "darwin-biomaterials-local",
      "type": "biomaterials_specialist",
      "specialization": "Biomaterials & Tissue Engineering",
      "size_gb": 4.7,
      "available": true
    },
    ...
  ]
}
```

---

## 🔧 Usage Examples

### cURL

```bash
# Biomaterials query
curl -X POST "http://localhost:8091/api/v1/ai/biomaterials" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Optimal KEC metrics for cartilage scaffolds?",
    "temperature": 0.6
  }'

# List models
curl "http://localhost:8091/api/v1/ai/models"
```

### Python

```python
import requests

# Biomaterials expert
response = requests.post(
    "http://localhost:8091/api/v1/ai/biomaterials",
    json={
        "query": "What are optimal KEC metrics for bone scaffolds?",
        "context": "Clinical application",
        "temperature": 0.6,
        "max_tokens": 512
    }
)

result = response.json()
print(result["content"])
```

### JavaScript/TypeScript

```typescript
const response = await fetch("http://localhost:8091/api/v1/ai/biomaterials", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    query: "KEC metrics for neural scaffolds?",
    temperature: 0.6,
    max_tokens: 512
  })
});

const data = await response.json();
console.log(data.content);
```

---

## 📊 Performance

| Endpoint | Avg Response Time | Model Size | GPU Memory |
|----------|-------------------|------------|------------|
| /biomaterials | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /medical | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /pharmacology | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /quantum | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /philosophy | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /mathematics | ~2-3s | 4.7 GB | ~5 GB VRAM |
| /code | ~2-3s | 4.4 GB | ~5 GB VRAM |

**Note**: First request loads model (~10s), subsequent requests are fast.

---

## 🔒 Authentication (Optional)

Para produção, adicionar header de autenticação:

```bash
curl -X POST "http://localhost:8091/api/v1/ai/biomaterials" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "..."}'
```

---

## 📁 Files Created

```
darwin/backend/kec_unified_api/app/
├── routers/
│   └── ai_models_router.py          # API router ✅
├── main.py                           # Router registered ✅
└── services/
    └── ollama_client.py              # Client integration ✅

darwin/docs/docs/
└── AI_MODELS_API_GUIDE.md            # This guide ✅
```

---

## 🎉 Status

- ✅ 8 endpoints criados
- ✅ Router integrado ao FastAPI
- ✅ Auto-select com keyword routing
- ✅ OpenAPI docs (/docs)
- ⏳ Aguardando API restart para ativação

**Restart API**: `systemctl restart darwin-api` ou rerun container

---

**Next**: Orchestrator Inteligente para routing avançado com embeddings!
