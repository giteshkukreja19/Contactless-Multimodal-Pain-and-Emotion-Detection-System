"""
run.py  —  Healthcare Monitor launcher
=======================================
Usage:
    python run.py                   starts on port 5001
    python run.py --port 5001       same (explicit)
    python run.py --port 8080       different port
    python run.py --no-check        skip dependency check
"""

import sys
import os
import socket
import argparse
import platform
import subprocess


# ── Dependency check ─────────────────────────────────────────

DEPS = {
    "flask":          "flask",
    "flask_socketio": "flask-socketio",
    "cv2":            "opencv-python  (or opencv-python-headless on Raspberry Pi)",
    "mediapipe":      "mediapipe",
    "deepface":       "deepface",
    "numpy":          "numpy",
    "eventlet":       "eventlet",
}


def check_deps():
    missing = []
    for mod, pkg in DEPS.items():
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)

    if missing:
        print("\n" + "="*54)
        print("  MISSING PACKAGES — run this command first:")
        print("="*54)
        pkgs = " ".join(p.split()[0] for p in missing)
        print(f"\n  pip install {pkgs}\n")
        if platform.machine().startswith("arm") or platform.machine() == "aarch64":
            print("  [Raspberry Pi] Replace opencv-python with:")
            print("  pip install opencv-python-headless\n")
        sys.exit(1)

    print("[OK] All dependencies installed.")


# ── Port availability check ───────────────────────────────────

def is_port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("0.0.0.0", port))
            return True
        except OSError:
            return False


def find_free_port(start=5001, end=5020):
    for p in range(start, end):
        if is_port_free(p):
            return p
    return None


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "your-ip"


# ── Main ─────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Healthcare Monitor")
    parser.add_argument("--port",     type=int,  default=5001,
                        help="Port to run on (default: 5001)")
    parser.add_argument("--host",     type=str,  default="0.0.0.0",
                        help="Host to bind (default: 0.0.0.0)")
    parser.add_argument("--no-check", action="store_true",
                        help="Skip dependency check")
    args = parser.parse_args()

    # 1. Check dependencies
    if not args.no_check:
        check_deps()

    # 2. Check if the requested port is available; auto-find one if not
    port = args.port
    if not is_port_free(port):
        print(f"\n[WARNING] Port {port} is already in use or access denied.")
        alt = find_free_port(port + 1)
        if alt:
            print(f"[INFO]    Switching to port {alt} automatically.\n")
            port = alt
        else:
            print("[ERROR]   No free port found in range 5001-5020.")
            print("          Try:  python run.py --port 8080\n")
            sys.exit(1)

    # 3. Set port in environment BEFORE importing app
    os.environ["HMS_PORT"] = str(port)

    # 4. Print banner
    local_ip = get_local_ip()
    print(f"""
╔══════════════════════════════════════════════════════╗
║   Smart Healthcare Monitoring System                 ║
║   OS : {platform.system()} {platform.machine():<43}║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║   Open in YOUR browser (this computer):              ║
║     http://localhost:{port:<31}║
║     http://127.0.0.1:{port:<31}║
║                                                      ║
║   Open from another device (same network):           ║
║     http://{local_ip}:{port:<{40-len(local_ip)}}║
║                                                      ║
╠══════════════════════════════════════════════════════╣
║   Steps after opening:                               ║
║   1. Click  + Register Patient                       ║
║   2. Enter real patient name, age, ward, bed         ║
║   3. Click  Register → Start Camera                  ║
║   4. Live AI monitoring begins immediately           ║
╚══════════════════════════════════════════════════════╝

  Press Ctrl+C to stop.
""")

    # 5. Import and run (AFTER setting HMS_PORT)
    from app import app, socketio
    socketio.run(
        app,
        host=args.host,
        port=port,
        debug=False,
        use_reloader=False,
        allow_unsafe_werkzeug=True
    )


if __name__ == "__main__":
    main()
