# 📱 DEVICE SETUP - PHONE CAPTURES, LAPTOP DISPLAYS

## What You Have
✅ Flask server ready
✅ Monitor page ready  
✅ Dashboard ready
✅ AI pipeline ready

---

## 3-STEP SETUP

### Step 1️⃣: Get Your Laptop IP

**On Laptop Terminal:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

**Find the line like:**
```
inet 192.168.1.100 netmask 0xffffff00
```

**Your IP: `192.168.1.100`** (or similar)

---

### Step 2️⃣: Start Server on Laptop

**Laptop Terminal:**
```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
```

**Wait for:**
```
Running on http://0.0.0.0:5000
```

**⚠️ Keep terminal OPEN!**

---

### Step 3️⃣: Open URLs

**On Laptop Browser:**
```
http://localhost:5000
```
→ You see **Dashboard** (blank at first)

**On Phone Browser:**
```
http://192.168.1.100:5000/monitor
       ↑ Use YOUR IP from Step 1
```
→ You see **Camera Form**

---

## Phone Form - Fill Out

| Field | Enter |
|-------|-------|
| Patient ID | `patient_001` |
| Server URL | `192.168.1.100:5000` |

⚠️ **NO `http://` in Server URL**

---

## Click "Start Camera" on Phone

**Instantly see:**
- 📹 Live video (mirror image)
- 💚 Green dot "Status: Live"
- 🎯 Metrics updating
- 📊 Frame counter: 1, 2, 3...

---

## Check Laptop Dashboard

**Auto-updates every 5 seconds:**
- ❤️ Heart Rate: 72 bpm
- 😊 Emotion: happy
- 🚨 Pain Score: 22
- 📈 Charts showing history

---

## 🎉 Done! You Have:
```
📱 Phone         →    Captures camera frames
         ↓ sends to server
🖥️ Laptop Backend →   Processes AI pipeline  
         ↓ stores results
🖥️ Laptop Frontend →  Shows dashboard
```

---

## ⚠️ If It Doesn't Work

### "Connection refused" on phone
```
✅ Is server running? Check laptop terminal.
✅ Did you use YOUR IP? Not "localhost"
✅ Same WiFi? Both devices on same network?
```

### "Waiting for face detection..." on phone
```
✅ Better lighting (face to window)
✅ Face fully visible in camera
✅ Move 30cm away from camera
```

### Laptop dashboard is blank
```
✅ Start server FIRST
✅ Then open phone camera
✅ Wait 10 seconds for first frame
✅ Manually refresh: Cmd+R
```

---

## 💻 For Developers

**Files:**
- `app_smart.py` → Backend (frame processing)
- `templates/monitor.html` → Phone capture UI
- `templates/dashboard.html` → Laptop display UI
- `static/js/monitor.js` → Phone camera logic
- `ai_pipeline.py` → AI models
- `signal_processor.py` → Smoothing logic

**Routes:**
- `http://localhost:5000` → Dashboard
- `http://localhost:5000/monitor` → Camera
- `http://localhost:5000/api/upload_frame` → Frame API

**Frame Flow:**
1. Phone captures video frame
2. Converts to base64
3. POSTs to `/api/upload_frame`
4. Backend processes with AI
5. Returns JSON (emotion, HR, pain)
6. Phone displays metrics
7. Dashboard queries results
8. Charts update

---

## 🔧 Configuration (Advanced)

### Change frame capture rate

**File: `static/js/monitor.js` line ~13**
```javascript
this.frameRate = 0.5;  // Current: 1 frame every 2 seconds
// Options:
// 0.25 = 1 frame every 4 seconds (slow, low bandwidth)
// 0.5  = 1 frame every 2 seconds (default, balanced)
// 1.0  = 1 frame per second (fast, high bandwidth)
```

### Change alert threshold

**File: `app_smart.py` line ~235**
```python
high_pain_alert = smooth_pain >= 70  # Currently 70
# Lower = more sensitive
# Higher = less sensitive
```

### Better face detection

**File: `ai_pipeline.py` line ~35**
```python
scaleFactor=1.05  # Lower = stricter, Higher = looser
minNeighbors=5    # Lower = more faces, Higher = less false positives
```

---

## 📈 Expected Performance

| Metric | Value |
|--------|-------|
| Frame processing time | ~100ms |
| Phone to laptop latency | ~200ms |
| CPU usage | 10-20% |
| Memory per patient | ~50MB |
| Max concurrent patients | 5-10 |
| Frame rate | 0.5 fps (default) |

---

## ✅ Verification Checklist

- [ ] Server running on laptop (terminal shows OK)
- [ ] Both devices on same WiFi
- [ ] Laptop IP identified (192.168.x.x)
- [ ] Laptop dashboard opens: `http://localhost:5000`
- [ ] Phone loads monitor: `http://192.168.x.x:5000/monitor`
- [ ] Camera permission granted on phone
- [ ] Click "Start Camera" on phone
- [ ] Phone shows video + green "Live" status
- [ ] Phone shows metrics updating
- [ ] Laptop dashboard shows patient data
- [ ] Laptop charts updating
- [ ] All working! 🎉

---

**Questions? See SMART_SYSTEM_GUIDE.md for detailed troubleshooting.**

Return here anytime you need quick setup steps!
