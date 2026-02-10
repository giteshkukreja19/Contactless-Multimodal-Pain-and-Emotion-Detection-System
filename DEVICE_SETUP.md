# 📱 Device Setup Guide - Phone Captures, Laptop Displays

## ✅ Correct Setup (What You Want)

### 🖥️ **LAPTOP** 
- Runs the **Flask Server** (backend)
- Displays the **Dashboard** (shows results)

### 📱 **PHONE**
- Connects to **Server**
- Captures **Camera Frames**
- Sends frames to laptop
- Receives real-time results

---

## 🚀 Step-by-Step Setup

### Step 1: Find Your Laptop's IP Address

**On Laptop (macOS/Linux):**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

**On Laptop (Windows):**
```cmd
ipconfig
```

Look for `192.168.x.x` or `10.0.x.x` - example: **192.168.1.100**

### Step 2: Start Server on Laptop

**macOS/Linux:**
```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
```

**Windows:**
```cmd
cd "healthcare_monitor_fixed 4"
start_smart.bat
```

**Output will show:**
```
Server running on: 0.0.0.0:5000
Dashboard: http://localhost:5000
Phone camera: http://192.168.1.100:5000/monitor
```

### Step 3: Open Dashboard on Laptop

**In Laptop Browser:**
```
http://localhost:5000
```

You should see a blank dashboard (waiting for patient data).

### Step 4: Open Camera on Phone

1. **Connect phone to SAME WIFI as laptop**

2. **In Phone Browser, go to:**
   ```
   http://192.168.1.100:5000/monitor
   ```
   *(Replace 192.168.1.100 with YOUR laptop IP)*

3. **Fill in the form:**
   - Patient ID: `patient_001`
   - Server URL: `192.168.1.100:5000` (NO http://)
   - Click "Start Camera"

4. **Grant camera permission** when prompted

### Step 5: Watch Magic Happen!

- **Phone Screen**: Shows live video + current metrics
- **Laptop Screen**: Shows dashboard with all results in real-time

---

## ❌ Common Mistakes & Fixes

### ❌ Mistake 1: Wrong URL on Phone
```
❌ WRONG: http://localhost:5000/monitor
❌ WRONG: 127.0.0.1:5000/monitor
✅ RIGHT: http://192.168.1.100:5000/monitor
```

**Why?** `localhost` refers to the phone, not your laptop!

### ❌ Mistake 2: Using HTTPS Instead of HTTP
```
❌ WRONG: https://192.168.1.100:5000/monitor
✅ RIGHT: http://192.168.1.100:5000/monitor
```

### ❌ Mistake 3: Not on Same Network
```
❌ Phone on WiFi "Home" + Laptop on WiFi "Guest" = Won't work
✅ Phone on WiFi "Home" + Laptop on WiFi "Home" = Works!
```

### ❌ Mistake 4: Server Not Running
```
❌ Not running start_smart.sh BEFORE opening phone URL
✅ Run start_smart.sh FIRST, wait 5 seconds, THEN open phone
```

### ❌ Mistake 5: Server URL Format in Phone
```
❌ WRONG: "http://192.168.1.100:5000" (includes http://)
✅ RIGHT: "192.168.1.100:5000" (just IP:port)
```

The monitor.html form will add `http://` automatically.

---

## 🔍 Verify Everything is Working

### Check 1: Laptop Dashboard Loads
```
Browser: http://localhost:5000
Expected: See "Patient Analytics Dashboard"
```

### Check 2: Phone Camera Form Loads
```
Browser: http://192.168.1.100:5000/monitor
Expected: See video element + form + "Status: Idle"
```

### Check 3: Camera Permission Granted
```
Check phone browser:
Should ask: "Allow camera access?"
You MUST click "Allow"
```

### Check 4: Frames Being Sent
```
On phone screen:
Should see: "Status: Live" (green dot)
Should see: Metrics updating
Should see: Debug log with timestamps
```

### Check 5: Laptop Dashboard Updating
```
On laptop screen:
Should see: Results appear
Should see: Heart Rate, Pain Score, Emotion
Should see: Charts updating
Auto-refreshes every 5 seconds
```

---

## 📊 Expected Metrics

After starting camera on phone:

| Metric | Expected | Range |
|--------|----------|-------|
| Heart Rate | ~60-100 bpm | 40-180 |
| Pain Score | 0-100 | Lower = better |
| Emotion | neutral/calm/happy | Various |
| Frames | +1 every 2 sec | 0-500+ |

---

## 🚨 Troubleshooting

### Problem: Phone Shows "Waiting for face detection..."

**Solution:**
1. Ensure good lighting (facing window or lamp)
2. Position face 30cm away from camera
3. Make sure face is fully visible (no half-face)
4. Check that camera is actually enabled

```javascript
// Debug: Check camera in phone browser console
navigator.mediaDevices.enumerateDevices().then(devices => 
  devices.forEach(d => console.log(d))
)
```

### Problem: Dashboard on Laptop is Empty

**Solution:**
1. Verify phone camera is running (should see "Status: Live")
2. Check phone debug log for errors
3. Verify patient ID matches (both should be "patient_001" or same)
4. Manually refresh laptop: `Ctrl+R` or `Cmd+R`

### Problem: "Connection refused" on Phone

**Solution:**
```
1. Check server is actually running on laptop
   Terminal should show: "Running on http://0.0.0.0:5000"

2. Verify correct IP:
   On laptop: ifconfig | grep "inet " (find 192.168.x.x)
   On phone: Use that IP

3. Check firewall:
   Laptop may be blocking connections
   Temporarily disable firewall to test
```

### Problem: Frames Not Uploading (stuck at 0)

**Solution:**
1. Open laptop terminal where server runs
2. Look for error messages (red text)
3. Common errors:
   - `No face detector` → Reinstall requirements
   - `Connection timeout` → Network issue
   - `Invalid base64` → Browser compatibility issue

---

## 🎯 Quick Checklist

Before saying "it's not working":

- [ ] Is the server running? (check laptop terminal)
- [ ] Is phone connected to same WiFi as laptop?
- [ ] Did you get laptop's actual IP? (not localhost)
- [ ] Did you grant camera permission on phone?
- [ ] Did you wait 5 seconds for server to start?
- [ ] Can you access dashboard on laptop at all?
- [ ] Is camera form loading on phone?
- [ ] Are there any red error messages in browser console?

---

## 💡 Expert Tips

1. **Keep Server Running**: Leave laptop terminal open while using system

2. **Monitor Logs**: Watch laptop terminal for real-time processing logs:
   ```
   Frame received | Emotion: happy | HR: 72 | Pain: 15
   ```

3. **Adjust Frame Rate**: For slower devices, reduce `frameRate` in monitor.js:
   ```javascript
   this.frameRate = 0.25;  // Send 1 frame every 4 seconds
   ```

4. **Check Network Speed**: If frames lag, test bandwidth:
   ```bash
   ping 192.168.1.100
   # Should see < 50ms response time
   ```

5. **Use Same Phone/Laptop Each Time**: Different devices may have different setup needs

---

## 🎉 You're Ready!

**Right now, go to:**
1. Laptop: `http://localhost:5000`
2. Phone: `http://YOUR_LAPTOP_IP:5000/monitor`
3. Start camera on phone
4. Watch dashboard on laptop update in real-time!

**Questions?** Check logs on both devices for error messages.
