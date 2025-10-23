# DARWIN Ollama Models - Guia Completo

## 🤖 Modelos Especializados Disponíveis

### 1. Base Models
- **qwen2.5-coder:7b** - Code generation specialist
- **llama3.1:8b** - General intelligence foundation

### 2. DARWIN Custom Models (6 Specialists)

#### 🧬 darwin-biomaterials-local
**Expertise**: Scaffolds, KEC metrics, tissue engineering
- KEC Metrics: H_spectral, k_forman, sigma, swp
- Scaffold design optimization
- Biocompatibility assessment
- Clinical translation guidance

**Usage**:
```bash
ollama run darwin-biomaterials-local "Optimal KEC metrics for neural scaffolds?"
```

**System Prompt Features**:
- Temperature: 0.6 (precision-focused)
- Context: 8192 tokens
- Expertise: 25+ years biomaterials research
- Standards: ISO 10993, ASTM, FDA guidelines

---

#### 🏥 darwin-medical-local
**Expertise**: Clinical diagnosis, treatment planning, methodology
- Medicina baseada em evidências (Cochrane/Oxford)
- Biostatística avançada (ANCOVA, survival analysis)
- Ensaios clínicos (RCT, crossover, cluster-randomized)
- Diagnóstico diferencial estruturado

**Usage**:
```bash
ollama run darwin-medical-local "Patient with chest pain and elevated troponin..."
```

**System Prompt Features**:
- Temperature: 0.5 (maximum clinical precision)
- Rigor: JAMA/NEJM/Lancet standard
- Expertise: Metodologia clínica sênior

---

#### 💊 darwin-pharmacology-local
**Expertise**: Precision pharmacology, pharmacogenomics, drug interactions
- CYP450 polymorphisms: CYP2D6, CYP2C19, CYP3A4/5
- Precision dosing: genotype-guided strategies
- Quantum pharmacology: tunneling, isotope effects
- Drug-biomaterial interactions

**Usage**:
```bash
ollama run darwin-pharmacology-local "CYP2D6 poor metabolizer on risperidone?"
```

**System Prompt Features**:
- Temperature: 0.6
- Expertise: Pharmacogenomics, precision dosing
- Standards: Clinical Pharmacology & Therapeutics

---

#### 🌌 darwin-quantum-local
**Expertise**: Quantum mechanics, quantum biology, quantum materials
- Quantum coherence: superposition, entanglement, decoherence
- Quantum tunneling: WKB approximation, barrier penetration
- Quantum biology: photosynthesis, magnetoreception, enzyme catalysis
- Quantum-biomaterial interactions

**Usage**:
```bash
ollama run darwin-quantum-local "Quantum coherence in scaffold structures?"
```

**System Prompt Features**:
- Temperature: 0.7 (theoretical exploration)
- Expertise: Theoretical physics, quantum biology
- Standards: Nature Physics, Physical Review

---

#### 🧠 darwin-philosophy-local
**Expertise**: Philosophy of mind, consciousness studies, epistemology
- Teorias da consciência: IIT, Global Workspace, HOT
- Epistemologia: Popper, Kuhn, Lakatos
- Filosofia da ciência: demarcação, reducionismo
- Ética biomédica: autonomia, beneficência, justiça

**Usage**:
```bash
ollama run darwin-philosophy-local "Explain the hard problem of consciousness"
```

**System Prompt Features**:
- Temperature: 0.75 (philosophical depth)
- Expertise: Filosofia da mente, epistemologia
- Standards: Mind, Philosophy of Science

---

#### 📊 darwin-mathematics-local
**Expertise**: Mathematical analysis, spectral theory, topology
- KEC Metrics mathematical foundations
- Análise espectral: eigenvalues, Perron-Frobenius
- Topologia algébrica: homologia, teoria de Morse
- Teoria de grafos: curvatura discreta, small-world

**Usage**:
```bash
ollama run darwin-mathematics-local "Prove Perron-Frobenius theorem"
```

**System Prompt Features**:
- Temperature: 0.4 (maximum mathematical precision)
- Expertise: Matemática pura e aplicada
- Standards: Annals of Mathematics, JAMS

---

## 🔧 Integration with Backend

### Python API Usage

```python
from kec_unified_api.app.services.ollama_client import OllamaClient, OllamaModel

# Initialize client
client = OllamaClient()
await client.initialize()

# Use specialized model
response = await client.generate_text(
    prompt="Analyze scaffold with H_spectral=7.5, k_forman=0.35",
    model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
    temperature=0.6
)

print(response.content)
```

### Chat Conversations

```python
messages = [
    {"role": "system", "content": "You are a biomaterials expert"},
    {"role": "user", "content": "What is optimal porosity for bone scaffolds?"}
]

response = await client.chat(
    messages=messages,
    model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL
)
```

### Code Generation

```python
code_response = await client.generate_code(
    prompt="Create a KEC metrics calculator class",
    language="python"
)
```

---

## 📊 Performance Characteristics

| Model | Size | Temperature | Context | Speed |
|-------|------|-------------|---------|-------|
| darwin-biomaterials-local | 4.7 GB | 0.6 | 8192 | ~10s/response |
| darwin-medical-local | 4.7 GB | 0.5 | 8192 | ~10s/response |
| darwin-pharmacology-local | 4.7 GB | 0.6 | 8192 | ~10s/response |
| darwin-quantum-local | 4.7 GB | 0.7 | 8192 | ~10s/response |
| darwin-philosophy-local | 4.7 GB | 0.75 | 8192 | ~10s/response |
| darwin-mathematics-local | 4.7 GB | 0.4 | 8192 | ~10s/response |

---

## 🎯 Advanced Fine-Tuning (Future)

Para fine-tuning real (não apenas enhanced prompting), considere:

### Option 1: Unsloth + LoRA
```bash
# Install Unsloth
pip install unsloth

# Fine-tune with LoRA adapters
python scripts/unsloth_finetune.py \
  --base_model llama3.1:8b \
  --dataset biomaterials_dataset.json \
  --output darwin-biomaterials-finetuned
```

### Option 2: Ollama + Custom Training Data
```bash
# Export to GGUF format
ollama show llama3.1:8b --modelfile > base.modelfile

# Create training dataset (JSONL)
# Use external fine-tuning tools (Axolotl, LLaMA-Factory)
# Import back to Ollama
```

### Option 3: Full Training Pipeline
- Use AutoTrain, Hugging Face Trainer
- Export to GGUF with llama.cpp
- Import to Ollama

---

## 🔍 Validation and Testing

### Test Each Model

```bash
# Biomaterials
echo "What are optimal KEC metrics?" | ollama run darwin-biomaterials-local

# Medical
echo "Patient with MDD, PHQ-9=18" | ollama run darwin-medical-local

# Pharmacology
echo "CYP2D6 PM on fluoxetine" | ollama run darwin-pharmacology-local

# Quantum
echo "Quantum tunneling in drug release" | ollama run darwin-quantum-local

# Philosophy
echo "What is consciousness?" | ollama run darwin-philosophy-local

# Mathematics
echo "Explain H_spectral calculation" | ollama run darwin-mathematics-local
```

### Performance Monitoring

```python
status = await client.get_client_status()
print(f"Total requests: {status['performance_metrics']['total_requests']}")
print(f"Avg response time: {status['performance_metrics']['average_response_time']:.1f}ms")
print(f"Model usage: {status['performance_metrics']['model_usage']}")
```

---

## 📈 Next Steps

1. **Production Deployment**: Integrate with DARWIN API endpoints
2. **AutoGen Integration**: Connect to Research Team agents
3. **Performance Optimization**: Benchmark and tune parameters
4. **True Fine-Tuning**: Use LoRA/QLoRA for domain adaptation
5. **Evaluation Suite**: Create validation datasets and metrics

---

**Status**: ✅ 6 Models Operational
**Created**: 2025-10-02
**Version**: 1.0
**Platform**: Ollama + DARWIN Backend
