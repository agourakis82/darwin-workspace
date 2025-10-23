# 📱 DARWIN Memory no Claude iOS

**Descoberta:** Claude iOS TEM suporte a MCP! 🎉

---

## ✅ Como Configurar DARWIN no Claude iOS

### Opção 1: Usar Servidor Remoto (Recomendado)

O Claude iOS pode se conectar ao backend DARWIN diretamente via HTTPS!

#### Passo 1: Configurar no App

1. Abra **Claude iOS**
2. Vá em **Settings** (⚙️)
3. Procure por **"Integrations"** ou **"MCP Servers"** ou **"Connections"**
4. Adicione novo servidor

#### Passo 2: Informações de Conexão

```
Nome: DARWIN Memory
Tipo: MCP Server (Remote/HTTPS)
URL: https://darwin-backend-862291807500.us-central1.run.app
Endpoint MCP: /api/v1/mcp
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**OU se pedir formato MCP nativo:**

```
Server URL: https://darwin-backend-862291807500.us-central1.run.app
Protocol: HTTPS
Authentication: Bearer Token
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

---

### Opção 2: Se iOS Aceitar Arquivo de Config

Alguns apps permitem importar configuração via JSON/QR Code.

#### JSON de Configuração:

```json
{
  "name": "DARWIN Memory",
  "type": "mcp-server",
  "url": "https://darwin-backend-862291807500.us-central1.run.app",
  "endpoints": {
    "search": "/api/v1/mcp/search-gcs",
    "save": "/api/v1/mcp/save-gcs",
    "list": "/api/v1/mcp/conversations-gcs"
  },
  "auth": {
    "type": "bearer",
    "token": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
  },
  "capabilities": [
    "search_memory",
    "save_conversation",
    "list_conversations"
  ]
}
```

---

### Opção 3: MCP via SSH Tunnel (Avançado)

Se iOS precisa de servidor local MCP (como Desktop), você pode usar SSH:

#### No seu computador:

```bash
# Criar túnel SSH reverso
ssh -R 8091:darwin-backend-862291807500.us-central1.run.app:443 seu-servidor.com

# OU usar ngrok
ngrok http https://darwin-backend-862291807500.us-central1.run.app
```

Depois conecte o iOS ao URL do túnel.

---

## 🎯 Como Você Viu "darwin como conector"?

Você mencionou ver **"darwin como conector"** no iOS. Me conte mais:

### Perguntas para entender melhor:

1. **Onde você viu "darwin"?**
   - Settings → Integrations?
   - Na lista de ferramentas disponíveis?
   - Como sugestão de servidor?

2. **Que tipo de conector é?**
   - MCP Server?
   - Custom Integration?
   - Plugin?

3. **Pede alguma configuração?**
   - URL?
   - Token?
   - Arquivo?

---

## 📸 Screenshots do Processo (Se Possível)

Se puder, tire prints de:
1. Onde você vê "darwin"
2. Opções de configuração disponíveis
3. Campos que precisa preencher

Assim posso te dar instruções EXATAS! 🎯

---

## 🚀 Testando Depois de Configurar

Quando configurar, teste no Claude iOS:

**Teste 1 - Buscar:**
```
Search my DARWIN memory for conversations about "memoria"
```

**Teste 2 - Salvar:**
```
Save this conversation to DARWIN with title "Test from iOS"
```

**Teste 3 - Listar:**
```
List my recent DARWIN conversations
```

---

## 💡 Dica: Cross-Platform iOS ← → Desktop ← → Code

Depois de configurar iOS, você terá:

```
📱 Claude iOS      ←→  🖥️  Claude Desktop
        ↓                      ↓
    💾 DARWIN Memory Backend 💾
                ↑
        ⌨️  Claude Code
```

**Todas compartilhando a mesma memória!** 🎉

---

## ❓ Preciso de Mais Info

**Me conta:**
1. Exatamente onde você vê "darwin" no app iOS
2. Que opções aparecem quando você clica
3. Se pede URL, token, ou outra coisa

Com essas informações, te dou o passo-a-passo EXATO! 📱✨

---

**Aguardando seus detalhes para configurar perfeitamente!** 😊
