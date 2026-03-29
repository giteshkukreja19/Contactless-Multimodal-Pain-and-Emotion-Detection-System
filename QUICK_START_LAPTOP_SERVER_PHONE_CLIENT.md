# 📱🖥️ QUICK START - Laptop Server + Client, Phone Client

## The Setup You Want

```
🖥️ LAPTOP
├─ ROLE: Server + Client
├─ Runs: Flask backend (terminal)
├─ Can capture: Its own camera
└─ Views: Dashboard with ALL data

📱 PHONE  
├─ ROLE: Client only
├─ Captures: Phone camera
└─ Sends to: Laptop server

📊 RESULT
└─ Laptop dashboard shows data from BOTH cameras
```

---

## 4 Browser Tabs on Laptop

| Tab | URL | Purpose |
|-----|-----|---------|
| 1 | `http://localhost:5000` | Dashboard (View all results) |
| 2 | `http://localhost:5000/monitor` | Laptop Camera (Optional) |
| 3 | `http://192.168.x.x:5000` | Dashboard remote access |
| 4 | `http://192.168.x.x:5000/monitor` | Extra camera (optional) |

---

## Fastest Setup (Copy-Paste)

### Terminal
```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
```

### Laptop Tab 1: Dashboard
```
http://localhost:5000
```

### Laptop Tab 2: Your Own Camera
```
http://localhost:5000/monitor

Form:
- Patient ID: patient_001
- Server URL: 192.168.x.x:5000

Click: Start Camera
```

### That's It!

Laptop now:
- ✅ Captures with its own camera
- ✅ Shows results on dashboard
- ✅ Ready for phone to join

---

## Add Phone (Optional)

### Phone Browser

Get laptop IP:
```bash
ifconfig | grep "inet " | grep -v 127
```

Phone opens:
```
http://192.168.1.100:5000/monitor

Form:
- Patient ID: patient_002
- Server URL: 192.168.1.100:5000

Click: Start Camera
```

### Done!

Now you have:
- Laptop camera → Patient 001
- Phone camera → Patient 002
- Dashboard shows both

---

## Switch Between Cameras

### On Dashboard
```
Patient ID field: patient_001  → See laptop data
Patient ID field: patient_002  → See phone data
Click "Load Patient" → Dashboard updates
```

---

## 🎯 YOU NEED TO KNOW

### URL Format

```
✅ Laptop own camera:   http://localhost:5000/monitor
✅ Laptop dashboard:    http://localhost:5000
❌ WRONG: http://127.0.0.1/monitor (doesn't work for server)

✅ Phone camera:        http://192.168.x.x:5000/monitor
✅ Phone IP checking:   ifconfig | grep "inet " | grep -v 127
```

### Patient IDs

```
Different IDs = Different sessions
✅ Laptop: patient_001
✅ Phone:  patient_002
→ Both tracked separately on dashboard

Same ID = Combined session
✅ Laptop: patient_001
✅ Phone:  patient_001
→ Both contribute to same patient data
```

---

## Expected Result

### Laptop Dashboard Shows:

**If using different patient IDs:**
```
[Dropdown] patient_001
Load Patient

Patient 001:
  Heart Rate: 72
  Pain: 20
  Emotion: neutral
```

**Switch to patient_002:**
```
[Dropdown] patient_002
Load Patient

Patient 002:
  Heart Rate: 85
  Pain: 35
  Emotion: happy
```

**If using same patient ID:**
```
Patient 001:
  HR: 74 (avg of both)
  Pain: 25 (avg of both)
  Emotion: Various
  Frames: 10+ (both cameras)
```

---

## ✅ Checklist

- [ ] Server running (`./start_smart.sh`)
- [ ] Dashboard opens (`http://localhost:5000`)
- [ ] Laptop camera opens (`http://localhost:5000/monitor`)
- [ ] Camera permission granted
- [ ] Laptop camera shows video
- [ ] Laptop camera "Start Camera" clicked
- [ ] Status shows "Live" (green dot)
- [ ] Dashboard updates with laptop data
- [ ] (Optional) Phone connected and capturing
- [ ] (Optional) Dashboard shows both datasets

---

## 🚀 Go Now!

```bash
./start_smart.sh
```

→ http://localhost:5000
→ http://localhost:5000/monitor
→ Start Camera
→ Done! ✅

Optional:
→ http://192.168.x.x:5000/monitor (on phone)
→ Start Camera
→ View both on dashboard! 📊
