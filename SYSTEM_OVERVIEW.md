# 🎯 System Overview - Architecture & Data Flow

## 🏗️ Architecture Diagram

```
┌────────────────────────────────────┐
│         📱 PHONE/MOBILE            │
│  (Client - Frame Capture)          │
├────────────────────────────────────┤
│ • Browser with camera permission   │
│ • URL: http://LAPTOP_IP:5000/monitor
│ • Captures frame every 2 seconds   │
│ • Displays metrics in real-time    │
│ • Shows live video feed            │
└────────────────────────────────────┘
            │
            │ HTTP POST
            │ /api/upload_frame
            │ (base64 frame, patient_id)
            ↓
┌────────────────────────────────────┐
│    🖥️ LAPTOP BACKEND SERVER         │
│  (Process - AI Pipeline)           │
├────────────────────────────────────┤
│ Flask 0.0.0.0:5000                 │
│                                     │
│ • Face Detection (OpenCV)           │
│ • Emotion Recognition (DeepFace)   │
│ • Heart Rate Extraction (rPPG)     │
│ • Pain Score Fusion                │
│ • Signal Smoothing                 │
│ • Alert Debouncing                 │
│                                     │
│ Response: {emotion, HR, pain, ...} │
│                                     │
│ Storage: In-memory patient data    │
└────────────────────────────────────┘
            ↑         ↓
            │         │ JSON Response
            │         └────→ Phone (displays metrics)
            │
            │ GET /api/patients/{id}/results
            │ (every 5 seconds)
            │
┌────────────────────────────────────┐
│    🖥️ LAPTOP DASHBOARD             │
│  (Display - Analytics)              │
├────────────────────────────────────┤
│ • Browser URL: http://localhost:5000
│ • Real-time metrics                │
│ • Historical charts                │
│ • Statistics panel                 │
│ • Alert notifications              │
│ • Auto-refresh every 5 sec         │
└────────────────────────────────────┘
```

---

## 🔗 The Correct URLs

```
PHONE:   http://192.168.1.100:5000/monitor
         └─ Captures camera frames
         └─ Sends to server every 2 seconds
         └ Shows metrics in real-time

SERVER:  http://0.0.0.0:5000 (running on laptop)
         └─ Processes frames with AI
         └─ Stores results in memory
         └─ Provides API endpoints

LAPTOP:  http://localhost:5000
         └─ Views dashboard
         └─ Auto-refreshes every 5 seconds
         └─ Shows real-time results + charts
```

---

## 🚀 Quick Reference

| Step | What | Where | Expected |
|------|------|-------|----------|
| 1 | `./start_smart.sh` | Laptop Terminal | Server running |
| 2 | `http://localhost:5000` | Laptop Browser | Dashboard loads |
| 3 | `http://192.168.x.x:5000/monitor` | Phone Browser | Camera page |
| 4 | Fill form + Start | Phone | Video shows |
| 5 | Check dashboard | Laptop Browser | Results appear |

---

**Ready? Let's go!** 🎉

1. Terminal: `./start_smart.sh`
2. Laptop browser: `http://localhost:5000`
3. Phone browser: `http://YOUR_IP:5000/monitor`
4. Phone: Click "Start Camera"
5. Done!
