# 📌 CHEAT SHEET - Copy & Paste Commands

## 🚀 Start Server (Copy-Paste)

```bash
cd "healthcare_monitor_fixed 4" && ./start_smart.sh
```

**Wait for this line:**
```
Running on http://0.0.0.0:5000
```

---

## 📱 Get Your Laptop IP

```bash
ifconfig | grep "inet " | grep -v 127
```

**Look for:** `inet 192.168.x.x`  
**Example:** `inet 192.168.1.100`

---

## 🌐 Browser URLs

### Laptop (Dashboard)
```
http://localhost:5000
```

### Phone (Camera)
```
http://192.168.1.100:5000/monitor
```
*(Replace `192.168.1.100` with YOUR IP from above)*

---

## 📋 Phone Form

| Field | Value |
|-------|-------|
| Patient ID | `patient_001` |
| Server URL | `192.168.1.100:5000` |

⚠️ **No `http://` in Server URL**

---

## ✅ Success Indicators

**Phone shows:**
- ✅ Live video (mirror image)
- ✅ Green "Status: Live"
- ✅ Metrics: 72, 25, neutral
- ✅ Frame count increasing

**Laptop shows:**
- ✅ Dashboard page
- ✅ Same metrics
- ✅ Red + blue charts
- ✅ Auto-refreshing

---

## ❌ Common Mistakes

| ❌ Wrong | ✅ Correct |
|---------|-----------|
| Phone: `http://localhost:5000` | Phone: `http://192.168.x.x:5000/monitor` |
| Phone URL: `http://192.168.1.100:5000` | Phone URL: `192.168.1.100:5000` |
| No server running | `./start_smart.sh` running |
| Different WiFi networks | Same network |
| Mobile data instead of WiFi | WiFi both devices |

---

## 🔧 Quick Configuration

### Slower Network? (Send fewer frames)
**File:** `static/js/monitor.js` line 13
```javascript
this.frameRate = 0.25;  // Instead of 0.5
```

### Want Alerts? (Increase sensitivity)
**File:** `app_smart.py` line 235
```python
high_pain_alert = smooth_pain >= 60  # Instead of 70
```

### Better Face Detection? (Stricter)
**File:** `ai_pipeline.py` line 35  
```python
minNeighbors=7  # Instead of 5
```

---

## 📊 Expected Output (Phone)

```
🟢 Status: LIVE

❤️  Heart Rate
    72 bpm

🎯 Pain Score
    25

😊 Emotion
    neutral

📊 Frames
    5
```

---

## 📊 Expected Output (Laptop)

```
Patient Analytics Dashboard

❤️  72 bpm
🎯 Pain: 25
😊 neutral
✅ Live

Avg Pain: 25 | Max: 35
Avg HR: 72 | Alerts: 0

[RED CHART LINE]
[BLUE CHART LINE]
```

---

## 🎯 Verification Flow

```
1. Terminal shows "Running on..."?
   NO  → Run ./start_smart.sh
   YES → Continue

2. Can you open http://localhost:5000?
   NO  → Check server is running
   YES → Continue

3. Can phone access http://192.168.x.x:5000/monitor?
   NO  → Check IP, network, firewall
   YES → Continue

4. Does phone show video?
   NO  → Check camera permission
   YES → Continue

5. Did you click "Start Camera"?
   NO  → Click it
   YES → Continue

6. Do metrics appear on laptop?
   NO  → Refresh laptop page
   YES → ✅ WORKING!
```

---

## 🚨 Troubleshooting

### "Connection refused"
```bash
# Check if server is actually running
ps aux | grep app_smart.py

# Or restart:
./start_smart.sh
```

### Phone says "Waiting for face..."
```
1. Turn on lights
2. Move closer (30cm away)
3. Ensure face is fully visible
4. Check camera permission (phon browser settings)
```

### Laptop dashboard blank
```
1. Was server started BEFORE opening page?
2. Try refresh: Cmd+R or Ctrl+R
3. Check browser console for errors: F12
4. Make sure phone frame capture shows "Status: Live"
```

---

## 📁 Important Files You Might Need

| File | Purpose | When to Edit |
|------|---------|--------------|
| `static/js/monitor.js` | Phone camera logic | Change frame rate |
| `app_smart.py` | Backend server | Change alert threshold |
| `ai_pipeline.py` | AI models | Tune face detection |
| `signal_processor.py` | Smoothing | Adjust EMA alpha |
| `templates/monitor.html` | Phone UI | Change layout/colors |
| `templates/dashboard.html` | Laptop UI | Add new metrics |

---

## 🎓 Understanding Metrics

| Metric | Range | Good | Bad |
|--------|-------|------|-----|
| **Heart Rate** | 40-180 bpm | 60-100 | <50 or >120 |
| **Pain Score** | 0-100 | <30 | >70 |
| **Emotion** | Various | happy/calm | pain/fear |
| **Frames** | 1-100s | Increasing | Stuck at 0 |

---

## 🌍 Network Requirements

```
✅ Both devices on same WiFi
✅ Network allows local IP communication
✅ Firewall not blocking port 5000
✅ No guest network separation
✅ Phone has camera access
```

---

## 📚 Full Documentation

Quick question? → `START_HERE.md`
Need troubleshooting? → `FIX_REVERSED_SETUP.md`
Want details? → `SMART_SYSTEM_GUIDE.md`
Architecture? → `SYSTEM_OVERVIEW.md`

---

## 🎉 You're Ready!

```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
# Then open:
# Laptop: http://localhost:5000
# Phone:  http://YOUR_IP:5000/monitor
```

**That's it! Go build!** 🚀
