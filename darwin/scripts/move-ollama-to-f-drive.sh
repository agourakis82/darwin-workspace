#!/bin/bash
# Move Ollama models to F: drive and configure Ollama to use it

set -e

echo "🔄 Moving Ollama models to F: drive..."

# Stop Ollama service if running
echo "Stopping Ollama service..."
systemctl --user stop ollama 2>/dev/null || pkill ollama || true
sleep 2

# Source and destination
SOURCE_DIR="$HOME/.ollama/models"
DEST_DIR="/mnt/f/ml-models/ollama"

# Check source exists and has content
if [ ! -d "$SOURCE_DIR" ]; then
    echo "❌ Error: $SOURCE_DIR not found"
    exit 1
fi

SOURCE_SIZE=$(du -sh "$SOURCE_DIR" | cut -f1)
echo "📦 Current models size: $SOURCE_SIZE"

# Create destination if needed
mkdir -p "$DEST_DIR"

# Check if already moved
if [ -L "$SOURCE_DIR" ]; then
    echo "✅ Models already linked to F: drive"
    ls -lah "$SOURCE_DIR"
    exit 0
fi

# Move models to F: drive
echo "📁 Moving models from $SOURCE_DIR to $DEST_DIR..."
rsync -av --progress "$SOURCE_DIR/" "$DEST_DIR/"

# Verify copy
if [ $? -eq 0 ]; then
    echo "✅ Models copied successfully"

    # Backup original directory
    echo "💾 Backing up original directory..."
    mv "$SOURCE_DIR" "${SOURCE_DIR}.backup"

    # Create symlink
    echo "🔗 Creating symlink..."
    ln -s "$DEST_DIR" "$SOURCE_DIR"

    echo "✅ Symlink created: $SOURCE_DIR -> $DEST_DIR"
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
    echo "✅ Migration complete!"
    echo "📊 Disk usage on F: drive:"
    du -sh "$DEST_DIR"
    echo ""
    echo "🚀 You can now start Ollama with: systemctl --user start ollama"
    echo "   Or manually: OLLAMA_MODELS=/mnt/f/ml-models/ollama ollama serve"

else
    echo "❌ Error copying models"
    exit 1
fi
