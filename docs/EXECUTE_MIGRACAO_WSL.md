# 🚀 EXECUTE AGORA: Migração WSL para D:

## ✅ Status Atual
- Darwin funcionando: ✅ http://localhost:8091/health
- Backup criado: ✅ Git commit realizado
- Scripts prontos: ✅ Todos os arquivos criados
- /mnt/d preparado: ✅ 795GB disponíveis

## 🎯 PRÓXIMO PASSO: Migrar WSL Inteiro para D:

### 1. ABRA PowerShell como ADMINISTRADOR
```powershell
# Clique com botão direito no PowerShell > "Executar como administrador"
```

### 2. NAVEGUE para o diretório do projeto
```powershell
cd "C:\Users\[SEU_USUARIO]\AppData\Local\Packages\CanonicalGroupLimited.Ubuntu_79rhkp1fndgsc\LocalState"
# OU onde quer que esteja o kec-biomaterials-scaffolds
```

### 3. EXECUTE o script de migração
```powershell
# Se estiver no diretório do projeto:
.\migrate-wsl-to-d.ps1

# OU especifique o caminho completo:
"C:\caminho\para\kec-biomaterials-scaffolds\migrate-wsl-to-d.ps1"
```

### 4. SIGA as instruções interativas:
- ✅ Confirme quando perguntado sobre remover distribuição original
- ✅ Aguarde exportação (pode demorar 10-30 min)
- ✅ Aguarde importação no D:
- ✅ Teste quando solicitado

## 📋 O que o script FAZ automaticamente:

1. **Para WSL** completamente
2. **Exporta** distribuição atual para D:\WSL-Ubuntu\Ubuntu.tar
3. **Remove** distribuição original (com confirmação)
4. **Importa** para D:\WSL-Ubuntu\Ubuntu\
5. **Configura** como padrão
6. **Testa** funcionamento
7. **Mostra** espaço liberado

## 🎉 Resultado Esperado:

### Antes:
- **C: livre**: ~190GB
- **WSL**: No C: ocupando ~50-100GB

### Depois:
- **C: livre**: ~240-290GB (**50-100GB liberados!**)
- **WSL**: No D: usando apenas ~50GB dos 795GB disponíveis
- **Darwin**: Continua funcionando normalmente

## 🛡️ Segurança:
- ✅ **Backup automático** criado antes de remover
- ✅ **Processo reversível** se algo der errado
- ✅ **Testes automáticos** a cada etapa
- ✅ **Confirmações** antes de ações críticas

## 🚨 Se algo der errado:
```powershell
# Restaurar do backup:
wsl --import Ubuntu "C:\WSL-Ubuntu-backup" "D:\WSL-Ubuntu\Ubuntu.tar"
```

---

## 🎯 EXECUTE AGORA!

**Copie e cole no PowerShell como Administrador:**

```powershell
# Navegar para o diretório (ajuste o caminho)
cd "C:\Users\[SEU_USUARIO]\workspace\kec-biomaterials-scaffolds"

# Executar migração
.\migrate-wsl-to-d.ps1

# Seguir instruções na tela
```

**Quando terminar, volte aqui para confirmar que funcionou!** 🚀