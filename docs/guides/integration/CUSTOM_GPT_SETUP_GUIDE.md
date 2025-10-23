# 🤖 DARWIN Custom GPT - Guia de Configuração

## 🔧 Problema: Schema JSON não carrega no ChatGPT

### ✅ **Soluções Alternativas**

#### **Opção 1: Upload Manual (Recomendado)**

1. **Baixar o Schema**:
   ```bash
   # No seu terminal:
   curl -o darwin-schema.json https://api.agourakis.med.br/darwin-custom-gpt-schema.json
   ```
   
   **OU copie o conteúdo do arquivo**:
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
   cat darwin-custom-gpt-schema.json
   ```

2. **Criar Custom GPT**:
   - Acesse: https://chat.openai.com/gpts/editor
   - Clique **"Create a GPT"**
   - **Name**: `DARWIN Memory Assistant`
   - **Description**: `Saves and searches scientific information using semantic memory`

3. **Configurar Actions**:
   - Clique em **"Actions"** → **"Import from URL"**
   - **Se URL não funcionar**: Clique **"Upload file"** e faça upload do `darwin-custom-gpt-schema.json`

4. **🔑 CONFIGURAR AUTENTICAÇÃO (OBRIGATÓRIO)**:
   - Após importar o schema, vá em **"Authentication"**
   - **Type**: `Bearer Token`
   - **Token**: `darwin-gpt-2024-secure-key`
   - **Salve** a configuração

#### **Opção 2: URL Direta (se funcionar)**

```
URL do Schema: https://api.agourakis.med.br/darwin-custom-gpt-schema.json
```

#### **Opção 3: Configuração Manual**

Se o JSON não carregar, configure manualmente:

**Base URL**: `https://api.agourakis.med.br/api/v1`

**Endpoints**:
1. **POST** `/memory/save`
   ```json
   {
     "title": "string",
     "content": "string", 
     "platform": "chatgpt",
     "domain": "string",
     "tags": ["string"]
   }
   ```

2. **POST** `/memory/search`
   ```json
   {
     "query": "string",
     "top_k": 5,
     "domain": "string",
     "tags": ["string"]
   }
   ```

---

## 🚨 **Troubleshooting**

### Problema: "Failed to fetch schema"
**Solução**:
1. Verifique se o servidor está ativo:
   ```bash
   curl -I https://api.agourakis.med.br/darwin-custom-gpt-schema.json
   ```

2. **Use alternativa**: Upload manual do arquivo JSON

### Problema: "Invalid OpenAPI specification"
**Solução**:
1. Valide o JSON: https://jsonlint.com/
2. Verifique se tem `openapi: "3.1.0"` no início

### Problema: Actions não funcionam
**Solução**:
1. Verifique se a URL base está correta: `https://api.agourakis.med.br/api/v1`
2. **Importante**: As chamadas precisarão de autenticação via cookies/sessão

---

## 📋 **Configuração Completa**

### 1. **GPT Configuration**
```
Name: DARWIN Memory Assistant
Description: Saves and searches scientific information using semantic memory. Perfect for research notes and knowledge management.
Instructions: You are DARWIN Memory Assistant. Help users save important information to semantic memory and retrieve relevant previous conversations or notes.
```

### 2. **Actions Setup**
- **API Schema**: Upload `darwin-custom-gpt-schema.json` ou use URL
- **Authentication**: Bearer token (se necessário) ou session-based

### 3. **Teste**
```
Try: "Save this information about PCL scaffolds: [content]"
Search: "Find information about biocompatibility"
```

---

## 🔗 **URLs Importantes**

- **Schema JSON**: https://api.agourakis.med.br/darwin-custom-gpt-schema.json
- **API Base**: https://api.agourakis.med.br/api/v1
- **Interface Web**: https://api.agourakis.med.br/
- **Health Check**: https://api.agourakis.med.br/api/v1/health

---

## 💡 **Dicas**

1. **Se URL não funcionar**: Sempre use upload manual
2. **Teste primeiro**: Use a interface web para verificar se API está funcionando
3. **Backup**: Mantenha cópia local do schema JSON
4. **Logs**: Verifique logs se houver problemas: `/tmp/darwin-web-server.log`

---

**🎯 Objetivo**: Ter o Custom GPT funcionando para salvar e buscar memórias científicas via DARWIN!
