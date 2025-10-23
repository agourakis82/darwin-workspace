#!/bin/bash
# Build DARWIN 2.0 Docker Images

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║        🐳 DARWIN 2.0 - BUILD DOCKER IMAGES                   ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Build Darwin Core
echo "🧠 [1/2] Building darwin-core:2.0.0..."
if [ -f darwin-core/Dockerfile ]; then
    docker build -t darwin-core:2.0.0 darwin-core/
    echo "✅ darwin-core:2.0.0 built"
else
    echo "❌ darwin-core/Dockerfile not found"
fi
echo ""

# Build Biomaterials Plugin
echo "🔬 [2/2] Building darwin-plugin-biomaterials:2.0.0..."
if [ -f darwin-plugin-biomaterials/Dockerfile ]; then
    docker build -t darwin-plugin-biomaterials:2.0.0 darwin-plugin-biomaterials/
    echo "✅ darwin-plugin-biomaterials:2.0.0 built"
else
    echo "❌ darwin-plugin-biomaterials/Dockerfile not found"
fi
echo ""

# Optional: Frontend
if [ -f darwin-plugin-frontend/Dockerfile ]; then
    echo "🖥️  [Optional] Building darwin-plugin-frontend:2.0.0..."
    docker build -t darwin-plugin-frontend:2.0.0 darwin-plugin-frontend/
    echo "✅ darwin-plugin-frontend:2.0.0 built"
fi
echo ""

# Import images to K3s
echo "📦 Importing images to K3s..."
echo "Urso1982" | sudo -S k3s ctr images import <(docker save darwin-core:2.0.0) || \
    docker save darwin-core:2.0.0 | echo "Urso1982" | sudo -S k3s ctr images import -

docker save darwin-plugin-biomaterials:2.0.0 | echo "Urso1982" | sudo -S k3s ctr images import -

echo ""
echo "✅ Listando imagens no K3s..."
echo "Urso1982" | sudo -S k3s ctr images ls | grep darwin

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║              ✅ IMAGES BUILD COMPLETO!                       ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "Próximo: ./deploy.sh (ou pods vão atualizar automaticamente)"

