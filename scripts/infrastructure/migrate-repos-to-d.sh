#!/bin/bash

# Script para migrar repositórios para D: após migração do WSL
# Execute DEPOIS de migrar o WSL para D:

set -e

echo "=== Migração de Repositórios para D: ==="
echo ""

# Configurações
WORKSPACE_SOURCE="$HOME/workspace"
WORKSPACE_TARGET="/mnt/d/development/workspace"
BACKUP_DIR="/mnt/d/development/backups/$(date +%Y%m%d_%H%M%S)"

echo "1. Verificando espaços disponíveis..."
df -h / /mnt/d | grep -E "^/|Filesystem"
echo ""

echo "2. Criando estrutura de diretórios em D:..."
mkdir -p "$WORKSPACE_TARGET"
mkdir -p "$BACKUP_DIR"
mkdir -p "/mnt/d/development/docker-data"
mkdir -p "/mnt/d/development/cache"
echo "Estrutura criada em D:"
ls -la /mnt/d/development/
echo ""

echo "3. Parando containers Docker..."
cd "$WORKSPACE_SOURCE/kec-biomaterials-scaffolds"
if [ -f "docker-compose.hybrid-storage.yml" ]; then
    docker-compose -f docker-compose.hybrid-storage.yml down
fi
echo ""

echo "4. Criando backup dos repositórios atuais..."
echo "Backup será salvo em: $BACKUP_DIR"
tar -czf "$BACKUP_DIR/workspace-backup.tar.gz" -C "$HOME" workspace
echo "Backup criado: $(ls -lh $BACKUP_DIR/workspace-backup.tar.gz)"
echo ""

echo "5. Sincronizando repositórios para D:..."
echo "Origem: $WORKSPACE_SOURCE"
echo "Destino: $WORKSPACE_TARGET"

# Usar rsync para preservar permissões e fazer sync incremental
rsync -avz --progress "$WORKSPACE_SOURCE/" "$WORKSPACE_TARGET/"

echo ""
echo "6. Verificando sincronização..."
SOURCE_SIZE=$(du -sh "$WORKSPACE_SOURCE" | cut -f1)
TARGET_SIZE=$(du -sh "$WORKSPACE_TARGET" | cut -f1)
echo "Tamanho origem: $SOURCE_SIZE"
echo "Tamanho destino: $TARGET_SIZE"
echo ""

echo "7. Criando link simbólico..."
mv "$WORKSPACE_SOURCE" "${WORKSPACE_SOURCE}.old"
ln -sf "$WORKSPACE_TARGET" "$WORKSPACE_SOURCE"
echo "Link simbólico criado: $WORKSPACE_SOURCE -> $WORKSPACE_TARGET"
echo ""

echo "8. Testando acesso aos repositórios..."
cd "$WORKSPACE_SOURCE/kec-biomaterials-scaffolds"
pwd
git status --porcelain | head -5
echo ""

echo "9. Reiniciando Darwin em nova localização..."
docker-compose -f docker-compose.hybrid-storage.yml up -d
echo ""

echo "10. Aguardando serviços iniciarem..."
sleep 30
docker ps --format "table {{.Names}}\t{{.Status}}"
echo ""

echo "11. Testando Darwin..."
curl -s http://localhost:8090/health | jq .
echo ""

# Verificar espaço liberado
echo "12. Verificando espaço liberado..."
df -h / | head -2
echo ""

echo "=== MIGRAÇÃO DE REPOSITÓRIOS CONCLUÍDA! ==="
echo ""
echo "Sumário:"
echo "- Repositórios agora em: $WORKSPACE_TARGET"
echo "- Link simbólico: $WORKSPACE_SOURCE -> $WORKSPACE_TARGET"
echo "- Backup em: $BACKUP_DIR"
echo "- Workspace antigo em: ${WORKSPACE_SOURCE}.old (pode remover depois)"
echo ""
echo "Para remover workspace antigo (CUIDADO!):"
echo "rm -rf ${WORKSPACE_SOURCE}.old"
echo ""
echo "Darwin acessível em:"
echo "- API: http://localhost:8090"
echo "- Web: http://localhost:3001"
echo "- Jupyter: http://localhost:8888"