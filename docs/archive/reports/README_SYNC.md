# DARWIN Cursor Session Sync

Este script automatiza o salvamento de sessões do Cursor no DARWIN Memory System, capturando automaticamente todo o conhecimento gerado durante as sessões de desenvolvimento.

## 🚀 Funcionalidades

- **Detecção Automática**: Encontra automaticamente o arquivo de histórico do Cursor
- **Extração Inteligente**: Extrai prompts e respostas de diferentes formatos de dados
- **Detecção de Linguagem**: Identifica automaticamente linguagens de programação no código
- **Envio Seguro**: Envia dados para a API do DARWIN com tratamento de erros
- **Logging Completo**: Registra todas as operações em `darwin_sync.log`
- **Multiplataforma**: Funciona em Windows, macOS e Linux

## 📋 Pré-requisitos

```bash
pip install -r requirements_sync.txt
```

## 🎯 Como Usar

### Execução Simples
```bash
python sync_cursor_to_darwin.py
```

### Execução com Permissões
```bash
./sync_cursor_to_darwin.py
```

## 📁 Arquivos de Dados Suportados

O script procura automaticamente pelos seguintes arquivos:

- `~/.cursor-chat.json`
- `~/.cursor/chat.json`
- `~/.cursor/history.json`
- `~/.config/cursor/chat.json`
- `~/.config/cursor/history.json`
- `~/AppData/Roaming/Cursor/chat.json` (Windows)
- `~/Library/Application Support/Cursor/chat.json` (macOS)

## 🔍 Detecção de Linguagens

O script detecta automaticamente as seguintes linguagens:

- **Python**: `import`, `def`, `class`, ````python`
- **JavaScript/TypeScript**: `function`, `const`, `let`, `interface`
- **Java**: `public class`, `import java.`
- **C/C++**: `#include`, `std::`, `int main`
- **Rust**: `fn`, `let`, `use`
- **Go**: `package`, `func`, `import`
- **PHP**: `<?php`, `$`, `function`
- **Ruby**: `def`, `class`, `require`
- **Swift**: `import`, `func`, `class`
- **Kotlin**: `fun`, `class`, `import`
- **SQL**: `SELECT`, `INSERT`, `UPDATE`, `DELETE`
- **HTML/CSS**: `<div>`, `.class`, `#id`
- **JSON/YAML**: `{`, `[`, `key:`
- **Markdown**: `#`, `*`, ````markdown`
- **Bash/Shell**: `#!/bin/bash`, ````bash`
- **PowerShell**: `Get-`, `Set-`, ````powershell`

## 📊 Estrutura de Dados

Cada entrada é processada e enviada com a seguinte estrutura:

```json
{
  "content": "**Prompt:**\n[prompt do usuário]\n\n**Resposta:**\n[resposta da IA]",
  "title": "Primeiras 8 palavras do prompt",
  "platform": "cursor",
  "domain": "code",
  "tags": ["linguagem_detectada", "cursor", "ai-chat", "programming"]
}
```

## 📝 Logging

O script gera logs detalhados em `darwin_sync.log`:

```
2024-01-15 10:30:15 - INFO - Arquivo do Cursor encontrado: /home/user/.cursor-chat.json
2024-01-15 10:30:16 - INFO - 📊 Encontradas 25 entradas
2024-01-15 10:30:17 - INFO - ✅ Enviado com sucesso: Implementar sistema de autenticação
2024-01-15 10:30:18 - INFO - ✅ Enviado com sucesso: Criar API endpoints para usuários
```

## 🛠️ Tratamento de Erros

O script trata os seguintes cenários de erro:

- **Arquivo não encontrado**: Procura em múltiplos caminhos
- **Formato inválido**: Tenta diferentes estruturas de dados
- **Falha na API**: Registra erro e continua processamento
- **Campos ausentes**: Usa valores padrão ou pula entrada
- **Erro de conexão**: Timeout e retry automático

## 🔧 Configuração

### URL da API
A URL da API está configurada em:
```python
self.api_url = "https://mcp-public.agourakis.med.br/jit-plugin/darwinSaveMemory"
```

### Timeout
Timeout de 30 segundos para requisições:
```python
response = self.session.post(self.api_url, json=payload, timeout=30)
```

### SSL
Certificados SSL são ignorados por padrão (configurável):
```python
self.session.verify = False
```

## 📈 Estatísticas

O script fornece estatísticas detalhadas:

```
📈 Resumo da sincronização:
   Total de entradas: 25
   Processadas: 23
   Enviadas com sucesso: 22
   Erros: 1
```

## 🔄 Execução Automática

Para executar automaticamente, você pode:

### 1. Cron Job (Linux/macOS)
```bash
# Executar a cada hora
0 * * * * cd /path/to/project && python sync_cursor_to_darwin.py
```

### 2. Task Scheduler (Windows)
- Criar tarefa agendada
- Executar `python sync_cursor_to_darwin.py`
- Configurar frequência desejada

### 3. Systemd Service (Linux)
```ini
[Unit]
Description=DARWIN Cursor Sync
After=network.target

[Service]
Type=oneshot
User=your_user
WorkingDirectory=/path/to/project
ExecStart=/usr/bin/python3 sync_cursor_to_darwin.py

[Install]
WantedBy=multi-user.target
```

## 🚨 Troubleshooting

### Problema: Arquivo não encontrado
**Solução**: Verifique se o Cursor está instalado e se há histórico de conversas.

### Problema: Erro de conexão
**Solução**: Verifique sua conexão com a internet e a URL da API.

### Problema: Formato de dados inválido
**Solução**: O script tenta múltiplos formatos automaticamente.

### Problema: Permissões
**Solução**: Execute com `chmod +x sync_cursor_to_darwin.py` ou use `python` diretamente.

## 📞 Suporte

Para problemas ou sugestões:
1. Verifique os logs em `darwin_sync.log`
2. Execute com `python -v sync_cursor_to_darwin.py` para debug
3. Verifique se todas as dependências estão instaladas

## 🔮 Próximas Funcionalidades

- [ ] Sincronização incremental (apenas novas entradas)
- [ ] Filtros por data/tipo de conteúdo
- [ ] Backup local antes do envio
- [ ] Interface web para configuração
- [ ] Suporte a múltiplos arquivos de histórico
- [ ] Compressão de dados para envio
- [ ] Retry automático com backoff exponencial
