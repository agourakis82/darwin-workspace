#!/bin/bash
# Start DARWIN 2.0 in Production Mode with Cloudflare Tunnel

set -euo pipefail

echo "🚀 DARWIN 2.0 - Production Startup"
echo ""

# 1. Kill existing processes
echo "🧹 Cleaning up old processes..."
pkill -f "port-forward.*darwin-core" || true
pkill -f "cloudflared tunnel" || true
pkill -f "python.*web-server" || true
pkill -f "python.*secure-web-server" || true
sleep 2

# 2. Start port-forward
echo "🔌 Starting port-forward (localhost:8090)..."
kubectl port-forward -n darwin svc/darwin-core 8090:8090 &>/dev/null &
PF_PID=$!
sleep 5

# Test local connection
if curl -s http://localhost:8090/api/v1/health &>/dev/null; then
    echo "✅ Local API accessible (PID: $PF_PID)"
else
    echo "❌ Local API not responding"
    exit 1
fi

# 3. Start Secure Web Server
echo "🔒 Starting SECURE Web Server (localhost:8092)..."
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Set security environment variables (change these!)
export DARWIN_ADMIN_USER=${DARWIN_ADMIN_USER:-"admin"}
export DARWIN_ADMIN_PASS=${DARWIN_ADMIN_PASS:-"$(openssl rand -base64 32)"}
export DARWIN_SECRET_KEY=${DARWIN_SECRET_KEY:-$(openssl rand -base64 64)}

echo "🔐 Generated credentials:"
echo "   User: $DARWIN_ADMIN_USER"
echo "   Pass: $DARWIN_ADMIN_PASS"
echo "   (Save these credentials!)"

python3 secure-web-server.py &>/tmp/darwin-web.log &
WEB_PID=$!
sleep 3

# 4. Start Cloudflare Tunnel
echo "🌐 Starting Cloudflare Tunnel..."
cloudflared tunnel --config cloudflare-tunnel-darwin.yaml run &>/tmp/cloudflared-darwin.log &
TUNNEL_PID=$!
sleep 5

echo "✅ Cloudflare Tunnel started (PID: $TUNNEL_PID)"
echo "✅ Web Server started (PID: $WEB_PID)"
echo ""

# 5. Test external access
echo "🧪 Testing external access..."
sleep 3
if curl -s https://api.agourakis.med.br/api/v1/health &>/dev/null; then
    echo "✅ api.agourakis.med.br is live!"
else
    echo "⏳ DNS propagating... (may take a few minutes)"
    echo "   Test manually: curl https://api.agourakis.med.br/api/v1/health"
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║         🎉 DARWIN 2.0 PRODUCTION READY 🎉                    ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Access Points:"
echo "   🔹 API Local:    http://localhost:8090"
echo "   🔹 API Public:   https://api.agourakis.med.br/api"
echo "   🔹 Web Interface: https://api.agourakis.med.br (REQUIRES LOGIN)"
echo "   🔹 Extension:    https://api.agourakis.med.br/extension"
echo ""
echo "🔒 Security Features:"
echo "   ✅ Session-based authentication"
echo "   ✅ Rate limiting (100 req/hour per IP)"
echo "   ✅ Secure cookies (HttpOnly, Secure, SameSite)"
echo "   ✅ CSRF protection"
echo "   ✅ Security headers (CSP, XSS, Frame protection)"
echo ""
echo "📦 Running Processes:"
echo "   Port-forward: $PF_PID"
echo "   Web Server:   $WEB_PID"
echo "   Tunnel:       $TUNNEL_PID"
echo ""
echo "🛑 To stop:"
echo "   kill $PF_PID $WEB_PID $TUNNEL_PID"
echo ""
echo "📝 Logs:"
echo "   Web:    tail -f /tmp/darwin-web.log"
echo "   Tunnel: tail -f /tmp/cloudflared-darwin.log"
echo "   Core:   kubectl logs -n darwin deployment/darwin-core -f"
echo ""

