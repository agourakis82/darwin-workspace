# 🚀 Guia de Migração Completa WSL + Darwin para D:

## Por que migrar?

- **C: atual**: 190GB livres (81% usado)
- **D: disponível**: 795GB livres (17% usado)
- **WSL + repositórios**: ~50-100GB
- **Benefício**: Liberar espaço significativo no SSD principal

## 📋 Processo de Migração

### Fase 1: Preparação (5 min)
```bash
# 1. Confirmar Darwin funcionando
curl http://localhost:8091/health
curl http://localhost:3001

# 2. Fazer backup final
cd ~/workspace/kec-biomaterials-scaffolds
git add . && git commit -m "Pre-migration backup"
```

### Fase 2: Migração WSL (15-30 min)
**Execute no PowerShell como Administrador:**
```powershell
# 1. Navegar para o diretório
cd C:\caminho\para\kec-biomaterials-scaffolds

# 2. Executar migração
.\migrate-wsl-to-d.ps1

# 3. Seguir as instruções interativas
```

**O que o script faz:**
- ✅ Para WSL completamente
- ✅ Exporta distribuição atual (~20-50GB)
- ✅ Move para D:\WSL-Ubuntu
- ✅ Reimporta WSL apontando para D:
- ✅ Configura como padrão
- ✅ Testa funcionamento

### Fase 3: Migração Repositórios (10-20 min)
**Execute no novo WSL:**
```bash
# 1. Abrir novo terminal WSL (já no D:)
wsl

# 2. Navegar para o workspace
cd ~/workspace/kec-biomaterials-scaffolds

# 3. Executar migração de repositórios
./migrate-repos-to-d.sh
```

**O que o script faz:**
- ✅ Para containers Docker
- ✅ Cria backup em D:\development\backups
- ✅ Sincroniza repositórios para D:\development\workspace
- ✅ Cria links simbólicos transparentes
- ✅ Reinicia Darwin na nova localização
- ✅ Testa funcionamento completo

## 🎯 Resultado Final

### Estrutura no D:
```
D:\
├── WSL-Ubuntu\               # Sistema WSL completo
├── development\
│   ├── workspace\           # Todos os repositórios
│   │   └── kec-biomaterials-scaffolds\
│   ├── backups\            # Backups automáticos
│   └── docker-data\        # Cache Docker extra
└── darwin-data\            # Dados Darwin (já funcionando)
    ├── redis\
    ├── ollama\
    ├── jupyter\
    └── ...
```

### Benefícios:
- ✅ **50-100GB liberados** no C:
- ✅ **795GB disponíveis** para desenvolvimento
- ✅ **Zero downtime** - Darwin continua funcionando
- ✅ **Transparente** - caminhos continuam iguais via links
- ✅ **Reversível** - backups automáticos criados

## 🔧 Verificação Pós-Migração

```bash
# 1. Verificar localização WSL
wsl --list --verbose

# 2. Verificar repositórios
cd ~/workspace/kec-biomaterials-scaffolds
pwd  # Deve mostrar link para D:

# 3. Verificar Darwin
curl http://localhost:8091/health
curl http://localhost:3001

# 4. Verificar espaços
df -h / /mnt/d
```

## 🛡️ Segurança

- **Backups automáticos** criados antes de qualquer mudança
- **Processo reversível** - pode voltar aos backups
- **Testes automáticos** em cada etapa
- **Paradas graceful** de todos os serviços

## 🚨 Troubleshooting

### Se WSL não funcionar:
```powershell
# Importar backup
wsl --import Ubuntu C:\WSL-Ubuntu-backup D:\backups\Ubuntu.tar
```

### Se repositórios não funcionarem:
```bash
# Restaurar do backup
rm ~/workspace
mv ~/workspace.old ~/workspace
```

### Se Darwin não funcionar:
```bash
# Usar configuração local-hybrid original
docker-compose -f docker-compose.local-hybrid.yml up -d
```

---

**⚡ Pronto para executar?**
1. Salve seu trabalho atual
2. Execute os scripts na ordem
3. Aproveite os 795GB no D: ! 🎉