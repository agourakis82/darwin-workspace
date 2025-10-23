# 🧠 Importar TODAS Suas Conversas AI para Darwin

**Suporte para TODAS as plataformas:**
- ✅ ChatGPT (OpenAI)
- ✅ Claude (Anthropic)
- ✅ Grok (X.AI / xAI) 🆕
- ✅ Gemini (Google) 🆕
- ✅ Perplexity 🆕
- ✅ Qualquer outra (genérico) 🆕

---

## 🎯 **Por Que Importar?**

**TODO seu conhecimento acumulado** em conversas com AIs vira fonte para:
1. **RAG++** - Darwin busca em suas conversas antigas
2. **Discovery Engine** - Usa insights de conversas para gerar hipóteses
3. **Knowledge Graph** - Conecta ideias entre plataformas
4. **Cross-platform synthesis** - Combina perspectivas de múltiplas AIs

**Exemplo:**
- Você perguntou **Grok** sobre filosofia da mente
- Perguntou **Claude** sobre scaffolds biomateriais
- Perguntou **ChatGPT** sobre redes neurais

→ Darwin **conecta tudo** e descobre analogia: *"scaffold topology = brain network topology"*

---

## 📥 **1. ChatGPT (OpenAI)**

### **Método A: Export Oficial (Recomendado)**

**Passo a passo:**
1. ChatGPT web > **Settings** (⚙️)
2. **Data controls** > **Export data**
3. Aguardar email (pode demorar horas/dias)
4. Baixar `conversations.json`
5. Importar:
```bash
cd darwin/scripts
python import_manual_research.py chatgpt ~/Downloads/conversations.json
```

**Resultado:** TODAS suas conversas ChatGPT indexadas!

### **Método B: Copy-Paste Manual**

Se não quiser esperar export:
1. Abrir conversa no ChatGPT
2. Selecionar tudo (Ctrl+A)
3. Copiar (Ctrl+C)
4. Colar em `chatgpt_conversation_01.txt`
5. Importar:
```bash
python import_manual_research.py generic chatgpt_conversation_01.txt --platform "ChatGPT"
```

---

## 📥 **2. Claude (Anthropic)**

### **Método: Download Markdown**

**Passo a passo:**
1. Abrir conversa no claude.ai
2. Botão **"..."** (menu) > **Download as Markdown**
3. Salvar `claude_conversation.md`
4. Importar:
```bash
python import_manual_research.py claude claude_conversation.md
```

**Para múltiplas conversas:**
```bash
# Baixar todas como .md, colocar em pasta
mkdir ~/claude_conversations
# (baixar várias conversas .md lá)

# Importar todas de uma vez
python import_manual_research.py batch ~/claude_conversations/
```

---

## 📥 **3. Grok (X.AI / xAI)** 🆕

### **Método: Copy-Paste (Único disponível)**

**Passo a passo:**
1. Conversa em **grok.x.com** (ou X app)
2. Selecionar tudo (Ctrl+A ou Cmd+A)
3. Copiar (Ctrl+C)
4. Colar em `grok_conversation.txt`
5. Importar:
```bash
python import_manual_research.py grok grok_conversation.txt
```

**Múltiplas conversas Grok:**
```bash
# Salvar várias conversas como .txt com "grok" no nome:
# - grok_philosophy.txt
# - grok_biomaterials.txt
# - grok_neuroscience.txt

python import_manual_research.py batch ~/grok_conversations/
```

---

## 📥 **4. Gemini (Google)** 🆕

### **Método: Copy-Paste**

**Passo a passo:**
1. Conversa em **gemini.google.com**
2. Selecionar tudo (Ctrl+A)
3. Copiar (Ctrl+C)
4. Colar em `gemini_conversation.txt`
5. Importar:
```bash
python import_manual_research.py gemini gemini_conversation.txt
```

---

## 📥 **5. Perplexity** 🆕

### **Método: Copy-Paste**

**Passo a passo:**
1. Conversa em **perplexity.ai**
2. Selecionar tudo (Ctrl+A)
3. Copiar (Ctrl+C)
4. Colar em `perplexity_conversation.txt`
5. Importar:
```bash
python import_manual_research.py perplexity perplexity_conversation.txt
```

---

## 📥 **6. Qualquer Outra Plataforma** 🆕

**Funciona com:**
- Mistral Chat
- HuggingChat
- Character.AI
- Pi (Inflection)
- You.com
- Phind
- **Qualquer chatbot AI**

**Método:**
```bash
# 1. Copy-paste da conversa para .txt
# 2. Importar especificando o nome da plataforma:

python import_manual_research.py generic my_conversation.txt --platform "Mistral"
python import_manual_research.py generic another_chat.txt --platform "Pi AI"
python import_manual_research.py generic research.txt --platform "HuggingChat"
```

---

## 🚀 **Workflow Recomendado:**

### **Setup Inicial (Uma Vez):**

```bash
# 1. Criar estrutura de pastas
mkdir -p ~/ai_conversations/{chatgpt,claude,grok,gemini,perplexity,other}

# 2. Export/download todas conversas antigas
#    - ChatGPT: export oficial
#    - Claude: download múltiplas como .md
#    - Grok/Gemini/Perplexity: copy-paste das importantes

# 3. Organizar por plataforma
~/ai_conversations/
  chatgpt/
    conversations.json
  claude/
    2024-01-15_scaffolds.md
    2024-01-20_neural.md
  grok/
    2024-01-10_philosophy.txt
    2024-01-18_consciousness.txt
  gemini/
    2024-01-12_cross_domain.txt
  perplexity/
    2024-01-14_research.txt

# 4. Importar TUDO de uma vez
cd darwin/scripts

python import_manual_research.py chatgpt ~/ai_conversations/chatgpt/conversations.json
python import_manual_research.py batch ~/ai_conversations/claude/
python import_manual_research.py batch ~/ai_conversations/grok/
python import_manual_research.py batch ~/ai_conversations/gemini/
python import_manual_research.py batch ~/ai_conversations/perplexity/
```

---

### **Rotina Semanal (Manutenção):**

**Toda sexta-feira (15min):**
```bash
# 1. Baixar conversas da semana
#    - Claude: download .md das conversas importantes
#    - Grok/Gemini/Perplexity: copy-paste das melhores

# 2. Salvar em pasta semanal
mkdir ~/ai_conversations/week_$(date +%Y%U)

# 3. Importar
python import_manual_research.py batch ~/ai_conversations/week_$(date +%Y%U)/

# 4. Buscar insights na base
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{"query": "insights this week"}'
```

---

## 🔍 **Buscar em TODAS as Conversas Importadas:**

### **Busca Simples:**
```bash
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "scaffold porosity optimization",
    "top_k": 20
  }'
```

### **Busca por Plataforma:**
```bash
# Buscar só em conversas Grok
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{
    "query": "philosophy of consciousness",
    "filters": {"platform": "Grok"}
  }'

# Buscar só em conversas Claude
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{
    "query": "deep technical analysis",
    "filters": {"platform": "Claude"}
  }'
```

### **Cross-Platform Synthesis:**
```python
# Buscar mesmo tópico em TODAS plataformas e comparar
import requests

DARWIN = "http://localhost:8091/api/v1/rag-plus"
query = "neural network topology"

platforms = ["ChatGPT", "Claude", "Grok", "Gemini"]
results = {}

for platform in platforms:
    response = requests.post(
        f"{DARWIN}/search",
        json={
            "query": query,
            "filters": {"platform": platform},
            "top_k": 3
        }
    )
    results[platform] = response.json()

# Comparar insights de cada plataforma
print(f"Topic: {query}\n")
for platform, data in results.items():
    print(f"{platform} perspective:")
    for result in data.get("results", []):
        print(f"  - {result['text'][:200]}...")
    print()
```

---

## 💎 **Use Cases Avançados:**

### **1. Sintese Cross-AI no Discovery:**

Quando rodar discovery, Darwin automaticamente busca em TODAS suas conversas:
```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -d '{
    "objective": "Find optimal scaffold topology",
    "domain": "biomaterials"
  }'

# Darwin vai:
# 1. Buscar em suas conversas ChatGPT sobre scaffolds
# 2. Buscar em conversas Claude sobre topologia
# 3. Buscar em conversas Grok sobre redes complexas
# 4. Sintetizar insights de TODAS as plataformas
# 5. Gerar hipóteses novas combinando perspectivas
```

### **2. Tracking de Evolução de Ideias:**

```bash
# Ver como sua compreensão de um tópico evoluiu ao longo do tempo
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{
    "query": "consciousness mechanisms",
    "sort_by": "date",
    "top_k": 50
  }'

# Resultado: timeline de como você discutiu consciousness
# em ChatGPT (Jan), Claude (Fev), Grok (Mar), etc.
```

### **3. Multi-Perspective Analysis:**

```python
# Template de research note combinando múltiplas AIs
python import_manual_research.py template research_note.md

# Preencher com insights de cada plataforma:
# - ChatGPT: broad connections
# - Claude: deep technical analysis
# - Grok: contrarian perspectives
# - Gemini: cross-domain analogies
# - Perplexity: literature grounding
```

---

## 📊 **Estatísticas:**

```bash
# Ver quantas conversas você tem por plataforma
curl http://localhost:8091/api/v1/rag-plus/stats

# Response:
{
  "total_documents": 2847,
  "by_source": {
    "chatgpt_conversation": 1243,
    "claude_conversation": 872,
    "grok_conversation": 318,
    "gemini_conversation": 156,
    "perplexity_conversation": 94,
    "research_notes": 164
  }
}
```

---

## ✅ **Checklist:**

- [ ] Exportar/baixar conversas antigas ChatGPT
- [ ] Download conversas Claude (.md)
- [ ] Copy-paste conversas importantes Grok
- [ ] Copy-paste conversas Gemini
- [ ] Copy-paste conversas Perplexity
- [ ] Importar TUDO para Darwin
- [ ] Testar busca cross-platform
- [ ] Configurar rotina semanal de import
- [ ] Rodar discovery usando base completa

---

## 🎉 **Resultado Final:**

**TODO seu conhecimento acumulado** em conversas AI agora alimenta o Darwin:

✅ **Todas plataformas** integradas (ChatGPT, Claude, Grok, Gemini, Perplexity, outras)
✅ **Busca unificada** em todas conversas
✅ **Cross-platform synthesis** automática
✅ **Discovery engine** usa insights de TODAS fontes
✅ **Knowledge graph** conecta ideias entre plataformas

**Seu cérebro digital está COMPLETO!** 🧠💎🚀