# 🚀 Darwin Backend - Autostart no Windows

## 📋 Arquivos Criados

1. **`start-darwin-autostart.sh`** - Script Linux que inicia o Darwin
2. **`start-darwin.bat`** - Script Windows que chama o WSL
3. **`start-darwin-silent.vbs`** - Script VBS para execução silenciosa

---

## 🔧 Método 1: Startup Folder (Recomendado - Simples)

### Passo 1: Abrir a pasta de Startup

1. Pressione `Win + R`
2. Digite: `shell:startup`
3. Pressione Enter

### Passo 2: Criar atalho

1. Clique com botão direito na pasta que abriu
2. Escolha: **Novo → Atalho**
3. Cole este caminho:
   ```
   \\wsl.localhost\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin.bat
   ```
4. Clique em **Avançar**
5. Nome do atalho: `Darwin Backend`
6. Clique em **Concluir**

### ✅ Pronto!

Agora o Darwin vai iniciar automaticamente quando você fazer login no Windows.

---

## 🔧 Método 2: Task Scheduler (Mais Controle)

### Criar Tarefa Agendada

1. Pressione `Win + R`
2. Digite: `taskschd.msc`
3. Pressione Enter
4. No painel direito, clique em **Criar Tarefa...**

### Configurar Tarefa

**Aba "Geral":**
- Nome: `Darwin Backend Autostart`
- Descrição: `Inicia o Darwin automaticamente no boot`
- Marque: ☑ **Executar estando o usuário conectado ou não**
- Marque: ☑ **Executar com privilégios mais altos** (opcional)

**Aba "Disparadores":**
1. Clique em **Novo...**
2. Iniciar tarefa: **No logon**
3. Configurações: **Qualquer usuário** (ou escolha seu usuário)
4. Clique em **OK**

**Aba "Ações":**
1. Clique em **Novo...**
2. Ação: **Iniciar um programa**
3. Programa/script:
   ```
   \\wsl.localhost\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin.bat
   ```
4. Clique em **OK**

**Aba "Condições":**
- Desmarque: ☐ **Iniciar a tarefa somente se o computador estiver conectado à energia CA**
- Marque: ☑ **Ativar a tarefa se ela for ignorada**

**Aba "Configurações":**
- Marque: ☑ **Permitir que a tarefa seja executada sob demanda**
- Marque: ☑ **Se a tarefa falhar, reiniciar a cada: 1 minuto**

### Salvar

Clique em **OK** e digite sua senha se solicitado.

---

## 🔧 Método 3: Execução Silenciosa (Sem Janela)

Se você não quer ver a janela do terminal:

### Passo 1: Criar atalho do VBS

1. Pressione `Win + R`
2. Digite: `shell:startup`
3. Crie um atalho apontando para:
   ```
   \\wsl.localhost\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin-silent.vbs
   ```

### Passo 2: Ajustar propriedades do atalho

1. Clique com botão direito no atalho
2. Propriedades
3. Altere "Executar" para: **Minimizada**
4. OK

---

## 🧪 Testar Autostart

### Teste Manual

Execute este comando no PowerShell ou CMD:
```bat
\\wsl.localhost\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin.bat
```

Ou no WSL:
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
./start-darwin-autostart.sh
```

### Verificar se está rodando

Abra o navegador e acesse:
```
http://localhost:8091/health
```

Ou via curl:
```bash
curl http://localhost:8091/health
```

---

## 📊 Logs

Os logs de autostart ficam em:
```
/tmp/darwin_autostart_YYYYMMDD_HHMMSS.log
```

Para ver o último log:
```bash
tail -50 /tmp/darwin_autostart_*.log | head -100
```

---

## 🛑 Como Desabilitar Autostart

### Se usou Método 1 (Startup Folder):
1. Pressione `Win + R`
2. Digite: `shell:startup`
3. Delete o atalho do Darwin

### Se usou Método 2 (Task Scheduler):
1. Pressione `Win + R`
2. Digite: `taskschd.msc`
3. Encontre "Darwin Backend Autostart"
4. Clique com botão direito → **Desabilitar** ou **Excluir**

---

## 🔧 Troubleshooting

### Darwin não inicia

1. Verifique se o WSL está funcionando:
   ```powershell
   wsl --list --verbose
   ```

2. Verifique o log:
   ```bash
   tail -100 /tmp/darwin_autostart_*.log
   ```

3. Teste manualmente:
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
   ./start-darwin-autostart.sh
   ```

### WSL não encontrado

Se o caminho `\\wsl.localhost\Ubuntu\...` não funcionar, tente:
```
\\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\backend\kec_unified_api\start-darwin.bat
```

### Script não executa

Certifique-se que o script tem permissão de execução:
```bash
chmod +x /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/start-darwin-autostart.sh
```

---

## ✅ Status

Após configurar, reinicie o Windows e verifique:

```bash
# No WSL, verificar se está rodando:
ps aux | grep uvicorn | grep 8091

# Ou via curl:
curl http://localhost:8091/health
```

Se aparecer:
```json
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  ...
}
```

**✅ Autostart configurado com sucesso!** 🎉
