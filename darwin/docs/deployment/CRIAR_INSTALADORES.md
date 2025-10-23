# 🎁 DARWIN - Guia Completo para Criar Instaladores (Windows, Mac, Linux)

**Data:** 2025-10-06
**Status:** ✅ Consolidado e Atualizado
**Fonte(s):** `CRIAR_INSTALADORES.md`, `GUIA_INSTALADORES_RAPIDO.md`

---

Este guia unificado mostra como transformar o frontend do DARWIN em aplicativos desktop nativos e instaláveis (`.exe`, `.dmg`, `.deb`, etc.).

---

## 🚀 Guia Rápido (Quick Start)

Siga estes passos para a maneira mais rápida de gerar os instaladores.

### 1. Pré-requisitos Essenciais

**No Windows:**
```powershell
winget install OpenJS.NodeJS
winget install Rustlang.Rustup
# Reinicie seu terminal após a instalação
```

**No Mac:**
```bash
# Instale o Homebrew (se não tiver)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew install node
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
xcode-select --install
```

### 2. Configure a URL do Backend

O aplicativo desktop precisa saber onde seu backend DARWIN está rodando. Edite o arquivo `frontend/ui/.env.production`:

```bash
# ATENÇÃO: Substitua pela URL PÚBLICA do seu servidor
NEXT_PUBLIC_DARWIN_URL=https://darwin-api.seu-dominio.com
```
**Importante:** Não use `localhost` aqui, pois o aplicativo instalado na máquina de outro usuário não conseguirá acessá-lo.

### 3. Execute o Script de Build Automático

Navegue até a pasta do frontend e execute o script correspondente à sua plataforma:

**No Windows (PowerShell ou CMD):**
```batch
cd C:\path\to\project\darwin\frontend\ui
.\build-desktop.bat
```

**No Mac/Linux:**
```bash
cd /path/to/project/darwin/frontend/ui
./build-desktop.sh
```
Aguarde. O primeiro build pode demorar de 10 a 20 minutos.

### 4. Localize Seus Instaladores

Após o término, os arquivos estarão prontos na pasta `frontend/ui/src-tauri/target/release/bundle/`.

- **Windows:** Procure por `nsis/DARWIN_..._setup.exe`.
- **Mac:** Procure por `dmg/DARWIN_....dmg`.
- **Linux:** Procure por `deb/darwin_....deb` ou `appimage/darwin_....AppImage`.

### 5. Distribua

A maneira mais fácil de compartilhar os instaladores é através do **GitHub Releases**. Crie uma nova release no seu repositório e anexe os arquivos `.exe` e `.dmg`.

---

## 📖 Guia Técnico Detalhado

Abaixo estão os detalhes técnicos completos para personalização, build manual e configuração de auto-update.

### O que pode ser criado

| Plataforma | Instaladores | Descrição |
|-----------|--------------|-----------|
| **Windows** | `.exe` (NSIS), `.msi` (WiX) | Instaladores padrão e empresarial. |
| **macOS** | `.dmg` | Imagem de disco para Intel e Apple Silicon. |
| **Linux** | `.deb`, `.AppImage` | Pacote Debian/Ubuntu e App portátil. |

### Pré-requisitos Detalhados

- **Windows:** Requer Visual Studio Build Tools, Rust e WebView2.
- **macOS:** Requer Xcode Command Line Tools e Rust.
- **Linux:** Requer `libwebkit2gtk-4.0-dev`, `build-essential`, `libssl-dev`, etc.

### Processo de Build Manual

Se o script automático falhar ou você precisar de mais controle:

1.  **Instale dependências:** `npm install`
2.  **Verifique o Tauri CLI:** `cargo install tauri-cli`
3.  **Build o Next.js:** `npm run build`
4.  **Exporte o site estático:** `npm run export` (cria a pasta `out/`)
5.  **Execute o build do Tauri:** `npm run tauri:build`

### Localização dos Instaladores

Os arquivos gerados estarão em `frontend/ui/src-tauri/target/release/bundle/`, organizados por tipo (nsis, msi, dmg, deb, appimage).

### Opções de Distribuição

1.  **GitHub Releases (Recomendado):** Crie uma tag, uma nova release e anexe os binários.
2.  **Self-Hosting:** Copie os arquivos para um servidor web e crie uma página de download.
3.  **Cloud Storage:** Use AWS S3, Google Cloud Storage, etc., para hospedar os arquivos.

### Auto-Update

Para habilitar atualizações automáticas:

1.  **Gere uma chave de assinatura:** `cargo tauri signer generate`
2.  **Configure `tauri.conf.json`:** Adicione a seção `updater` com os endpoints do seu servidor de atualização e a chave pública gerada.
3.  **Prepare um servidor de updates:** Você precisará de um endpoint que sirva um arquivo JSON com os metadados da última versão (versão, notas, URL do instalador e assinatura).
4.  **Assine os instaladores:** Use `cargo tauri signer sign` para gerar o arquivo `.sig` para cada instalador antes de publicá-los.

### Personalização do Instalador

- **Ícones:** Substitua os arquivos na pasta `src-tauri/icons/`. Você pode gerar todos os formatos necessários a partir de uma única imagem com o comando `tauri icon`.
- **Banner (Windows NSIS):** Configure as imagens de cabeçalho e lateral na seção `bundle.windows.nsis` do `tauri.conf.json`.
- **Nome e Descrição:** Altere o `productName`, `version`, `shortDescription`, etc., no `tauri.conf.json`.

### Testando os Instaladores

- **Windows:** Use o instalador em uma máquina limpa ou em uma VM (Windows Sandbox é ótimo para isso). Teste a instalação silenciosa (`/S`) e a desinstalação.
- **macOS:** Monte o `.dmg`, arraste para a pasta Aplicativos e verifique a assinatura de código com `codesign` e `spctl`.
- **Linux:** Teste a instalação do `.deb` com `dpkg -i` e a execução do `.AppImage`.

### Troubleshooting Comum

- **"WebView2 not found" (Windows):** Instale o runtime com `winget install Microsoft.EdgeWebView2Runtime`.
- **"xcrun: error" (macOS):** Instale as ferramentas de linha de comando com `xcode-select --install`.
- **"cargo: command not found"** Reinstale o Rust e verifique se o diretório `$HOME/.cargo/bin` está no seu PATH.