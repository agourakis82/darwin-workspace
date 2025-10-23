# 🚀 DARWIN - Auto-Start no WSL (Windows)

**Data:** 2025-09-30
**Sistema:** WSL (Windows Subsystem for Linux)

---

## 📋 O que foi criado

Como você está usando **WSL**, que não tem systemd, foram criados scripts específicos para Windows:

1. **`start-darwin-wsl.sh`** - Script bash que roda no WSL
2. **`start-darwin-windows.bat`** - Script BAT para executar do Windows
3. **`start-darwin-windows-hidden.vbs`** - Script VBS para executar sem janela

---

## 🔧 Opção 1: Auto-Start com Windows Startup (Recomendado)

### Método 1: Usando Agendador de Tarefas do Windows

1. **Abra o Agendador de Tarefas do Windows:**
   - Pressione `Win + R`
   - Digite: `taskschd.msc`
   - Pressione Enter

2. **Criar Nova Tarefa:**
   - No menu direito, clique em "Criar Tarefa..." (não "Criar Tarefa Básica")

3. **Aba "Geral":**
   - Nome: `DARWIN Auto-Start`
   - Descrição: `Inicia DARWIN Meta-Research Brain no WSL`
   - ☑️ Marque "Executar com privilégios mais altos"
   - Configure para: Windows 10/11

4. **Aba "Disparadores":**
   - Clique em "Novo..."
   - Iniciar a tarefa: `Ao fazer logon`
   - Configurações específicas: `De qualquer usuário` (ou seu usuário)
   - Atrasar tarefa por: `1 minuto` (para dar tempo do Docker iniciar)
   - ☑️ Habilitado
   - Clique em OK

5. **Aba "Ações":**
   - Clique em "Novo..."
   - Ação: `Iniciar um programa`
   - Programa/script: `wsl`
   - Adicionar argumentos: `-d Ubuntu -u agourakis82 bash /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-darwin-wsl.sh`
   - Clique em OK

6. **Aba "Condições":**
   - ☐ Desmarque "Iniciar a tarefa apenas se o computador estiver conectado à energia CA"
   - ☑️ Marque "Ativar se a conexão de rede estiver disponível"

7. **Aba "Configurações":**
   - ☑️ Permitir que a tarefa seja executada sob demanda
   - ☑️ Executar tarefa o mais rápido possível após uma inicialização agendada ter sido perdida
   - Se a tarefa já estiver em execução: `Não iniciar uma nova instância`

8. **Clique em OK** para salvar

### Método 2: Usando Pasta de Inicialização do Windows

1. **Copie o arquivo VBS:**
   - No Windows Explorer, navegue até a pasta do DARWIN no WSL:
   ```
   \\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin
   ```

   - Copie o arquivo `start-darwin-windows-hidden.vbs` para a área de trabalho

2. **Abra a pasta Startup:**
   - Pressione `Win + R`
   - Digite: `shell:startup`
   - Pressione Enter

3. **Crie um atalho:**
   - Arraste o arquivo `.vbs` da área de trabalho para a pasta Startup
   - Ou clique com botão direito → Novo → Atalho
   - Cole o caminho do arquivo `.vbs`

---

## 🔧 Opção 2: Iniciar Manualmente

### Do Windows (CMD ou PowerShell):

```powershell
wsl -d Ubuntu -u agourakis82 bash /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-darwin-wsl.sh
```

### Do WSL:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
./start-darwin-wsl.sh
```

---

## 📊 Verificar se Está Rodando

### Do Windows (PowerShell):

```powershell
curl http://localhost:8091/health
```

### Do WSL:

```bash
curl http://localhost:8091/health
```

### No navegador:

Abra: http://localhost:8091/docs

---

## 📁 Localização dos Logs

Os logs de auto-start estão em:

**No WSL:**
```
/home/agourakis82/darwin-production/logs/autostart.log
```

**Para ver do Windows:**
```powershell
wsl cat /home/agourakis82/darwin-production/logs/autostart.log
```

---

## 🧪 Testar Auto-Start

### 1. Configure usando um dos métodos acima

### 2. Reinicie o Windows

### 3. Aguarde 1-2 minutos após login

### 4. Verifique se DARWIN está rodando:

**Do Windows PowerShell:**
```powershell
curl http://localhost:8091/health
```

**Do navegador:**
```
http://localhost:8091/docs
```

### 5. Ver logs de inicialização:

**Do WSL:**
```bash
cat /home/agourakis82/darwin-production/logs/autostart.log
```

---

## 🔍 Troubleshooting

### Problema: "Connection refused" ao acessar localhost:8091

**Verificar se WSL está rodando:**
```powershell
wsl docker ps
```

**Verificar se processo está rodando:**
```powershell
wsl ps aux | findstr uvicorn
```

**Ver logs:**
```powershell
wsl tail -f /home/agourakis82/darwin-production/logs/backend.log
```

### Problema: Docker não está disponível

**Verifique se Docker Desktop está configurado para WSL 2:**
1. Abra Docker Desktop
2. Settings → Resources → WSL Integration
3. ☑️ Enable integration with my default WSL distro
4. ☑️ Enable integration with additional distros: Ubuntu

### Problema: Tarefa não inicia no boot

**Verifique no Agendador de Tarefas:**
1. Abra Task Scheduler
2. Encontre a tarefa "DARWIN Auto-Start"
3. Veja a aba "History" para erros
4. Teste clicando em "Run" com botão direito

---

## ⚙️ Configurações Avançadas

### Ajustar tempo de espera do Docker

Edite `start-darwin-wsl.sh` e modifique:

```bash
# Aguardar Docker (máximo 60 segundos)
for i in {1..30}; do  # Mudar 30 para outro valor (ex: 60 = 120 segundos)
    if docker ps &>/dev/null; then
        break
    fi
    sleep 2
done
```

### Adicionar notificação de sucesso

Adicione ao final de `start-darwin-wsl.sh`:

```bash
# Notificar sucesso (requer notify-send instalado no WSL)
notify-send "DARWIN" "Sistema iniciado com sucesso!" 2>/dev/null || true
```

---

## 🚫 Desabilitar Auto-Start

### Se usou Agendador de Tarefas:

1. Abra Task Scheduler (`taskschd.msc`)
2. Encontre "DARWIN Auto-Start"
3. Clique com botão direito → Desabilitar (ou Excluir)

### Se usou pasta Startup:

1. Pressione `Win + R`
2. Digite: `shell:startup`
3. Delete o atalho do DARWIN

---

## 📊 Status do Sistema

### Verificar tudo de uma vez:

**Do WSL:**
```bash
echo "=== DARWIN Status ==="
echo ""
echo "Containers Docker:"
docker ps --format "table {{.Names}}\t{{.Status}}"
echo ""
echo "Backend API:"
curl -s http://localhost:8091/health | python3 -m json.tool
echo ""
echo "Processo Backend:"
ps aux | grep uvicorn | grep -v grep
```

---

## ✅ Resumo

Para WSL, a melhor forma de auto-start é:

1. **✅ Usar Agendador de Tarefas do Windows** (Método 1)
   - Mais confiável
   - Controle completo
   - Logs de execução
   - Fácil de gerenciar

2. **Ou: Usar pasta Startup** (Método 2)
   - Mais simples
   - Executar em background
   - Sem janelas aparecendo

**Ordem de inicialização:**
1. Windows inicia
2. Docker Desktop inicia (se configurado para auto-start)
3. Tarefa agendada aguarda 1 minuto
4. Script verifica se Docker está pronto
5. DARWIN inicia automaticamente

---

## 📝 Checklist de Configuração

- [ ] Docker Desktop configurado para auto-start
- [ ] Docker WSL 2 Integration habilitada
- [ ] Tarefa criada no Task Scheduler (ou atalho no Startup)
- [ ] Testado manualmente: `start-darwin-wsl.sh` funciona
- [ ] Testado reboot: Sistema inicia automaticamente
- [ ] API acessível em http://localhost:8091
- [ ] Logs sendo criados corretamente

---

**Importante para WSL:**
- O Docker Desktop precisa iniciar antes do DARWIN
- Configure Docker Desktop para iniciar automaticamente no Windows
- O script aguarda até 60 segundos pelo Docker
- Containers (Redis, Ollama, ChromaDB) iniciam automaticamente pelo Docker

---

**Criado por:** Claude Code
**Data:** 2025-09-30
**Status:** Pronto para configurar
**Sistema:** WSL2 + Windows 10/11
