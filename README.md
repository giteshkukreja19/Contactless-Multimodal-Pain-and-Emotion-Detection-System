# Smart Healthcare Monitoring System
## Real-time AI Patient Monitoring — PC & Raspberry Pi

---

## What this system does
- Registers real patients via a web form (name, age, ward, bed, diagnosis, meds, history)
- Stores ALL data in a local SQLite database — zero mock/fake data
- Captures live camera video and runs:
  - MediaPipe face mesh (468 landmarks)
  - DeepFace emotion classification (CNN)
  - rPPG contactless heart rate (FFT on green channel)
  - Optical flow respiratory rate
- Writes every reading to the database every ~1 second
- Streams live annotated video to the web dashboard
- Auto-raises alerts when thresholds are crossed
- Pushes updates to all connected browsers via WebSocket

---

## Project structure

```
healthcare_monitor/
├── app.py                    ← Flask web server (entry point)
├── requirements.txt
├── database/
│   ├── db_init.py            ← Schema creation
│   └── patient_db.py         ← All DB read/write functions
├── modules/
│   └── monitor_engine.py     ← Camera + AI processing engine
└── templates/
    ├── index.html            ← Dashboard (patient list)
    ├── register.html         ← Patient registration form
    └── patient.html          ← Patient detail + live monitoring
```

---

## Setup — PC (Windows / Linux / macOS)

```bash
# 1. Clone or copy the project folder
cd healthcare_monitor

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python app.py
```

Open http://localhost:5000 in your browser.

---

## Setup — Raspberry Pi 4 / 5

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip python3-venv libatlas-base-dev -y

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Edit requirements.txt — swap opencv lines:
#    Comment:   opencv-python>=4.9.0
#    Uncomment: opencv-python-headless>=4.9.0

# 4. Install
pip install -r requirements.txt

# 5. Run
python app.py
```

Open http://<raspberry-pi-ip>:5000 from any device on the same network.

To find your Pi's IP:
```bash
hostname -I
```

---

## How to use

### Step 1 — Register a patient
1. Click **+ Register Patient**
2. Fill in: full name, age, gender, ward, bed number, admission date
3. Add medical history and medications (optional)
4. Select camera source (webcam index 0 for built-in, or RTSP URL for IP camera)
5. Click **Register patient & start monitoring**

### Step 2 — Monitor
- The patient appears on the dashboard with live vitals
- Open the patient detail page for full analysis
- The camera starts automatically if configured during registration
- All readings are saved to the database every second

### Step 3 — View results
- **Overview** tab: live feed, emotion bars, distress score, needs
- **Discomfort analysis**: pain scale, causes, interventions, trend chart
- **Vitals history**: 24-hour charts from real DB readings
- **Patient profile**: all demographics, medications, thresholds
- **Alerts & notes**: real alerts from threshold crossings, clinical notes

---

## Using an IP / RTSP camera (hospital cameras)

```
rtsp://username:password@192.168.1.100:554/stream
rtsp://192.168.1.100/live.sdp
http://192.168.1.100:8080/video
```

Enter the URL in the camera setup section when registering a patient,
or call the API directly:

```bash
curl -X POST http://localhost:5000/api/patients/1/monitor/start \
  -H "Content-Type: application/json" \
  -d '{"camera_url": "rtsp://192.168.1.100/stream"}'
```

---

## REST API reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | /api/patients | List all active patients |
| POST   | /api/patients | Register new patient |
| GET    | /api/patients/{id} | Full patient detail |
| PUT    | /api/patients/{id} | Update patient info |
| DELETE | /api/patients/{id} | Deactivate patient |
| POST   | /api/patients/{id}/monitor/start | Start camera monitoring |
| POST   | /api/patients/{id}/monitor/stop  | Stop camera monitoring |
| GET    | /video/{id} | MJPEG live video stream |
| GET    | /api/patients/{id}/vitals/history | Vitals trend data |
| GET    | /api/patients/{id}/emotion/history | Emotion trend data |
| GET    | /api/patients/{id}/alerts | Alert log |
| POST   | /api/alerts/{id}/acknowledge | Acknowledge alert |
| GET    | /api/patients/{id}/notes | Clinical notes |
| POST   | /api/patients/{id}/notes | Add clinical note |
| PUT    | /api/patients/{id}/thresholds | Update alert thresholds |

---

## Database location

```
database/healthcare.db
```

SQLite — no server needed. Copy this file to back up all patient data.

To view the database directly:
```bash
sqlite3 database/healthcare.db
.tables
SELECT * FROM patients;
SELECT * FROM vitals ORDER BY recorded_at DESC LIMIT 10;
```

---

## Hardware requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | Dual-core 1.5GHz | Quad-core 2GHz+ |
| RAM | 2 GB | 4 GB+ |
| Camera | 720p USB / built-in | 1080p USB or IP camera |
| Storage | 2 GB free | 8 GB+ (DB grows over time) |
| OS | Ubuntu 20+, Windows 10+, Raspbian Bullseye+ | — |

---

## Running as a service on Raspberry Pi (auto-start on boot)

```bash
sudo nano /etc/systemd/system/healthcare.service
```

```ini
[Unit]
Description=Healthcare Monitor
After=network.target

[Service]
User=pi
WorkingDirectory=/home/pi/healthcare_monitor
ExecStart=/home/pi/healthcare_monitor/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable healthcare
sudo systemctl start healthcare
```
