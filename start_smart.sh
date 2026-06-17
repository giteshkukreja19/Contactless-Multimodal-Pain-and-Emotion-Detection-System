#!/bin/bash
# Healthcare Monitoring System - Quick Start Script

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     AI Healthcare Monitoring System - Quick Starter        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔄 Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing dependencies..."
pip install -q -r requirements_smart.txt

echo ""
echo "✓ Setup complete!"
echo ""

# Get IP address
echo "🌐 Detecting network IP..."
IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | head -1)

if [ -z "$IP" ]; then
    # Fallback for Linux
    IP=$(hostname -I | awk '{print $1}')
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    SYSTEM READY TO START                    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Starting server..."
echo ""
echo "📊 DASHBOARD (Laptop):"
echo "   → http://localhost:5001"
echo "   → http://$IP:5001"
echo ""
echo "📱 PATIENT MONITOR (Mobile):"
echo "   → http://$IP:5001/monitor"
echo ""
echo "🔌 API Endpoint:"
echo "   → POST http://$IP:5001/api/upload_frame"
echo ""
echo "💡 Tips:"
echo "   • On mobile: Enter server '$IP:5001' (no http://)"
echo "   • Make sure both devices are on same network"
echo "   • Stop with: Ctrl+C"
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

python app_smart.py
