"""
app.py  —  Healthcare Monitoring System backend
Default port: 5001  (set HMS_PORT env var to override)
Run directly:  python app.py
Or via launcher: python run.py
"""

import os
import threading
import time
from flask import Flask, render_template, request, jsonify, Response
from flask_socketio import SocketIO

from database.db_init import init_db
from database import patient_db as db
from modules.monitor_engine import (
    start_patient_engine, stop_patient_engine,
    get_engine, get_engine_status
)

app      = Flask(__name__)
app.config["SECRET_KEY"] = "hms-2026"
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Read port from environment (set by run.py) or default to 5001
PORT = int(os.environ.get("HMS_PORT", 5001))

# Initialise database tables on first run
init_db()


# ═══════════════════════════════════════════════════════
#  Patient CRUD
# ═══════════════════════════════════════════════════════

@app.route("/api/patients", methods=["GET"])
def list_patients():
    return jsonify(db.get_all_patients())


@app.route("/api/patients", methods=["POST"])
def create_patient():
    data     = request.json or {}
    required = ["full_name", "age", "gender", "ward", "bed_number", "admission_date"]
    missing  = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing: {', '.join(missing)}"}), 400

    pid = db.add_patient({
        "full_name":      data["full_name"],
        "age":            int(data["age"]),
        "gender":         data["gender"],
        "blood_group":    data.get("blood_group", ""),
        "weight_kg":      data.get("weight_kg"),
        "height_cm":      data.get("height_cm"),
        "ward":           data["ward"],
        "bed_number":     data["bed_number"],
        "admission_date": data["admission_date"],
        "diagnosis":      data.get("diagnosis", ""),
        "allergies":      data.get("allergies", "None known"),
        "doctor_name":    data.get("doctor_name", ""),
        "nurse_name":     data.get("nurse_name", ""),
    })
    for h in data.get("medical_history", []):
        db.add_medical_history(pid, h.get("condition", ""), h.get("year"))
    for m in data.get("medications", []):
        db.add_medication(pid, m["name"], m["dose"],
                          m.get("frequency", ""), m.get("route", "Oral"))

    return jsonify({"id": pid, "message": "Patient registered"}), 201


@app.route("/api/patients/<int:pid>", methods=["GET"])
def get_patient(pid):
    p = db.get_patient(pid)
    if not p:
        return jsonify({"error": "Not found"}), 404
    p["medical_history"] = db.get_medical_history(pid)
    p["medications"]     = db.get_medications(pid)
    p["thresholds"]      = db.get_thresholds(pid)
    return jsonify(p)


@app.route("/api/patients/<int:pid>", methods=["PUT"])
def update_patient(pid):
    db.update_patient(pid, request.json or {})
    return jsonify({"message": "Updated"})


@app.route("/api/patients/<int:pid>", methods=["DELETE"])
def delete_patient(pid):
    stop_patient_engine(pid)
    db.delete_patient(pid)
    return jsonify({"message": "Deactivated"})


# ── History & medications ────────────────────────────

@app.route("/api/patients/<int:pid>/discharge", methods=["POST"])
def discharge_patient_route(pid):
    d = request.json or {}
    stop_patient_engine(pid)
    db.discharge_patient(pid, d.get("reason", "Routine discharge"))
    return jsonify({"message": "Patient discharged successfully"})


@app.route("/api/patients/<int:pid>/history", methods=["POST"])
def add_history(pid):
    d = request.json or {}
    db.add_medical_history(pid, d["condition"], d.get("year"))
    return jsonify({"message": "Added"})


@app.route("/api/patients/<int:pid>/medications", methods=["POST"])
def add_medication(pid):
    d = request.json or {}
    db.add_medication(pid, d["name"], d["dose"],
                      d.get("frequency", ""), d.get("route", "Oral"))
    return jsonify({"message": "Added"})


# ── Thresholds ───────────────────────────────────────

@app.route("/api/patients/<int:pid>/thresholds", methods=["PUT"])
def set_thresholds(pid):
    db.update_thresholds(pid, request.json or {})
    return jsonify({"message": "Saved"})


# ── Alerts ───────────────────────────────────────────

@app.route("/api/patients/<int:pid>/alerts", methods=["GET"])
def get_alerts(pid):
    return jsonify(db.get_alert_log(pid))


@app.route("/api/alerts/<int:aid>/acknowledge", methods=["POST"])
def ack_alert(aid):
    db.acknowledge_alert(aid)
    return jsonify({"message": "Acknowledged"})


@app.route("/api/patients/<int:pid>/alerts/manual", methods=["POST"])
def manual_alert(pid):
    d = request.json or {}
    db.create_alert(pid, d.get("severity", "warning"), d.get("message", "Manual alert"))
    return jsonify({"message": "Alert created"})


# ── Clinical notes ───────────────────────────────────

@app.route("/api/patients/<int:pid>/notes", methods=["GET"])
def get_notes(pid):
    return jsonify(db.get_notes(pid))


@app.route("/api/patients/<int:pid>/notes", methods=["POST"])
def add_note(pid):
    d = request.json or {}
    db.add_note(pid, d.get("author", "Staff"), d["note"])
    return jsonify({"message": "Note added"})


# ── Vitals / emotion history ─────────────────────────

@app.route("/api/patients/<int:pid>/vitals/history")
def vitals_history(pid):
    limit = int(request.args.get("limit", 60))
    return jsonify(db.get_vitals_history(pid, limit))


@app.route("/api/patients/<int:pid>/emotion/history")
def emotion_history(pid):
    limit = int(request.args.get("limit", 30))
    return jsonify(db.get_emotion_history(pid, limit))


# ═══════════════════════════════════════════════════════
#  Camera / monitoring control
# ═══════════════════════════════════════════════════════

@app.route("/api/patients/<int:pid>/monitor/start", methods=["POST"])
def start_monitor(pid):
    import platform as _pf
    d   = request.json or {}
    url = d.get("camera_url", "").strip()

    if url:
        eng = start_patient_engine(pid, camera_url=url)
    else:
        idx = int(d.get("camera_index", 0))
        eng = start_patient_engine(pid, camera_index=idx)

    # macOS needs up to 20 s (permission dialog + warm-up frames)
    is_mac   = (_pf.system() == "Darwin")
    max_wait = 20.0 if is_mac else 6.0
    waited   = 0.0
    while waited < max_wait:
        st = eng.get_status()
        if st in ("running", "error"):
            break
        time.sleep(0.3)
        waited += 0.3

    if eng.get_status() == "error":
        if is_mac:
            msg = ("Camera could not open on macOS. Fix: "
                   "System Settings > Privacy & Security > Camera "
                   "> enable Terminal or Python, then restart the app.")
        else:
            msg = "Camera could not be opened. Check camera index or URL."
        return jsonify({"status": "error", "message": msg}), 500

    return jsonify({"status": "running",
                    "message": f"Camera active for patient {pid}"})


@app.route("/api/patients/<int:pid>/monitor/stop", methods=["POST"])
def stop_monitor(pid):
    stop_patient_engine(pid)
    return jsonify({"status": "stopped", "message": "Monitoring stopped"})


@app.route("/api/patients/<int:pid>/monitor/status")
def monitor_status(pid):
    return jsonify({"status": get_engine_status(pid)})


# ── MJPEG video stream ────────────────────────────────

# Minimal 1×1 grey JPEG used as placeholder before camera is ready
_PLACEHOLDER = bytes([
    0xff,0xd8,0xff,0xe0,0x00,0x10,0x4a,0x46,0x49,0x46,0x00,0x01,0x01,0x00,
    0x00,0x01,0x00,0x01,0x00,0x00,0xff,0xdb,0x00,0x43,0x00,0x08,0x06,0x06,
    0x07,0x06,0x05,0x08,0x07,0x07,0x07,0x09,0x09,0x08,0x0a,0x0c,0x14,0x0d,
    0x0c,0x0b,0x0b,0x0c,0x19,0x12,0x13,0x0f,0x14,0x1d,0x1a,0x1f,0x1e,0x1d,
    0x1a,0x1c,0x1c,0x20,0x24,0x2e,0x27,0x20,0x22,0x2c,0x23,0x1c,0x1c,0x28,
    0x37,0x29,0x2c,0x30,0x31,0x34,0x34,0x34,0x1f,0x27,0x39,0x3d,0x38,0x32,
    0x3c,0x2e,0x33,0x34,0x32,0xff,0xc0,0x00,0x0b,0x08,0x00,0x01,0x00,0x01,
    0x01,0x01,0x11,0x00,0xff,0xc4,0x00,0x1f,0x00,0x00,0x01,0x05,0x01,0x01,
    0x01,0x01,0x01,0x01,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x01,0x02,
    0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0a,0x0b,0xff,0xc4,0x00,0x35,0x10,
    0x00,0x02,0x01,0x03,0x03,0x02,0x04,0x03,0x05,0x05,0x04,0x04,0x00,0x00,
    0x01,0x7d,0x01,0x02,0x03,0x00,0x04,0x11,0x05,0x12,0x21,0x31,0x41,0x06,
    0x13,0x51,0x61,0x07,0x22,0x71,0x14,0x32,0x81,0x91,0xa1,0x08,0x23,0x42,
    0xb1,0xc1,0xff,0xda,0x00,0x08,0x01,0x01,0x00,0x00,0x3f,0x00,0xf5,0x00,
    0xff,0xd9
])


def _gen_frames(pid):
    while True:
        eng   = get_engine(pid)
        frame = eng.get_frame() if eng else None
        data  = frame if frame else _PLACEHOLDER
        yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + data + b"\r\n")
        time.sleep(0.033)


@app.route("/video/<int:pid>")
def video_feed(pid):
    return Response(
        _gen_frames(pid),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ═══════════════════════════════════════════════════════
#  WebSocket push loop (every 2 s)
# ═══════════════════════════════════════════════════════

def _push_loop():
    while True:
        try:
            for p in db.get_all_patients():
                pid = p["id"]
                eng = get_engine(pid)
                if not eng:
                    continue
                socketio.emit("patient_update", {
                    "patient_id": pid,
                    "vitals":     db.get_latest_vitals(pid),
                    "emotion":    db.get_latest_emotion(pid),
                    "alerts":     db.get_active_alerts(pid),
                    "live":       eng.get_latest(),
                    "cam_status": eng.get_status(),
                })
        except Exception as e:
            print(f"[WS Push] {e}")
        time.sleep(2)


threading.Thread(target=_push_loop, daemon=True, name="ws-push").start()


# ═══════════════════════════════════════════════════════
#  HTML pages
# ═══════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/patient/<int:pid>")
def patient_detail(pid):
    return render_template("patient.html", patient_id=pid)


@app.route("/register")
def register():
    return render_template("register.html")


# ═══════════════════════════════════════════════════════
#  Entry point  (python app.py)
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    import platform
    print(f"""
╔══════════════════════════════════════════════════════╗
║       Smart Healthcare Monitoring System             ║
║       Host    : {platform.node():<37}║
╠══════════════════════════════════════════════════════╣
║  Open in browser:                                    ║
║    http://localhost:{PORT:<32}║
║    http://127.0.0.1:{PORT:<32}║
╠══════════════════════════════════════════════════════╣
║  From another device on the same network:            ║
║    http://<this-computer-ip>:{PORT:<23}║
╚══════════════════════════════════════════════════════╝
""")
    socketio.run(
        app,
        host="0.0.0.0",
        port=PORT,
        debug=False,
        use_reloader=False,
        allow_unsafe_werkzeug=True   # required for newer Werkzeug versions
    )
