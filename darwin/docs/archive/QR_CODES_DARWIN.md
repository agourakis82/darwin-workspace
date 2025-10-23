# 📱 QR Codes - DARWIN Memory

Gerados em: 2025-10-04

---

## 📸 3 QR Codes Disponíveis

### 1. QR Code Completo (JSON Config)
**Arquivo:** `/tmp/darwin-qr-config.png`

Contém configuração completa em JSON:
- Nome: DARWIN Memory
- URL Backend
- Token de autenticação
- Todos os endpoints
- Metadados

**Quando usar:** Se o Claude iOS aceita importar config JSON completa

---

### 2. QR Code Simples (URL + Token)
**Arquivo:** `/tmp/darwin-qr-simple.png`

Formato: `https://darwin-backend-862291807500.us-central1.run.app?token=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

**Quando usar:** Se o Claude iOS aceita URL com parâmetro de token

---

### 3. QR Code URL Básica
**Arquivo:** `/tmp/darwin-qr-url.png`

Apenas: `https://darwin-backend-862291807500.us-central1.run.app`

**Quando usar:** Se Claude iOS pede URL e depois pede o token separadamente

---

## 📋 Dados para Configuração Manual

Se preferir digitar ao invés de escanear:

```
Nome: DARWIN Memory
URL: https://darwin-backend-862291807500.us-central1.run.app
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Tipo: MCP Server / HTTPS
Protocolo: HTTPS
```

**Endpoints:**
```
Base: /api/v1/mcp
Health: /api/v1/mcp/health
Search: /api/v1/mcp/search-gcs
Save: /api/v1/mcp/save-gcs
List: /api/v1/mcp/conversations-gcs
```

---

## 🎯 Como Usar no Claude iOS

### Passo 1: Escanear QR Code

1. Abra **Claude iOS**
2. Vá em **Settings** → **Integrations** ou **Connections**
3. Procure opção "Add Server" ou "Scan QR Code"
4. Escaneie qualquer um dos QR codes acima

### Passo 2: Testar

Depois de configurar, teste no chat:

```
Search my DARWIN memory for "memoria"
```

Deve retornar as conversas salvas! ✅

---

## 🔧 Troubleshooting

### QR Code não funciona?

Tente configurar manualmente com os dados acima.

### Erro de autenticação?

Verifique se o token está correto (sem espaços):
```
darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

### Não encontra endpoints?

Use as URLs completas:
```
https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/health
https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/search-gcs
https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/save-gcs
```

---

## ✅ Checklist

- [ ] Escaneou QR Code no Claude iOS
- [ ] Apareceu "DARWIN Memory" nas conexões
- [ ] Testou buscar: "Search my DARWIN memory for test"
- [ ] Testou salvar: "Save this to DARWIN"
- [ ] Testou listar: "List my DARWIN conversations"

---

**Arquivos QR Code salvos em:** `/tmp/darwin-qr-*.png`

**Copie para seu celular ou use diretamente do terminal!**
