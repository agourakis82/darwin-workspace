#!/bin/bash
# Finalizar migração Ollama após rsync completar

set -e

echo "🔍 Verificando migração Ollama..."

# Wait for rsync to finish
while pgrep -f "rsync.*ollama" > /dev/null; do
    SIZE=$(du -sh /mnt/f/ml-models/ollama 2>/dev/null | cut -f1)
    echo "  📦 Copiado: $SIZE..."
    sleep 5
done

echo "✅ Rsync completed!"

SOURCE_DIR="$HOME/.ollama/models"
DEST_DIR="/mnt/f/ml-models/ollama"

# Verify destination
DEST_SIZE=$(du -sh "$DEST_DIR" | cut -f1)
echo "📊 Tamanho final em F: drive: $DEST_SIZE"

# Backup original directory
if [ ! -d "${SOURCE_DIR}.backup" ] && [ -d "$SOURCE_DIR" ]; then
    echo "💾 Criando backup da pasta original..."
    mv "$SOURCE_DIR" "${SOURCE_DIR}.backup"
fi

# Create symlink if not exists
if [ ! -L "$SOURCE_DIR" ]; then
    echo "🔗 Criando symlink..."
    ln -s "$DEST_DIR" "$SOURCE_DIR"
    echo "✅ Symlink criado: $SOURCE_DIR -> $DEST_DIR"
fi

ls -lah "$SOURCE_DIR"

# Configure environment variable
OLLAMA_ENV_FILE="$HOME/.config/ollama/ollama.env"
mkdir -p "$(dirname $OLLAMA_ENV_FILE)"

if ! grep -q "OLLAMA_MODELS" "$OLLAMA_ENV_FILE" 2>/dev/null; then
    echo "OLLAMA_MODELS=/mnt/f/ml-models/ollama" >> "$OLLAMA_ENV_FILE"
    echo "✅ Added OLLAMA_MODELS to $OLLAMA_ENV_FILE"
fi

# Update systemd service if exists
SERVICE_FILE="$HOME/.config/systemd/user/ollama.service"
if [ -f "$SERVICE_FILE" ]; then
    if ! grep -q "Environment=OLLAMA_MODELS" "$SERVICE_FILE"; then
        sed -i '/\[Service\]/a Environment="OLLAMA_MODELS=/mnt/f/ml-models/ollama"' "$SERVICE_FILE"
        systemctl --user daemon-reload
        echo "✅ Updated systemd service"
    fi
fi

echo ""
echo "✅ Migração Ollama completa!"
echo "📊 Espaço em F: drive:"
echo "   Ollama: $DEST_SIZE"
df -h /mnt/f | tail -1
echo ""
echo "🚀 Você pode agora:"
echo "   - Testar: ollama list"
echo "   - Ou iniciar serviço: systemctl --user start ollama"
echo "   - Ou manualmente: ollama serve"
echo ""
echo "⚠️  O diretório original foi renomeado para: ${SOURCE_DIR}.backup"
echo "   Você pode deletá-lo depois de verificar que tudo funciona:"
echo "   rm -rf ${SOURCE_DIR}.backup"
