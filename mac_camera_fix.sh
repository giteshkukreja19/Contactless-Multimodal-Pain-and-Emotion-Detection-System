#!/bin/bash
# mac_camera_fix.sh
# Run this script ONCE to grant camera permission on macOS, then restart the app.
# Usage: bash mac_camera_fix.sh

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║  macOS Camera Permission Fix                         ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Check macOS version
MAC_VER=$(sw_vers -productVersion 2>/dev/null | cut -d. -f1)

echo "Step 1: Opening System Settings > Privacy & Security > Camera..."
echo ""

# macOS 13+ (Ventura, Sonoma, Sequoia) — new System Settings
if [ "$MAC_VER" -ge 13 ] 2>/dev/null; then
    open "x-apple.systempreferences:com.apple.preference.security?Privacy_Camera"
else
    # macOS 12 and below — System Preferences
    open "x-apple.systempreferences:com.apple.preference.security?Privacy_Camera"
fi

echo "╔══════════════════════════════════════════════════════╗"
echo "║  Instructions:                                       ║"
echo "║                                                      ║"
echo "║  1. System Settings should now be open              ║"
echo "║     showing Privacy & Security → Camera             ║"
echo "║                                                      ║"
echo "║  2. Find  Terminal  or  Python  in the list         ║"
echo "║     and toggle it  ON  (green)                      ║"
echo "║                                                      ║"
echo "║  3. If you don't see Terminal/Python:               ║"
echo "║     Run the app once (python run.py) first,         ║"
echo "║     then check here again                           ║"
echo "║                                                      ║"
echo "║  4. After enabling, restart the app:                ║"
echo "║       python run.py                                  ║"
echo "║     Then click  Start Camera  again                 ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Test if camera works now
echo "Testing camera access..."
python3 - << 'PYEOF'
import cv2, sys, time

print("Trying camera with AVFoundation backend...")
cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

if not cap.isOpened():
    print("FAIL: Camera did not open.")
    print("Please grant permission in System Settings first.")
    sys.exit(1)

# Read up to 30 frames looking for a real (non-black) frame
for i in range(30):
    ret, frame = cap.read()
    if ret and frame is not None and frame.mean() > 2.0:
        print(f"SUCCESS: Camera works! ({frame.shape[1]}x{frame.shape[0]}, mean brightness: {frame.mean():.1f})")
        cap.release()
        sys.exit(0)
    time.sleep(0.1)

cap.release()
print("FAIL: Camera opened but returned only black frames.")
print("This usually means permission was not granted yet.")
print("Please check System Settings > Privacy & Security > Camera")
PYEOF

echo ""
echo "Done. If test passed, run:  python run.py"
echo "Then open:  http://localhost:5001"
echo ""
