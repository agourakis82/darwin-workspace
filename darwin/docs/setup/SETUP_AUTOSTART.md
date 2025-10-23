# 🚀 DARWIN - Configuração de Auto-Start

**Data:** 2025-09-30

---

## 📋 O que foi criado

Foram criados 2 arquivos para configurar o DARWIN para iniciar automaticamente:

1. **`darwin.service`** - Arquivo de serviço systemd
2. **`setup-autostart.sh`** - Script de instalação automática

---

## 🔧 Opção 1: Instalação Automática (Recomendado)

Execute o script de setup com sudo:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
sudo ./setup-autostart.sh
```

O script irá:
- ✅ Copiar `darwin.service` para `/etc/systemd/system/`
- ✅ Configurar permissões corretas
- ✅ Recarregar systemd
- ✅ Habilitar o serviço para iniciar no boot

---

## 🔧 Opção 2: Instalação Manual

Se preferir fazer manualmente, execute estes comandos:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin

# 1. Copiar arquivo de serviço
sudo cp darwin.service /etc/systemd/system/darwin.service

# 2. Configurar permissões
sudo chmod 644 /etc/systemd/system/darwin.service

# 3. Recarregar systemd
sudo systemctl daemon-reload

# 4. Habilitar para iniciar no boot
sudo systemctl enable darwin.service

# 5. (Opcional) Iniciar agora
sudo systemctl start darwin.service
```

---

## 📊 Gerenciamento do Serviço

Após a instalação, você pode gerenciar o DARWIN usando systemctl:

### Iniciar DARWIN
```bash
sudo systemctl start darwin
```

### Parar DARWIN
```bash
sudo systemctl stop darwin
```

### Reiniciar DARWIN
```bash
sudo systemctl restart darwin
```

### Ver Status
```bash
sudo systemctl status darwin
```

### Ver Logs em Tempo Real
```bash
sudo journalctl -u darwin -f
```

### Ver Últimas 100 Linhas de Log
```bash
sudo journalctl -u darwin -n 100
```

### Desabilitar Auto-Start (se necessário)
```bash
sudo systemctl disable darwin
```

---

## 🔍 Verificar se Auto-Start Está Habilitado

```bash
systemctl is-enabled darwin
```

**Resposta esperada:** `enabled`

---

## 📁 Localização dos Logs

O serviço systemd criará logs em:

- **Logs do systemd:** `/home/agourakis82/darwin-production/logs/systemd.log`
- **Erros do systemd:** `/home/agourakis82/darwin-production/logs/systemd-error.log`
- **Logs da aplicação:** `/home/agourakis82/darwin-production/logs/backend.log`

---

## 🧪 Testar Auto-Start

Para testar se o auto-start está funcionando:

### 1. Habilitar o serviço
```bash
sudo systemctl enable darwin
```

### 2. Reiniciar o computador
```bash
sudo reboot
```

### 3. Após reiniciar, verificar status
```bash
systemctl status darwin
```

### 4. Verificar se API está respondendo
```bash
curl http://localhost:8091/health
```

---

## ⚙️ Detalhes do Serviço

O arquivo `darwin.service` configura:

- **Tipo:** Forking (inicia processo em background)
- **Usuário:** agourakis82
- **Diretório:** `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin`
- **Comando Start:** `./start-production.sh`
- **Comando Stop:** `pkill -f "uvicorn app.main"`
- **Dependências:** Aguarda `docker.service` estar ativo
- **Restart:** Automático em caso de falha (espera 10s)

---

## 🔄 Ordem de Inicialização no Boot

Quando o computador reinicia, a seguinte ordem é respeitada:

1. **Docker service** inicia primeiro
2. **Containers Docker** (Redis, Ollama, ChromaDB) iniciam
3. **DARWIN service** aguarda Docker estar pronto
4. **Backend API** inicia via `start-production.sh`

---

## ⚠️ Possíveis Problemas e Soluções

### Problema: "Failed to start darwin.service"

**Verificar logs:**
```bash
sudo journalctl -u darwin -n 50
```

**Causas comuns:**
- Docker não iniciou ainda → Aguarde 1-2 minutos
- Containers não estão rodando → Execute `docker-compose up -d` manualmente
- Permissões incorretas → Verifique dono dos arquivos

### Problema: API não responde após boot

**Verificar se containers estão rodando:**
```bash
docker ps
```

**Verificar logs do backend:**
```bash
tail -f /home/agourakis82/darwin-production/logs/backend.log
```

**Iniciar manualmente se necessário:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
./start-production.sh
```

---

## 🚫 Remover Auto-Start

Se você quiser desabilitar o auto-start:

```bash
# 1. Desabilitar serviço
sudo systemctl disable darwin

# 2. Parar serviço (se estiver rodando)
sudo systemctl stop darwin

# 3. (Opcional) Remover arquivo de serviço
sudo rm /etc/systemd/system/darwin.service
sudo systemctl daemon-reload
```

---

## ✅ Conclusão

Após configurar o auto-start:

- ✅ DARWIN iniciará automaticamente quando você reiniciar o computador
- ✅ Docker e containers serão verificados antes de iniciar
- ✅ Logs serão salvos automaticamente
- ✅ Restart automático em caso de falha
- ✅ Fácil gerenciamento via `systemctl`

---

**Instruções criadas por:** Claude Code
**Data:** 2025-09-30
**Status:** Pronto para usar
