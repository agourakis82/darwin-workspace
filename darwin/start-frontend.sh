#!/bin/bash

echo "🎨 Darwin Frontend - Quick Start"
echo "================================="
echo ""

# Check if backend is running
if curl -s http://localhost:8091/health > /dev/null 2>&1; then
    echo "✅ Backend is running on port 8091"
else
    echo "❌ Backend is NOT running!"
    echo ""
    echo "Starting backend first..."
    cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
    nohup python3 start_server.py > /tmp/darwin_backend.log 2>&1 &
    echo "⏳ Waiting for backend to start..."
    sleep 5
    
    if curl -s http://localhost:8091/health > /dev/null 2>&1; then
        echo "✅ Backend started successfully"
    else
        echo "❌ Backend failed to start. Check logs:"
        echo "   tail -f /tmp/darwin_backend.log"
        exit 1
    fi
fi

echo ""
echo "🚀 Starting frontend on port 3000..."
echo ""
echo "📍 URLs:"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8091"
echo ""
echo "📄 Pages available:"
echo "   • Dashboard:    /darwin-pro"
echo "   • Biomaterials: /darwin-pro/biomaterials"
echo "   • Analytics:    /darwin-pro/analytics"
echo ""
echo "Press Ctrl+C to stop"
echo "================================="
echo ""

cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui
npm run dev
