# 🚀 DARWIN MCP Connector - Advanced Integration

Baseado na documentação oficial do Model Context Protocol da OpenAI: https://platform.openai.com/docs/mcp

## 🎯 O que é este conector?

O DARWIN MCP Connector é uma implementação completa do Model Context Protocol que permite acesso **livre e direto** a todas as funcionalidades do DARWIN através do Claude Desktop, Cursor, e outros clientes MCP.

## ✨ Funcionalidades Disponíveis

### 🧠 **Memory Operations**
- **`darwin_save_memory`** - Salva informações na memória semântica
- **`darwin_search_memory`** - Busca em memórias salvas com busca semântica
- **`darwin_memory_stats`** - Estatísticas de uso da memória

### 🧬 **Research & Analysis**
- **`darwin_research_biomaterials`** - Pesquisa especializada em biomateriais
- **`darwin_analyze_kec`** - Análise KEC (Curvature, Entropy, Coherence) para scaffolds
- **`darwin_query_ai`** - Consulta aos modelos AI do DARWIN

### 🔍 **Discovery & Innovation**
- **`darwin_discovery_search`** - Motor de descoberta para conexões e hipóteses
- **`darwin_system_health`** - Status do sistema e capacidades

## 🚀 Instalação Rápida

```bash
# 1. Execute o script de instalação
./install-mcp-connector.sh

# 2. Reinicie o Claude Desktop

# 3. Ative o servidor MCP nas configurações
```

## ⚙️ Configuração Manual

### Para Claude Desktop:

1. **Copie a configuração**:
   ```bash
   cp claude-mcp-config.json ~/.claude/mcp.json
   ```

2. **Configure as variáveis de ambiente** (opcional):
   ```bash
   export DARWIN_API_URL="https://gpt.agourakis.med.br"
   export DARWIN_API_TOKEN="darwin-gpt-2024-secure-key"
   ```

3. **Reinicie Claude Desktop** e ative o servidor "darwin"

### Para outros clientes MCP:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "python3",
      "args": ["/path/to/darwin-mcp-connector.py"],
      "env": {
        "DARWIN_API_URL": "https://gpt.agourakis.med.br",
        "DARWIN_API_TOKEN": "darwin-gpt-2024-secure-key"
      }
    }
  }
}
```

## 🧪 Exemplos de Uso

### Salvar Memória Científica
```
Claude: "Salve esta informação sobre scaffolds PCL: estudo mostrou que scaffolds com 75% de porosidade e poros de 300μm demostraram excelente biocompatibilidade"

➡️ Usa: darwin_save_memory
```

### Buscar Informações Relacionadas
```
Claude: "Busque informações sobre biocompatibilidade de scaffolds"

➡️ Usa: darwin_search_memory
```

### Análise KEC
```
Claude: "Analise estes dados de scaffold usando métricas KEC"

➡️ Usa: darwin_analyze_kec
```

### Pesquisa Biomateriais
```
Claude: "Pesquise sobre aplicações de hidrogéis em engenharia de tecidos"

➡️ Usa: darwin_research_biomaterials
```

## 🔧 Configurações Avançadas

### Domínios Suportados
- `general` - Informações gerais
- `biomaterials` - Biomateriais e engenharia de tecidos
- `chemistry` - Química e síntese
- `medicine` - Medicina clínica
- `pharmacology` - Farmacologia
- `mathematics` - Matemática
- `physics` - Física
- `quantum` - Mecânica quântica
- `philosophy` - Filosofia
- `infrastructure` - Infraestrutura técnica
- `neuroscience` - Neurociência
- `psychiatry` - Psiquiatria
- `internal_medicine` - Medicina interna
- `discovery` - Descoberta e inovação

### Parâmetros de Busca
- **`top_k`**: Número de resultados (1-20, padrão: 5)
- **`domain`**: Filtro por domínio específico
- **`tags`**: Filtro por tags específicas

## 🌟 Vantagens sobre Custom GPT

### ✅ **Mais Livre e Direto**
- Sem limitações de aprovação desnecessária
- Acesso direto a todas as funcionalidades
- Respostas mais rápidas e naturais

### ✅ **Mais Funcionalidades**
- Análise KEC completa
- Motor de descoberta
- Estatísticas de memória
- Múltiplos domínios científicos

### ✅ **Melhor Integração**
- Funciona no Claude Desktop nativo
- Compatível com Cursor e outros editores
- Configuração mais simples

## 🔍 Troubleshooting

### Problema: "MCP Server not found"
**Solução**: Verifique se o arquivo `darwin-mcp-connector.py` é executável e o path está correto

### Problema: "Connection error"
**Solução**: Verifique se a variável `DARWIN_API_URL` está apontando para o domínio correto

### Problema: "Tools not appearing"
**Solução**: Reinicie o cliente MCP (Claude Desktop, Cursor, etc.)

## 📚 Recursos Adicionais

- **Documentação MCP**: https://platform.openai.com/docs/mcp
- **DARWIN API**: https://gpt.agourakis.med.br/api/v1/health
- **Schema OpenAPI**: https://gpt.agourakis.med.br/darwin-custom-gpt-schema.json

---

**🎯 Resultado**: Acesso completo e livre ao DARWIN através do Model Context Protocol!
