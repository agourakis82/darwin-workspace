# 🚀 Guia de Setup Completo do DARWIN (Sem Terminal)

**Data:** 2025-10-06
**Status:** ✅ Consolidado e Atualizado
**Fonte(s):** `INICIO_RAPIDO.md`, `SETUP_COMPLETO_SEM_TERMINAL.md`

---

Este guia unificado fornece um passo a passo completo para configurar e executar a plataforma DARWIN em seu computador (Windows ou Mac com WSL) com o mínimo de interação com o terminal, focando em atalhos e scripts.

## 🎯 O Que Você Terá ao Final

- ✅ **Plataforma DARWIN 100% funcional** no seu computador.
- ✅ **Acesso fácil** via atalhos no Desktop e pelo navegador.
- ✅ **Inicialização automática** junto com o sistema operacional.
- ✅ **Integrações** com Custom GPT (ChatGPT) e Claude Desktop (MCP) prontas para uso.
- ✅ (Opcional) **Acesso público** à sua instância do DARWIN de qualquer lugar do mundo.

---

## Opção 1: Setup Local Rápido (Recomendado para Iniciar)

Esta opção coloca o DARWIN para rodar na sua máquina e o torna acessível em `http://localhost`.

### Passo 1: Preparar os Scripts de Atalho (Windows)

1. No Windows Explorer, navegue até a pasta do projeto dentro do WSL. O caminho é similar a:
    `\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin`

2. Localize e copie os seguintes arquivos para uma pasta de fácil acesso no seu Windows (ex: `C:\Users\<SEU_USUARIO>\darwin-scripts\`):
    *   `start-darwin-all.bat`
    *   `stop-darwin-all.bat`
    *   `start-darwin-silent.vbs` (para inicialização automática sem janela preta)

### Passo 2: Testar a Inicialização

1. Clique duas vezes no arquivo `start-darwin-all.bat`.
2. Várias janelas de terminal podem aparecer e começar a exibir logs. Isso é normal. Aguarde cerca de 60 segundos.
3. Após a inicialização, seu navegador deve abrir automaticamente nos seguintes endereços:
    *   **Frontend:** `http://localhost:3000`
    *   **API (Docs):** `http://localhost:8091/docs`

Se as páginas carregarem, o DARWIN está funcionando!

### Passo 3: Configurar Inicialização Automática (Auto-Start)

Para que o DARWIN inicie sozinho sempre que você ligar o computador:

1. Pressione `Win + R` para abrir a caixa "Executar".
2. Digite `shell:startup` e pressione Enter. Uma pasta se abrirá.
3. Arraste o arquivo `start-darwin-silent.vbs` (que você copiou no Passo 1) para dentro desta pasta.

Pronto! Na próxima vez que você reiniciar, o DARWIN iniciará silenciosamente em segundo plano.

### Passo 4: Criar Atalhos no Desktop

Crie atalhos na sua área de trabalho para acesso rápido:

- **Atalho 1: DARWIN App**
    - **Local:** `http://localhost:3000`
    - **Nome:** `DARWIN`
- **Atalho 2: DARWIN API**
    - **Local:** `http://localhost:8091/docs`
    - **Nome:** `DARWIN API`

---

## Opção 2: Setup com Domínio Público (Avançado)

Esta opção expõe sua instância do DARWIN na internet através de um domínio personalizado, o que é **necessário para a integração com o Custom GPT do ChatGPT**.

### Pré-requisitos

- ✅ Uma conta gratuita no [Cloudflare](https://dash.cloudflare.com).
- ✅ Um nome de domínio (você pode obter um gratuitamente em serviços como [Freenom](https://www.freenom.com) ou usar subdomínios de `*.trycloudflare.com` ou `*.ngrok.io`).

### Passo 1: Configurar o Domínio no Cloudflare

1. No painel do Cloudflare, adicione seu site/domínio.
2. Siga as instruções para apontar os nameservers do seu registrador de domínio para os do Cloudflare.
3. Na seção de DNS, crie os seguintes registros `CNAME`, garantindo que o status "Proxy" (nuvem laranja) esteja ativado:

| Tipo  | Nome       | Alvo (Target)                                         |
| :---- | :--------- | :---------------------------------------------------- |
| CNAME | `darwin`     | `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com` |
| CNAME | `darwin-api` | `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com` |
| CNAME | `darwin-docs`| `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com` |

### Passo 2: Atualizar a Configuração do Tunnel

1. Edite o arquivo `darwin/cloudflare-tunnel-config.yml` no seu projeto.
2. Substitua os hostnames de exemplo (`darwin.meudominio.com`, etc.) pelo seu domínio real.

    ```yaml
    ingress:
      # Frontend Next.js
      - hostname: darwin.seu-dominio.com
        service: http://localhost:3000
      # API Backend
      - hostname: darwin-api.seu-dominio.com
        service: http://localhost:8091
      # ... e assim por diante
    ```

3. Certifique-se de que esta configuração seja copiada para o local correto que o Cloudflared usa (ex: `~/.cloudflared/config.yml`).

### Passo 3: Testar

Execute o `start-darwin-all.bat` novamente. Após a inicialização, você poderá acessar o DARWIN pelos seus URLs públicos (ex: `https://darwin.seu-dominio.com`).

---

## 3. Integração com IAs Externas

### Custom GPT (ChatGPT)

1. **Crie um novo GPT** no editor do ChatGPT.
2. **Configure o Nome, Descrição e Instruções** conforme desejado.
3. **Adicione Actions:** Na seção "Actions", copie o schema OpenAPI que está no arquivo `darwin/INTEGRACAO_CLAUDE_CHATGPT.md`.
4. **URL do Servidor:** No schema, use a URL pública da sua API (ex: `https://darwin-api.seu-dominio.com`). **O localhost não funcionará.**
5. **Teste e Publique:** Teste a ação `healthCheck` e publique seu GPT.

### Claude Desktop (MCP)

1. **Localize o arquivo de configuração do Claude:**
    *   **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
    *   **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

2. **Adicione a configuração do servidor MCP:**
    Edite o arquivo e adicione a configuração para o DARWIN, apontando para o script do servidor MCP e a URL da API (pode ser `localhost` ou a pública).

    ```json
    {
      "mcpServers": {
        "darwin-research": {
          "command": "wsl",
          "args": [
            "-d", "Ubuntu", "python3",
            "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py"
          ],
          "env": {
            "DARWIN_API_URL": "http://localhost:8091"
          }
        }
      }
    }
    ```

3. **Reinicie o Claude Desktop** completamente para que ele carregue a nova ferramenta.

---

## 4. Troubleshooting

- **"WSL not found"**: Instale o WSL a partir do PowerShell como Administrador com `wsl --install`.
- **"Cannot connect to backend"**: Verifique se o Docker Desktop está rodando e execute novamente o script `start-darwin-all.bat`.
- **Custom GPT não funciona**: Lembre-se que ele **exige** um domínio público. O `localhost` não é acessível pela OpenAI.
- **Claude MCP não aparece**: Reinicie o Claude Desktop (use o Gerenciador de Tarefas para garantir que ele foi fechado) e verifique o caminho no arquivo de configuração JSON.

---
