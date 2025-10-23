#!/bin/bash

# Script para configurar storage Docker em /mnt/d usando disco virtual ext4
# Isso resolve o problema de permissões NTFS

set -e

echo "=== Configurando Storage Docker em /mnt/d ==="

# 1. Criar arquivo de disco virtual de 200GB em /mnt/d
echo "Criando disco virtual de 200GB em /mnt/d..."
VDISK_PATH="/mnt/d/docker-storage.img"
MOUNT_POINT="/mnt/docker-ext4"

# Verificar se já existe
if [ -f "$VDISK_PATH" ]; then
    echo "Disco virtual já existe em $VDISK_PATH"
else
    echo "Criando arquivo de disco virtual (isso pode demorar alguns minutos)..."
    dd if=/dev/zero of="$VDISK_PATH" bs=1G count=200 status=progress

    echo "Formatando como ext4..."
    mkfs.ext4 "$VDISK_PATH"
fi

# 2. Criar ponto de montagem
echo "Criando ponto de montagem..."
sudo mkdir -p "$MOUNT_POINT"

# 3. Montar o disco virtual
echo "Montando disco virtual..."
if mount | grep -q "$MOUNT_POINT"; then
    echo "Disco já está montado"
else
    sudo mount -o loop "$VDISK_PATH" "$MOUNT_POINT"
fi

# 4. Configurar montagem automática no boot
echo "Configurando montagem automática..."
if ! grep -q "$VDISK_PATH" /etc/fstab; then
    echo "$VDISK_PATH $MOUNT_POINT ext4 loop,defaults 0 0" | sudo tee -a /etc/fstab
fi

# 5. Criar estrutura de diretórios
echo "Criando estrutura de diretórios..."
sudo mkdir -p "$MOUNT_POINT/darwin-data"/{postgres,redis,ollama,chroma,jupyter,api}
sudo chmod -R 777 "$MOUNT_POINT/darwin-data"

echo ""
echo "=== Configuração Completa! ==="
echo ""
echo "Disco virtual ext4 de 200GB criado em: $VDISK_PATH"
echo "Montado em: $MOUNT_POINT"
echo ""
echo "Para usar com Docker Compose, atualize seus volumes para:"
echo "  - $MOUNT_POINT/darwin-data/postgres:/var/lib/postgresql/data"
echo "  - $MOUNT_POINT/darwin-data/redis:/data"
echo "  - etc..."
echo ""
echo "Espaço disponível:"
df -h "$MOUNT_POINT"