#!/bin/bash
# Healthcare Monitor — Linux / macOS / Raspberry Pi launcher
# Usage: bash start.sh
# Or make executable: chmod +x start.sh && ./start.sh

echo ""
echo "============================================"
echo "  Healthcare Monitor — Starting on port 5001"
echo "============================================"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "ERROR: python3 not found. Install with:"
    echo "  sudo apt install python3 python3-pip   (Raspberry Pi / Ubuntu)"
    echo "  brew install python3                   (macOS)"
    exit 1
fi

# Detect Raspberry Pi
IS_PI=0
if grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null || uname -m | grep -qE "armv|aarch64"; then
    IS_PI=1
fi

# Install dependencies
echo "Checking / installing dependencies..."
if [ "$IS_PI" -eq 1 ]; then
    echo "[Raspberry Pi detected] Using headless OpenCV..."
    pip3 install flask flask-socketio eventlet mediapipe deepface numpy \
                 opencv-python-headless --quiet --break-system-packages 2>/dev/null || \
    pip3 install flask flask-socketio eventlet mediapipe deepface numpy \
                 opencv-python-headless --quiet
else
    pip3 install flask flask-socketio eventlet opencv-python mediapipe deepface numpy \
                 --quiet 2>/dev/null || \
    pip3 install flask flask-socketio eventlet opencv-python mediapipe deepface numpy --quiet
fi

echo ""
echo "Starting server..."
echo "Open your browser at:  http://localhost:5001"
echo "Press Ctrl+C to stop."
echo ""

python3 run.py --port 5001
