# 🖥️📱 Laptop Server + Client, Phone Client Only

## Architecture

```
🖥️ LAPTOP (Server + Client)
├─ Terminal: Runs Flask server
├─ Browser Tab 1: http://localhost:5000 → Dashboard (View all)
├─ Browser Tab 2: http://localhost:5000/monitor → Laptop Camera
└─ Collects data from laptop camera + phone camera

📱 PHONE (Client Only)
├─ Browser: http://192.168.x.x:5000/monitor → Phone Camera
├─ Captures phone video
└─ Sends to laptop server

📊 LAPTOP DASHBOARD
├─ Shows metrics from BOTH cameras
├─ Charts include both laptop + phone data
└─ Single unified view
```

---

## Setup (3 Simple Steps)

### Step 1️⃣: Start Server on Laptop (Terminal)

```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
```

**Keep terminal OPEN!**

Wait for:
```
Running on http://0.0.0.0:5000
```

---

### Step 2️⃣: Open Laptop Dashboard (Chrome/Safari/Firefox)

**Laptop Browser Tab 1:**
```
http://localhost:5000
```

You see:
- Dashboard page
- Empty metrics (waiting for data)
- Auto-refresh every 5 seconds

---

### Step 3️⃣: Open Laptop Camera (Another Tab)

Get your laptop IP first:
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

Example: `inet 192.168.1.100`

**Laptop Browser Tab 2:**
```
http://localhost:5000/monitor
```

You see:
- Camera form
- Video preview
- Start Camera button

Fill form:
```
Patient ID: patient_laptop
Server URL: 192.168.1.100:5000
```

Click: **Start Camera**

---

## Now You Have Options

### Option A: Only Laptop Camera (Simplest)

**Stop here!** Laptop is capturing its own camera, dashboard showing results.

Your dashboard shows:
- Laptop camera metrics
- Heart rate, pain, emotion
- Charts with data

---

### Option B: Laptop + Phone Cameras (Multiple Sources)

**On your PHONE:**

1. Connect to **SAME WiFi as laptop**

2. Open phone browser:
```
http://192.168.1.100:5000/monitor
```

3. Fill form:
```
Patient ID: patient_phone
Server URL: 192.168.1.100:5000
```

4. Click: **Start Camera**

---

## Now Watch Both!

### What You'll See

**Laptop Tab 2 (Camera 1):**
```
Video from laptop webcam
Status: Live
Metrics updating in real-time
```

**Phone (Camera 2):**
```
Video from phone camera
Status: Live
Metrics updating in real-time
```

**Laptop Tab 1 (Dashboard):**
```
Both results showing together!

Laptop Metrics:
  Heart Rate: 72
  Pain: 20
  Emotion: neutral

Phone Metrics:
  Heart Rate: 85
  Pain: 35
  Emotion: happy

Combined Charts:
  All data from both cameras
  Red line (pain from both)
  Blue line (HR from both)
```

---

## ✅ Multiple Device Tracking

The system now tracks each camera separately by `patient_id`:

| Device | Patient ID | URL | Status |
|--------|------------|-----|--------|
| Laptop | `patient_laptop` | `http://localhost:5000/monitor` | Active |
| Phone | `patient_phone` | `http://192.168.x.x:5000/monitor` | Active |
| Dashboard | N/A | `http://localhost:5000` | Views all |

---

## 📊 View Individual or All

### Dashboard Default (View Most Recent)

```
http://localhost:5000
```

Shows latest patient data.

### Dashboard with Specific Patient

**In dashboard form, enter Patient ID:**
```
patient_laptop → Shows only laptop data
patient_phone  → Shows only phone data
```

---

## 🎯 Data Flow

```
Laptop Camera
    ↓
Frame capture every 2 sec
    ↓
POST /api/upload_frame
    {frame, patient_id: "patient_laptop"}
    ↓
Laptop Server processes
    ↓
Stores under patient_laptop
    ↓
Dashboard queries → Shows both patient_laptop + patient_phone


Phone Camera
    ↓
Frame capture every 2 sec
    ↓
POST /api/upload_frame
    {frame, patient_id: "patient_phone"}
    ↓
Laptop Server processes
    ↓
Stores under patient_phone
    ↓
Dashboard queries → Combines both
```

---

## 💡 Advanced: View Multiple Patients

You can run multiple capture sessions:

### Scenario: Monitor 3 People

```
Patient 1 (Laptop's own camera)
├─ Patient ID: patient_001
├─ Access URL: http://localhost:5000/monitor
└─ Status: Actively capturing

Patient 2 (Phone 1)
├─ Patient ID: patient_002
├─ Access URL: http://192.168.1.100:5000/monitor
└─ Status: Actively capturing

Patient 3 (Phone 2)
├─ Patient ID: patient_003
├─ Access URL: http://192.168.1.100:5000/monitor
└─ Status: Can rotate or keep separate
```

**View on Laptop Dashboard:**
```
- Load patient_001 → See data from laptop camera
- Load patient_002 → See data from phone 1
- Load patient_003 → See data from phone 2
```

---

## 🔄 Switching Patients

### On Dashboard:

1. Enter patient ID in form
2. Click "Load Patient"
3. Dashboard updates to show that patient's data
4. Charts refresh with that patient's history

### Continuous Monitoring:

Keep multiple browser tabs open:
- Tab A: Dashboard for patient_laptop
- Tab B: Dashboard for patient_phone
- Each auto-refreshes independently

---

## ⚙️ Configuration

### Change Laptop Camera to Different Patient

**Laptop Camera Tab:**
- Choose different patient ID in form
- Metrics will be saved under new patient ID
- Dashboard can switch between patients

### Same Patient from Multiple Devices

Want both laptop + phone saving to same patient ID?

**Use same Patient ID:**
```
Laptop form: patient_001
Phone form:  patient_001
```

Result:
- Both cameras' frames stored under patient_001
- Dashboard shows combined metrics
- Charts include data from both

---

## ✅ Verification Checklist

### Server Side
- [ ] Terminal shows: `Running on http://0.0.0.0:5000`
- [ ] Terminal is still open
- [ ] No error messages in red

### Laptop Dashboard
- [ ] Opens at `http://localhost:5000`
- [ ] Shows dashboard layout
- [ ] Auto-refresh works (updates every 5 sec)

### Laptop Camera
- [ ] Opens at `http://localhost:5000/monitor`
- [ ] Shows camera form
- [ ] Shows video preview
- [ ] Click "Start Camera" works
- [ ] Shows "Status: Live"
- [ ] Metrics updating

### Laptop Dashboard Receiving Data
- [ ] Refresh dashboard
- [ ] Shows data from laptop camera
- [ ] Metrics not 0
- [ ] Charts have data points

### Phone Camera (Optional)
- [ ] Opens at `http://192.168.1.100:5000/monitor`
- [ ] Shows camera form
- [ ] Shows video preview
- [ ] Metrics appearing
- [ ] Can see on laptop dashboard

---

## 🚀 Right Now!

```bash
# Terminal
./start_smart.sh

# Laptop Browser (Tab 1)
http://localhost:5000

# Laptop Browser (Tab 2)
http://localhost:5000/monitor

# Phone Browser (Optional)
http://YOUR_LAPTOP_IP:5000/monitor
```

---

## 🎓 Understanding Sessions

Each **Patient ID** = separate session:

```
All data for patient_001:
├─ Frame 1: HR 72, Pain 20
├─ Frame 2: HR 71, Pain 18
├─ Frame 3: HR 73, Pain 22
└─ Statistics calculated from these frames

All data for patient_002:
├─ Frame 1: HR 85, Pain 35
├─ Frame 2: HR 86, Pain 38
├─ Frame 3: HR 84, Pain 33
└─ Statistics calculated from these frames
```

Dashboard can view each separately or combined.

---

## 📝 Example Workflow

```
9:00 AM  - Start server
9:01 AM  - Open dashboard
9:02 AM  - Open laptop camera, ID: "session_1"
9:03 AM  - Dashboard shows session_1 data
9:05 AM  - Patient 1 done, open phone
9:06 AM  - Phone camera, ID: "session_2"
9:07 AM  - Switch dashboard: Now shows session_2 data
9:10 AM  - Compare: Load session_1 on different tab
          Shows side-by-side comparison
```

---

## 🎉 Now You Have

✅ Server running on laptop
✅ Laptop can capture its own camera
✅ Phone can capture its own camera  
✅ Both send to same server
✅ Dashboard shows all results
✅ Easy switching between patients

**That's it! Start using it!** 🚀
