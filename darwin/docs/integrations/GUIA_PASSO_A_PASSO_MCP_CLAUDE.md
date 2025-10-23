# 🔌 Configurar MCP no Claude Desktop - Passo a Passo

**Tempo estimado:** 10 minutos
**Dificuldade:** Fácil

---

## ✅ Pré-requisitos

Antes de começar, certifique-se de ter:
- [ ] Claude Desktop instalado ([baixar aqui](https://claude.ai/download))
- [ ] DARWIN Backend rodando (porta 8091)
- [ ] Node.js instalado (para o MCP server)

---

## 📋 PASSO 1: Verificar se o Backend Está Rodando

Abra um terminal e execute:

```bash
curl http://localhost:8091/health
```

**Resultado esperado:**
```json
{"status":"healthy","service":"DARWIN Meta-Research Brain",...}
```

✅ **Se funcionou:** Prossiga para o Passo 2
❌ **Se não funcionou:** Inicie o backend primeiro:
```bash
cd /home/agourakis82/darwin-production/backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8091
```

---

## 📋 PASSO 2: Localizar o Arquivo de Configuração do Claude Desktop

### **Windows:**

1. Pressione `Windows + R`
2. Digite: `%APPDATA%\Claude`
3. Pressione Enter
4. Você verá o arquivo `claude_desktop_config.json`

**Ou use este caminho direto:**
```
C:\Users\<SEU_USUARIO>\AppData\Roaming\Claude\claude_desktop_config.json
```

### **macOS:**

Abra o Terminal e execute:
```bash
open ~/Library/Application\ Support/Claude/
```

**Ou use este caminho:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

### **Linux:**

```bash
nano ~/.config/Claude/claude_desktop_config.json
```

---

## 📋 PASSO 3: Editar o Arquivo de Configuração

Abra `claude_desktop_config.json` com um editor de texto (Notepad++, VS Code, ou qualquer editor).

**Se o arquivo estiver vazio ou não existir, crie com este conteúdo:**

```json
{
  "mcpServers": {
    "darwin": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://mcp.agourakis.med.br",
        "DARWIN_API_KEY": "darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0",
        "DEBUG": "false",
        "LOG_LEVEL": "info"
      }
}
  }
}
```

**⚠️ IMPORTANTE:** No Windows, ajuste o path para o formato Windows:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "node",
      "args": [
        "\\\\wsl$\\Ubuntu\\home\\agourakis82\\workspace\\kec-biomaterials-scaffolds\\darwin\\config\\mcp\\mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://mcp.agourakis.med.br",
        "DARWIN_API_KEY": "darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
      }
    }
  }
}
```

**Se já houver outros MCP servers configurados, adicione o "darwin" dentro de "mcpServers":**

```json
{
  "mcpServers": {
    "outro-servidor": {
      "command": "...",
      ...
    },
    "darwin": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://mcp.agourakis.med.br",
        "DARWIN_API_KEY": "darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
      }
    }
  }
}
```

Salve o arquivo (**Ctrl+S** ou **Cmd+S**).

---

## 📋 PASSO 4: Reiniciar o Claude Desktop

1. **Feche completamente o Claude Desktop**
   - Windows: Clique com botão direito no ícone da bandeja → "Quit"
   - Mac: Cmd+Q
   - Linux: Feche todas as janelas

2. **Aguarde 3 segundos**

3. **Abra o Claude Desktop novamente**

---

## 📋 PASSO 5: Verificar se o MCP Foi Reconhecido

Após abrir o Claude Desktop, procure por:

1. **Ícone de ferramentas** (🔧) na barra superior ou inferior
2. **Lista de MCP servers** disponíveis
3. **"DARWIN Meta-Research Brain"** deve aparecer na lista

**Se não aparecer:**
- Verifique se o arquivo JSON está com sintaxe correta (sem vírgulas extras, aspas fechadas)
- Veja os logs do Claude Desktop (Menu → Settings → Developer → Open Logs)

---

## 📋 PASSO 6: Testar o MCP

Inicie uma nova conversa no Claude Desktop e digite:

```
Busque conversas sobre "scaffold porosity" no DARWIN
```

**Resultado esperado:**
O Claude deve usar a ferramenta `darwin_search_context` automaticamente e retornar:
- Lista de conversas encontradas
- Trechos relevantes
- Metadados (data, plataforma, tags)

---

## 🧪 Testes Adicionais

### **Teste 2: Salvar Conversa**

```
Salve nossa conversa no DARWIN com o título "Teste MCP" e tags: mcp, teste
```

**Resultado esperado:**
- Mensagem confirmando que a conversa foi salva
- ID da conversa gerado

### **Teste 3: Listar Conversas Recentes**

```
Liste minhas 10 conversas mais recentes no DARWIN
```

**Resultado esperado:**
- Lista das 10 conversas mais recentes
- Títulos, datas, domínios

---

## 🎯 Ferramentas Disponíveis

Quando o MCP estiver funcionando, Claude Desktop terá acesso a:

### **1. darwin_search_context**
Busca em todo seu histórico de conversas AI

**Exemplo de uso:**
```
Procure discussões sobre biomateriais e regeneração óssea
```

### **2. darwin_save_conversation**
Salva a conversa atual no DARWIN

**Exemplo de uso:**
```
Salve esta conversa com tags: biomaterials, research
```

### **3. darwin_list_recent**
Lista conversas recentes

**Exemplo de uso:**
```
Mostre minhas últimas conversas sobre neurociência
```

---

## 🐛 Troubleshooting

### **Problema: "DARWIN not found in tools"**

**Solução:**
1. Verifique se o path do `mcp-server.js` está correto
2. No Windows, use o path WSL: `\\wsl$\Ubuntu\...`
3. Reinicie o Claude Desktop completamente

### **Problema: "Connection refused"**

**Solução:**
```bash
# Verifique se o backend está rodando
curl http://localhost:8091/health

# Ou via domínio público
curl https://mcp.agourakis.med.br/health
```

### **Problema: "Invalid token"**

**Solução:**
O token pode ter expirado. Crie um novo:

```bash
# Faça login
curl -X POST http://localhost:8091/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"agourakis","password":"medresearch"}'

# Use o JWT retornado para criar novo token
curl -X POST http://localhost:8091/api/v1/auth/tokens \
  -H "Authorization: Bearer SEU-JWT-AQUI" \
  -d '{"name":"Claude Desktop MCP","expires_in_days":365}'
```

Atualize o token no `claude_desktop_config.json`.

### **Problema: "No results found"**

**Solução:**
Pode não haver conversas salvas ainda. Salve algumas conversas primeiro:

```bash
# Via script Python
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/scripts
python3 save_conversation.py
```

---

## ✅ Checklist Final

Verifique se completou todos os passos:

- [ ] Backend DARWIN rodando (porta 8091)
- [ ] Arquivo `claude_desktop_config.json` editado e salvo
- [ ] Path do `mcp-server.js` correto (Windows: WSL path)
- [ ] Token de API configurado
- [ ] Claude Desktop reiniciado completamente
- [ ] "DARWIN" aparece na lista de ferramentas
- [ ] Teste de busca funcionou
- [ ] Teste de salvar funcionou

---

## 🎉 Próximos Passos

Agora que o MCP está configurado:

1. **Salve conversas importantes** do ChatGPT/Claude/Gemini no DARWIN
2. **Use a busca semântica** para encontrar informações rapidamente
3. **Aproveite a memória contínua** entre todas as plataformas AI

---

## 📞 Suporte

**Dúvidas?**
- Documentação completa: `docs/integrations/CONFIGURAR_MCP_VSCODE.md`
- API Docs: https://mcp.agourakis.med.br/docs
- Email: contato@agourakis.med.br

---

**Data:** 2025-09-30
**Versão:** 1.0.0
**Status:** ✅ Testado e Funcionando
