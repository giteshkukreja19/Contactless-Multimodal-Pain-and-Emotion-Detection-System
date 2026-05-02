# 🎯 Visual Guide - Multi-Client Architecture

## System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     🖥️ LAPTOP = SERVER                          │
│                                                                   │
│  Terminal: ./start_smart.sh                                     │
│  Runs: Flask on 0.0.0.0:5000                                   │
│  Stores: patient_sessions = {                                   │
│             "patient_laptop": {...},                             │
│             "patient_phone1": {...},                             │
│             "patient_phone2": {...}                              │
│          }                                                        │
└─────────────────────────────────────────────────────────────────┘
       ↑                    ↑                    ↑
       │                    │                    │
    POST                  POST                 GET
    every                 every               every
    2 sec                 2 sec               5 sec
       │                    │                    │
       │                    │                    │
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│  📱 CLIENT 1          │  │  📱 CLIENT 2         │  │  🖥️ CLIENT 3        │
│  (Laptop Camera)      │  │  (Phone Camera 1)    │  │  (Laptop Dashboard)  │
├──────────────────────┤  ├──────────────────────┤  ├──────────────────────┤
│ Browser:             │  │ Browser:             │  │ Browser:             │
│ localhost:5000       │  │ 192.168.1.100:5000   │  │ localhost:5000       │
│ /monitor             │  │ /monitor             │  │ /                    │
│                      │  │                      │  │                      │
│ Patient ID:          │  │ Patient ID:          │  │ Patient ID:          │
│ patient_laptop       │  │ patient_phone1       │  │ (Switch between)     │
│                      │  │                      │  │                      │
│ Status: Live         │  │ Status: Live         │  │ Status: Updates      │
│ Capturing: Video     │  │ Capturing: Video     │  │ every 5 seconds      │
│ Sending: Frames      │  │ Sending: Frames      │  │                      │
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘
```

---

## Data Flow (Two Frames)

```
TIME: T0
======

LAPTOP CAMERA        PHONE CAMERA         DASHBOARD
───────────────      ────────────         ──────────
Captures frame       Captures frame       (Waiting...)
     ↓                    ↓
POST /api/upload      POST /api/upload
{                     {
  frame: ...,           frame: ...,
  patient: laptop       patient: phone1
}                     }
     ↓                    ↓
     └────→ SERVER ←─────┘
           (Process)
           Store in:
           patient_sessions
             ["patient_laptop"]
             ["patient_phone1"]
             ↓
           Response JSON
             ↙        ↘
    (to laptop)     (to phone)
    Updates UI      Updates UI


TIME: T+5 seconds
==================

DASHBOARD
──────────
Queries: GET /api/patients/patient_laptop/results
         Returns: All laptop frames
         Updates charts + metrics
         
         OR
         
         GET /api/patients/patient_phone1/results
         Returns: All phone1 frames
         Updates charts + metrics
```

---

## State Management

```
Server Memory:

patient_sessions = {
  
  "patient_laptop": {
    status: "monitoring",
    created_at: "2026-04-13T10:00:00Z",
    results: [
      {ts: T0, emotion: "neutral", HR: 72, pain: 20},
      {ts: T2, emotion: "neutral", HR: 71, pain: 18},
      {ts: T4, emotion: "happy", HR: 73, pain: 15},
      ...
    ]
  },
  
  "patient_phone1": {
    status: "monitoring",
    created_at: "2026-04-13T10:05:00Z",
    results: [
      {ts: T1, emotion: "happy", HR: 85, pain: 35},
      {ts: T3, emotion: "happy", HR: 84, pain: 33},
      ...
    ]
  }
  
}

Each patient_id is COMPLETELY INDEPENDENT
↓
Different start times
Different frame counts
Different metrics
Different histories
```

---

## Browser Tabs on Laptop

```
┌─────────────────────────────────────────────────────┐
│                    🖥️ LAPTOP                       │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Tab 1: Dashboard                                   │
│  ┌───────────────────────────────────────────────┐ │
│  │ http://localhost:5000                         │ │
│  │                                               │ │
│  │ Patient: [patient_laptop ▼]                   │ │
│  │ Load Patient                                  │ │
│  │                                               │ │
│  │ ❤️  72 bpm     🎯 Pain: 20     😊 neutral    │ │
│  │                                               │ │
│  │ [Red chart line]                              │ │
│  │ [Blue chart line]                             │ │
│  │                                               │ │
│  │ ← Change to patient_phone1 to see phone data  │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  Tab 2: Laptop Camera                               │
│  ┌───────────────────────────────────────────────┐ │
│  │ http://localhost:5000/monitor                 │ │
│  │                                               │ │
│  │ [Live video from laptop webcam]               │ │
│  │                                               │ │
│  │ 🟢 Status: Live                              │ │
│  │                                               │ │
│  │ ❤️  72 bpm     🎯 Pain: 20     😊 neutral    │ │
│  │                                               │ │
│  │ Frames captured: 5                            │ │
│  │ Debug logs...                                 │ │
│  │                                               │ │
│  │ Patient ID: patient_laptop                    │ │
│  │ Server URL: 192.168.1.100:5000                │ │
│  │ [Stop Camera]                                 │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
│  Tab 3: Phone Camera (Optional)                    │
│  ┌───────────────────────────────────────────────┐ │
│  │ http://192.168.1.100:5000/monitor             │ │
│  │ (Also works on phone)                         │ │
│  │                                               │ │
│  │ Patient ID: patient_phone1                    │ │
│  │ Server URL: 192.168.1.100:5000                │ │
│  │ [Start Camera]                                │ │
│  └───────────────────────────────────────────────┘ │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## Switching Between Patients

```
Dashboard showing patient_laptop:
┌─────────────────────────────┐
│ ❤️  72 | 🎯 20 | 😊 neutral │
│         [laptop metrics]     │
└─────────────────────────────┘

User changes patient_id to: patient_phone1
Click "Load Patient"

Dashboard showing patient_phone1:
┌─────────────────────────────┐
│ ❤️  85 | 🎯 35 | 😊 happy   │
│          [phone metrics]     │
└─────────────────────────────┘

Switch back to patient_laptop
┌─────────────────────────────┐
│ ❤️  72 | 🎯 20 | 😊 neutral │
│         [laptop metrics]     │
└─────────────────────────────┘

All data persists!
No conflicts!
Perfect isolation!
```

---

## Complete 4-Device Example

```
SETUP
─────

Device 1: Laptop (Server + Client)
├─ Terminal: ./start_smart.sh
├─ Browser Tab 1: http://localhost:5000 (dashboard)
└─ Browser Tab 2: http://localhost:5000/monitor (camera)
   Patient ID: person_001

Device 2: Phone 1 (Client)
├─ Browser: http://192.168.1.100:5000/monitor
└─ Patient ID: person_002

Device 3: Phone 2 (Client)
├─ Browser: http://192.168.1.100:5000/monitor
└─ Patient ID: person_003

Device 4: Laptop Browser (Client - Dashboard View)
└─ Browser: http://192.168.1.100:5000 (view from another computer)


TRAFFIC
────────

Laptop Camera    →  POST /api/upload_frame (person_001)
                    every 2 seconds

Phone 1          →  POST /api/upload_frame (person_002)
                    every 2 seconds

Phone 2          →  POST /api/upload_frame (person_003)
                    every 2 seconds

Dashboard        ←  GET /api/patients/{id}/results
                    every 5 seconds
                    Can query: person_001, person_002, person_003


STORAGE
────────

Server in-memory:
  person_001: [50+ frames]
  person_002: [50+ frames]
  person_003: [50+ frames]

Dashboard views each independently!
```

---

## URL Quick Reference

```
LAPTOP can access:
  http://localhost:5000              ← Dashboard (view any patient)
  http://localhost:5000/monitor      ← Camera (capture own camera)
  http://192.168.1.100:5000          ← Dashboard (from IP)
  http://192.168.1.100:5000/monitor  ← Camera (from IP)

PHONE can access:
  http://192.168.1.100:5000/monitor  ← Camera only
  http://192.168.1.100:5000          ← Dashboard (optional)

KEY INSIGHT:
Both Laptop and Phone can capture independently
Both send to same server
Server tracks separately by patient_id
Dashboard can view any patient_id
```

---

## Expected Behavior Over Time

```
T0s:   Laptop starts, opens camera
       Status: Capturing person_001
       Dashboard: Empty

T+2s:  First frame received from laptop
       Dashboard: Shows person_001 data

T+5s:  Phone starts capturing
       Status: Capturing person_002
       Dashboard: Can switch to person_002

T+10s: Phone shows data
       Dashboard: Both person_001 + person_002 have history

T+15s: Switch dashboard to person_001
       See: Laptop's full 15-second history
       Charts: 7-8 frames

T+20s: Switch to person_002
       See: Phone's 15-second history
       Charts: 7-8 frames

T+25s: Back to person_001
       See: Updated history (now 12 frames)
       Continuously updates
```

---

## Key Advantages

✅ **Independent Sessions**
   - Each patient_id = separate data stream
   - No interference between devices
   - Can record multiple people simultaneously

✅ **Flexible Viewing**
   - Dashboard can view ANY patient
   - Switch instantly with no lag
   - Compare metrics side-by-side (different tabs)

✅ **Scalable**
   - Laptop: Server (handles multiple devices)
   - Phone: Client (can capture)
   - Dashboard: Universal viewer (see all data)

✅ **Resilient**
   - Laptop goes down → All data stops
   - One phone disconnects → Others continue
   - Restart laptop → Data persists (if using DB)

---

## Now You're Ready!

```
🖥️ LAPTOP
├─ Terminal: ./start_smart.sh
├─ Browser 1: http://localhost:5000
└─ Browser 2: http://localhost:5000/monitor

📱 PHONE (Optional)
└─ Browser: http://192.168.x.x:5000/monitor

📊 RESULT
└─ All data syncs to laptop dashboard!
```

**Go build it!** 🚀
