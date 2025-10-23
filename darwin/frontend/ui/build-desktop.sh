#!/bin/bash
# Build script for DARWIN Desktop Apps (Windows + Mac)

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  DARWIN Meta-Research Brain - Desktop Build                     ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found! Please install Node.js first.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Node.js found:${NC} $(node --version)"

# Check Rust (required for Tauri)
if ! command -v rustc &> /dev/null; then
    echo -e "${YELLOW}⚠ Rust not found! Installing Rust...${NC}"
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source $HOME/.cargo/env
fi

echo -e "${GREEN}✓ Rust found:${NC} $(rustc --version)"

# Install dependencies
echo ""
echo -e "${YELLOW}[1/5] Installing dependencies...${NC}"
npm install

# Build Next.js for production
echo ""
echo -e "${YELLOW}[2/5] Building Next.js app...${NC}"
npm run build

# Export static files
echo ""
echo -e "${YELLOW}[3/5] Exporting static files...${NC}"
npm run export

# Check Tauri CLI
echo ""
echo -e "${YELLOW}[4/5] Checking Tauri CLI...${NC}"
if ! command -v cargo-tauri &> /dev/null; then
    echo "Installing Tauri CLI..."
    cargo install tauri-cli
fi

# Build Tauri app for all platforms
echo ""
echo -e "${YELLOW}[5/5] Building desktop apps...${NC}"
echo ""
echo "This will create installers for:"
echo "  • Windows (.exe, .msi)"
echo "  • macOS (.dmg, .app)"
echo "  • Linux (.deb, .AppImage)"
echo ""
echo "Note: You can only build for your current platform unless you have"
echo "cross-compilation setup. To build for other platforms, run this"
echo "script on that platform."
echo ""

# Ask which platforms to build
read -p "Build for which platforms? (all/windows/mac/linux) [all]: " PLATFORM
PLATFORM=${PLATFORM:-all}

case $PLATFORM in
    all)
        npm run tauri:build
        ;;
    windows)
        npm run tauri:build -- --target x86_64-pc-windows-msvc
        ;;
    mac)
        npm run tauri:build -- --target x86_64-apple-darwin
        npm run tauri:build -- --target aarch64-apple-darwin
        ;;
    linux)
        npm run tauri:build -- --target x86_64-unknown-linux-gnu
        ;;
    *)
        echo -e "${RED}Invalid platform: $PLATFORM${NC}"
        exit 1
        ;;
esac

# Show output location
echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  ✅ Build Complete!                                              ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "Installers are located in:"
echo "  src-tauri/target/release/bundle/"
echo ""
echo "Windows installers:"
echo "  • NSIS installer: .../bundle/nsis/*.exe"
echo "  • MSI installer:  .../bundle/msi/*.msi"
echo ""
echo "macOS installers:"
echo "  • DMG:  .../bundle/dmg/*.dmg"
echo "  • App:  .../bundle/macos/*.app"
echo ""
echo "Linux packages:"
echo "  • DEB:      .../bundle/deb/*.deb"
echo "  • AppImage: .../bundle/appimage/*.AppImage"
echo ""
