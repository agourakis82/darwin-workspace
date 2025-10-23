# 🚀 Instalação Darwin Discovery Engine

## 1. Instalar Dependências

```bash
cd darwin/backend/kec_unified_api
pip install -r requirements.txt
```

## 2. Configurar API Keys

```bash
# Criar/editar .env
cp .env.example .env
nano .env
```

Adicionar:
```bash
# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Ollama (local)
OLLAMA_HOST=http://localhost:11434

# Discovery Config
ENABLE_GPT4=true
ENABLE_CLAUDE=true
ENABLE_O3=false  # Caro!
ENABLE_OLLAMA=true
OLLAMA_MODELS=llama3,mistral
```

## 3. Instalar Ollama (modelos locais)

```bash
# Linux/WSL
curl https://ollama.ai/install.sh | sh

# Baixar modelos
ollama pull llama3
ollama pull mistral

# Verificar
ollama list
```

## 4. Subir Darwin

```bash
cd darwin/backend/kec_unified_api
python -m app.main
```

Você verá:
```
🧠 Discovery router loaded successfully - Universal Scientific Discovery Ready!
```

## 5. Testar Discovery

```bash
# Terminal 2: Testar health
curl http://localhost:8091/health

# Deve mostrar:
# "universal_discovery_engine": "operational"
```

## 6. Rodar Primeira Discovery

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d @../discovery_request_example.json
```

Resposta:
```json
{
  "discovery_id": "abc-123-...",
  "status": "pending",
  "message": "Discovery started. Poll /discovery/status/{id} for progress."
}
```

## 7. Monitorar Progresso

```bash
# Substituir abc-123-... pelo seu discovery_id
curl http://localhost:8091/api/v1/discovery/status/abc-123-...
```

## 8. Obter Resultados

```bash
# Resultados completos
curl http://localhost:8091/api/v1/discovery/results/abc-123-...

# AI-Use Statement (ético)
curl http://localhost:8091/api/v1/discovery/ai-use-statement/abc-123-...
```

---

## 🔧 Troubleshooting

### Ollama não conecta
```bash
# Verificar se Ollama está rodando
systemctl status ollama  # Linux
ps aux | grep ollama      # WSL

# Reiniciar
ollama serve &
```

### OpenAI API error
- Verificar saldo: https://platform.openai.com/usage
- Verificar key válida: `OPENAI_API_KEY` no .env

### Claude API error
- Verificar key: https://console.anthropic.com/
- Verificar `ANTHROPIC_API_KEY` no .env

### Import errors
```bash
# Reinstalar dependências
pip install -r requirements.txt --upgrade
```

---

## ✅ Pronto!

Seu Darwin Discovery Engine está rodando!

**Próximos passos:**
- Ler `DISCOVERY_README.md` para entender arquitetura
- Experimentar com diferentes objetivos/domínios
- Integrar com seus dados de micro-CT reais

**Explore a fronteira do conhecimento!** 🧠🚀