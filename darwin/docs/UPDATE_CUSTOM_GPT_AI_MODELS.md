# 🔄 Atualizar Custom GPT com Modelos de IA Locais

## ✨ O que mudou?

O DARWIN agora tem **7 modelos de IA especializados** integrados:

- 🧬 **Biomaterials** - Scaffolds e engenharia de tecidos
- 🏥 **Medical** - Diagnóstico clínico e medicina
- 💊 **Pharmacology** - Farmacogenômica e dosagem de precisão
- 🌌 **Quantum** - Mecânica quântica e biologia quântica
- 🧠 **Philosophy** - Filosofia da mente e consciência
- 📊 **Mathematics** - Análise matemática e provas
- 🔨 **Code** - Geração de código Python

**Novo no schema:**
- 9 endpoints novos em `/api/v1/ai/*`
- Auto-seleção inteligente de modelo
- Lista de modelos disponíveis

## 📋 Como Atualizar o Custom GPT no ChatGPT

### Passo 1: Abrir o Custom GPT
1. Acesse [ChatGPT](https://chat.openai.com)
2. Clique em seu nome no canto superior direito
3. Selecione **"My GPTs"**
4. Encontre **"DARWIN Research Assistant"**
5. Clique em **"Edit"**

### Passo 2: Atualizar o Schema
1. No editor do GPT, vá para a aba **"Configure"**
2. Role até a seção **"Actions"**
3. Clique no action existente (DARWIN Research Assistant API)
4. Clique em **"Edit"** no schema
5. **Cole o novo schema completo** de `darwin/docs/CUSTOM_GPT_SCHEMA.yaml`
6. Clique em **"Save"**

### Passo 3: Atualizar Instruções (Opcional)
Adicione ao prompt do GPT para ele usar os novos modelos:

```
Você agora tem acesso a 7 modelos de IA especializados:

- Para perguntas sobre biomateriais e scaffolds: use biomaterialsExpert
- Para questões clínicas e médicas: use medicalExpert
- Para farmacologia e dosagem: use pharmacologyExpert
- Para física quântica: use quantumExpert
- Para filosofia e consciência: use philosophyExpert
- Para matemática e provas: use mathematicsExpert
- Para gerar código: use codeGeneration
- Para auto-seleção inteligente: use autoSelectModel

Use estes modelos especializados sempre que relevante para obter
respostas mais precisas e aprofundadas.
```

### Passo 4: Testar
1. Clique em **"Save"** no canto superior direito
2. Teste com uma pergunta de biomateriais:
   ```
   Quais são as métricas KEC ideais para scaffolds ósseos?
   ```
3. Verifique se o GPT usa o `biomaterialsExpert`

## 🎯 Novos Endpoints Disponíveis

### Modelos Especializados
```
POST /api/v1/ai/biomaterials    - Biomaterials & Scaffolds
POST /api/v1/ai/medical         - Clinical Medicine
POST /api/v1/ai/pharmacology    - Pharmacology
POST /api/v1/ai/quantum         - Quantum Mechanics
POST /api/v1/ai/philosophy      - Philosophy
POST /api/v1/ai/mathematics     - Mathematics
POST /api/v1/ai/code            - Code Generation
```

### Utilitários
```
POST /api/v1/ai/auto            - Auto-select best model
GET  /api/v1/ai/models          - List available models
```

### Semantic Memory (inalterado)
```
GET  /api/v1/mcp/search                     - Search memory
POST /api/v1/mcp/save                       - Save conversation
GET  /api/v1/mcp/conversations              - List conversations
GET  /api/v1/mcp/conversations/{id}         - Get conversation
```

## 💡 Dicas de Uso

**1. Auto-Seleção Inteligente**
```json
POST /api/v1/ai/auto
{
  "query": "What are the best materials for bone scaffolds?",
  "max_tokens": 500
}
```
O sistema detecta automaticamente que é uma pergunta de biomateriais.

**2. Modelo Específico**
```json
POST /api/v1/ai/medical
{
  "query": "Differential diagnosis for chest pain",
  "context": "Patient with hypertension, 55 years old",
  "max_tokens": 600
}
```

**3. Geração de Código**
```json
POST /api/v1/ai/code
{
  "task": "Calculate spectral entropy from EEG signal",
  "language": "python",
  "temperature": 0.3
}
```

## ✅ Verificação

Após atualizar, o Custom GPT terá:
- ✅ 5 operações de memória semântica (inalteradas)
- ✅ 9 operações de modelos de IA (novas)
- ✅ Total: 14 ações disponíveis

## 🔗 Arquivos Relacionados

- Schema completo: `darwin/docs/CUSTOM_GPT_SCHEMA.yaml`
- Testes: `darwin/test_local_models.sh`
- API router: `/opt/darwin/backend/app/routers/ai_models_router.py`

## 📝 Notas

- Todos os endpoints existentes continuam funcionando
- A autenticação via API token permanece a mesma
- Os modelos rodam localmente em seu servidor via Ollama
- O Custom GPT acessa via HTTPS (https://api.agourakis.med.br)
