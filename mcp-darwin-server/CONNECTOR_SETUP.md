## MCP Server Quick Start

1. **Install & build (already scripted)**
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server
   npm install
   npm run build
   ```

2. **Run the server for MCP clients**
   ```bash
   npm run start
   ```
   The process keeps the stdio channel open; leave the terminal running while Claude Desktop or ChatGPT use it.

3. **Claude Desktop integration**
   - Copy `config/claude-mcp.json` to `~/.claude/mcp.json` (create the folder if it does not exist).
   - Restart Claude Desktop and enable the `darwin` server under the MCP integrations tab.

4. **ChatGPT custom connector (modo local)**
   - Em ChatGPT Labs → Connectors → *Create New* → Model Context Protocol.
   - Comando: `node /home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/dist/index.js`
   - Variáveis de ambiente:
     - `DARWIN_API_BASE=http://localhost:8091`
     - `OLLAMA_API_BASE=http://localhost:11434`
   - Salve e habilite o conector. **Observação:** este modo só funciona para ambientes que aceitam processos locais sem TLS; o ChatGPT oficial exige HTTPS público (veja abaixo).

> O MCP fala com o backend FastAPI (`DARWIN_API_BASE`) e o Ollama (`OLLAMA_API_BASE`). Se algum estiver offline, os comandos retornam erro, mas o servidor MCP continua ativo.

Ferramentas MCP expostas atualmente:
- `darwin_health_check`
- `darwin_query_ai`
- `darwin_list_models`
- `darwin_research_biomaterials`
- `darwin_research_literature`
- `darwin_save_memory`
- `darwin_search_memory`

### VSCode / Cursor / Continue (Extensões MCP)

1. **Build uma vez** (já feito se você rodou `npm run build`):
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server
   npm install
   npm run build
   ```

2. **Atualize a configuração da extensão**:
   - **Continue / Cline / Cursor**: abra `~/.continue/config.json` (ou o caminho indicado pela extensão) e adicione:
     ```jsonc
     {
       "mcpServers": {
         "darwin": {
           "command": "node",
           "args": [
             "/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/dist/index.js"
           ],
           "env": {
             "DARWIN_API_BASE": "http://localhost:8091",
             "OLLAMA_API_BASE": "http://localhost:11434"
           }
         }
       }
     }
     ```

   - Reinicie o VSCode/IDE para que a extensão carregue o servidor MCP.

3. **Verifique** na paleta de comandos da extensão se o servidor `darwin` aparece e se as ferramentas (`darwin_save_memory`, etc.) podem ser executadas.

> **Dica:** se você usa múltiplas workspaces, pode copiar o arquivo de exemplo `config/continue-mcp.json` deste repositório para o local apropriado e ajustar apenas o caminho absoluto quando necessário.

---

### ChatGPT oficial via HTTPS (Cloudflare Tunnel)

O ChatGPT público exige um endpoint HTTPS. Reaproveite seu tunnel Cloudflare:

1. **Inicie o servidor web** (porta 3334):
   ```bash
   HOST=127.0.0.1 PORT=3334 npm run start:web
   ```

2. **Mapeie o tunnel** para `http://127.0.0.1:3334`. Exemplo de `~/.cloudflared/darwin-mcp.yml`:
   ```yaml
   tunnel: darwin-mcp
   credentials-file: /home/agourakis82/.cloudflared/darwin-mcp.json

   ingress:
     - hostname: mcp.seu-dominio.com
       service: http://127.0.0.1:3334
     - service: http_status:404
   ```
   Depois execute:
   ```bash
   cloudflared tunnel run darwin-mcp
   ```

   Em seguida, associe o hostname ao túnel:
   ```bash
   cloudflared tunnel route dns darwin mcp.seu-dominio.com
   ```

3. **Crie o conector no ChatGPT** usando o domínio HTTPS do tunnel:
   - Base URL: `https://mcp.seu-dominio.com` (no setup atual usamos `https://mcp.agourakis.med.br`)
   - Health endpoint: `/health`
   - Tools endpoint: `/tools`
   - Exec endpoint: `/execute/{toolName}`
   - Defina `DARWIN_API_BASE` e `OLLAMA_API_BASE` antes de iniciar o servidor (ou via painel, se disponível).

Assim o ChatGPT acessa o MCP com SSL, enquanto Claude pode seguir usando o modo stdio local.

---

### Codex CLI / outros agentes locais

1. **Inicie o servidor MCP em stdio** (fica ouvindo em stdin/stdout, ideal para agentes de terminal):
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server
   DARWIN_API_BASE=http://localhost:8091 OLLAMA_API_BASE=http://localhost:11434 npm run start
   ```
   (use `npm run dev` se quiser hot reload com `tsx`).

2. **Configure o cliente** para executar o comando acima. A maioria dos agentes MCP aceita um bloco semelhante a:
   ```jsonc
   {
     "servers": {
       "darwin": {
         "command": "node",
         "args": [
           "/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/dist/index.js"
         ],
         "env": {
           "DARWIN_API_BASE": "http://localhost:8091",
           "OLLAMA_API_BASE": "http://localhost:11434"
         }
       }
     }
   }
   ```

3. **Teste rapidamente** com `darwin_save_memory` e `darwin_search_memory` para garantir que a memória continua acessível mesmo sem o restante do stack.

> Qualquer outro agente MCP (por exemplo, integrações próprias, wrappers de LLMs locais) segue a mesma lógica: apontar para `node dist/index.js`, definir as variáveis de ambiente e manter o processo em execução.

---

### Automação local

Scripts utilitários em `scripts/` ajudam a manter o MCP no ar:

- `scripts/start_web.sh` / `scripts/stop_web.sh` – sobem o servidor HTTP (`/tools`, `/execute`).
- `scripts/start_stdio.sh` / `scripts/stop_stdio.sh` – controlam o servidor stdio usado por Claude/Continue (ideal rodar em um terminal dedicado, pois o transporte usa stdin/stdout).
- `scripts/tail_web_log.sh` – acompanha `mcp-web.log` ao vivo.

Todos os scripts aceitam variáveis de ambiente (`HOST`, `PORT`, `DARWIN_API_BASE`, etc.) e registram PIDs em `run/`.
