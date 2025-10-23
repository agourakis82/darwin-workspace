# DARWIN Ollama MCP Setup Guide

## 🤖 Local Models via MCP for Claude Desktop

Expose DARWIN's 6 specialized Ollama models to Claude Desktop via MCP protocol.

---

## 🎯 What You Get

### 7 New MCP Tools in Claude Desktop:

1. **`darwin_ollama_biomaterials`** - Scaffolds & KEC metrics expert
2. **`darwin_ollama_medical`** - Clinical diagnosis & treatment
3. **`darwin_ollama_pharmacology`** - Pharmacogenomics & precision dosing
4. **`darwin_ollama_quantum`** - Quantum mechanics & biology
5. **`darwin_ollama_philosophy`** - Consciousness & epistemology
6. **`darwin_ollama_mathematics`** - Spectral analysis & topology
7. **`darwin_ollama_code`** - Code generation (Qwen2.5-Coder)

---

## 📋 Prerequisites

✅ Ollama installed and running (`ollama serve`)
✅ DARWIN models created (6 specialist models)
✅ Python 3.10+ with `httpx` installed
✅ Claude Desktop installed

---

## 🚀 Setup

### 1. Verify Ollama Models

```bash
ollama list
```

Should show:
```
darwin-biomaterials-local:latest
darwin-medical-local:latest
darwin-pharmacology-local:latest
darwin-quantum-local:latest
darwin-philosophy-local:latest
darwin-mathematics-local:latest
qwen2.5-coder:7b-instruct-q4_0
```

### 2. Test MCP Server

```bash
# Start server manually to test
python3 /path/to/darwin-ollama-mcp-server.py
```

Send test request (in another terminal):
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | \
  python3 darwin-ollama-mcp-server.py
```

Expected: JSON response with 7 tools listed

### 3. Configure Claude Desktop

#### On WSL/Linux:

Edit `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "darwin-ollama": {
      "command": "python3",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-ollama-mcp-server.py"
      ]
    }
  }
}
```

#### On Windows (accessing WSL):

Edit `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "darwin-ollama": {
      "command": "wsl",
      "args": [
        "python3",
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-ollama-mcp-server.py"
      ]
    }
  }
}
```

### 4. Restart Claude Desktop

- Close Claude Desktop completely
- Reopen Claude Desktop
- Look for MCP tools icon (🔌) in chat

---

## 🔧 Usage in Claude Desktop

### Example 1: Biomaterials Question

**You**: "What are optimal KEC metrics for neural scaffolds?"

**Claude**: *Uses `darwin_ollama_biomaterials` tool*

**Response from DARWIN model**:
```
For neural tissue engineering scaffolds, optimal KEC metrics are:
- H_spectral: 6.5-7.5 (moderate connectivity for neural network formation)
- k_forman_mean: 0.18-0.32 (positive curvature guides axonal growth)
- sigma: 1.9-2.3 (supports neural network topology)
- swp: 0.65-0.82 (balanced small-world properties)

Higher H_spectral values promote Schwann cell migration...
```

### Example 2: Pharmacology Question

**You**: "How should I dose fluoxetine for a CYP2D6 poor metabolizer?"

**Claude**: *Uses `darwin_ollama_pharmacology` tool with genetic_info*

**Response**:
```
CYP2D6 Poor Metabolizer (PM) on Fluoxetine:

1. Dose reduction: Start at 50% of standard dose (10mg vs 20mg)
2. Slower titration: Weekly increases vs every 3 days
3. Monitor toxicity: QT prolongation risk, serotonin syndrome
4. Avoid CYP2D6 inhibitors: paroxetine, bupropion
5. Consider TDM if available
...
```

### Example 3: Code Generation

**You**: "Generate Python code to calculate H_spectral for a graph"

**Claude**: *Uses `darwin_ollama_code` tool*

**Response**:
```python
import numpy as np
import networkx as nx
from scipy.linalg import eigh

def calculate_h_spectral(graph):
    """
    Calculate spectral entropy (H_spectral) for a graph.

    H_spectral = -Σ(λᵢ/Λ)log₂(λᵢ/Λ)
    """
    # Get Laplacian matrix
    L = nx.laplacian_matrix(graph).toarray()

    # Calculate eigenvalues
    eigenvalues = eigh(L, eigvals_only=True)

    # Normalize
    Lambda = np.sum(eigenvalues)
    normalized = eigenvalues / Lambda

    # Calculate entropy (avoid log(0))
    H_spectral = -np.sum(
        normalized * np.log2(normalized + 1e-10)
    )

    return H_spectral
```

---

## 📊 Model Selection Guide

| Query Type | Best Tool | Why |
|------------|-----------|-----|
| Scaffold design | `darwin_ollama_biomaterials` | KEC metrics expertise |
| Clinical diagnosis | `darwin_ollama_medical` | Evidence-based medicine |
| Drug dosing | `darwin_ollama_pharmacology` | Pharmacogenomics knowledge |
| Physics questions | `darwin_ollama_quantum` | Theoretical physics depth |
| Ethics / consciousness | `darwin_ollama_philosophy` | Philosophical rigor |
| Math proofs | `darwin_ollama_mathematics` | Mathematical precision |
| Code tasks | `darwin_ollama_code` | Qwen2.5-Coder optimization |

---

## 🔍 Troubleshooting

### Tools Not Appearing

**Check**:
1. Ollama is running: `curl http://localhost:11434/api/tags`
2. Models exist: `ollama list`
3. Config file location correct
4. Restarted Claude Desktop completely

**Debug**:
```bash
# Test MCP server directly
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | \
  python3 darwin-ollama-mcp-server.py
```

### Slow Responses

**Causes**:
- First request loads model into memory (~10s)
- Subsequent requests fast (~1-2s)
- GPU acceleration should be active

**Check GPU**:
```bash
nvidia-smi
# Should show ollama process using GPU
```

### Model Errors

**Test model directly**:
```bash
ollama run darwin-biomaterials-local "test query"
```

If fails, model may need recreating:
```bash
cd /path/to/modelfiles
ollama create darwin-biomaterials-local -f darwin-biomaterials-local.modelfile
```

---

## 🎯 Advanced Configuration

### Adjust Response Length

Edit `darwin-ollama-mcp-server.py`:

```python
"options": {
    "num_predict": 1024,  # Increase from 512 for longer responses
    "temperature": 0.6,   # Lower for more focused responses
}
```

### Add Custom Tools

Add new tool to `self.tools`:

```python
{
    "name": "darwin_ollama_custom",
    "description": "Your custom tool description",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string"}
        },
        "required": ["query"]
    }
}
```

Implement handler:

```python
async def custom_expert(self, query: str) -> str:
    return await self.generate_ollama("your-model-name", query)
```

---

## 💡 Tips & Best Practices

### 1. Context is Key

Provide context for better responses:

```
❌ "CYP2D6 dosing?"
✅ "CYP2D6 poor metabolizer taking risperidone 2mg daily - management?"
```

### 2. Use Right Tool

Let Claude choose, or specify:

```
"Using darwin_ollama_biomaterials tool, explain KEC metrics"
```

### 3. Chain Tools

Complex questions can use multiple tools:

```
"First use darwin_ollama_mathematics to explain spectral entropy,
then darwin_ollama_biomaterials to apply it to scaffolds"
```

### 4. Iterate Responses

Models improve with iteration:

```
You: "Explain H_spectral"
DARWIN: [response]
You: "Now explain specifically for bone scaffolds"
DARWIN: [more specific response]
```

---

## 📈 Performance

### Response Times (RTX 4000 Ada, 20GB VRAM)

| Stage | Time | Notes |
|-------|------|-------|
| First load | ~10s | Model loads into VRAM |
| Subsequent | 1-3s | Model cached in memory |
| Generation | ~50 tokens/s | GPU accelerated |
| Unload (idle) | 5 min | Automatic memory cleanup |

### Memory Usage

- **Per Model**: ~4.7GB VRAM (4-bit quantized)
- **Max Concurrent**: 4 models (20GB VRAM)
- **Auto-unload**: After 5 minutes idle

---

## 🎉 Success Indicators

✅ 7 tools appear in Claude Desktop
✅ Queries return specialized responses
✅ KEC metrics mentioned in biomaterials responses
✅ CYP450 details in pharmacology responses
✅ Mathematical rigor in math responses
✅ Response time <5s (after first load)

---

## 📁 Files Created

```
darwin/mcp-config/
├── darwin-ollama-mcp-server.py         # MCP server ✅
├── claude_desktop_config_ollama.json   # Config template ✅
└── OLLAMA_MCP_SETUP.md                 # This guide ✅
```

---

**Status**: 🤖 Ready for Claude Desktop Integration
**Models**: 6 specialists + 1 code gen ✅
**Protocol**: MCP (Model Context Protocol) ✅
**Latency**: <5s per query (GPU) ✅
