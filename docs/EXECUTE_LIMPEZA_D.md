# 🧹 EXECUTE AGORA: Limpeza D: Drive

## ✅ O Que Aconteceu
Durante a migração WSL, o D: ficou **100% cheio** devido a arquivos temporários não removidos.

## 🎯 Este Script Vai Liberar ~506GB

### 📋 Arquivos que serão removidos:
1. **`D:\WSL-Ubuntu\Ubuntu-22.04.tar`** (506GB) - Export duplicado da migração
2. **`D:\Ubuntu2204.zip`** (1.1GB) - Zip desnecessário
3. **`D:\staging_ws\`** - Workspace staging antigo (com confirmação)
4. **`D:\development\workspace\`** - Workspace duplicado (com confirmação)

### ✅ Segurança:
- ✅ Seu WSL atual está funcionando em **G:\WSL\** (intacto)
- ✅ Seu workspace KEC está em **~/workspace/** (intacto)
- ✅ Backups automáticos em **G:\strategic-backup/** (intactos)
- ✅ Script pede confirmação antes de remover diretórios

---

## 🚀 EXECUTAR AGORA:

### 1. ABRA PowerShell como ADMINISTRADOR
```
Clique com botão direito no PowerShell > "Executar como administrador"
```

### 2. NAVEGUE para o projeto
```powershell
cd C:\Users\demet\workspace\kec-biomaterials-scaffolds
# OU onde estiver o projeto
```

### 3. EXECUTE o script de limpeza
```powershell
.\cleanup-d-drive.ps1
```

### 4. SIGA as instruções:
- Confirme quando perguntado sobre diretórios
- Aguarde a remoção (arquivos grandes podem demorar)
- Veja o espaço liberado ao final

---

## 📊 Resultado Esperado:

### ANTES:
```
D:\    954GB usado / 0GB livre (100%) ⚠️
```

### DEPOIS:
```
D:\    ~450GB usado / ~500GB livre (47%) ✅
```

---

## 🎉 Benefícios:

1. **~506GB liberados** em D:
2. **WSL pode criar novos arquivos** sem erros
3. **Docker pode funcionar** normalmente
4. **Darwin pode usar volumes** em D:\darwin-data\

---

## ⚠️ Se Algo Der Errado:

Seus dados estão seguros em:
- **WSL**: `G:\WSL\ws.ext4` (118GB)
- **Workspace**: Funcionando em `~/workspace/`
- **Backups**: `G:\strategic-backup\code-repositories\active_20250930_020002\`

Para restaurar workspace se necessário:
```bash
cd ~
tar -xzf /mnt/g/WSL/kec_workspace.tar
```

---

## 🚀 EXECUTE AGORA NO POWERSHELL:

```powershell
cd C:\Users\demet\workspace\kec-biomaterials-scaffolds
.\cleanup-d-drive.ps1
```

**Volte aqui quando terminar para continuarmos!** ✅