# 🚀 5-MINUTE SETUP - Laptop Server, Multiple Clients

## What You Get

```
Laptop = Server + Camera Client
Phone  = Camera Client (optional)

All data syncs to laptop dashboard!
```

---

## 1️⃣ Start Server (Terminal)

```bash
cd "healthcare_monitor_fixed 4"
./start_smart.sh
```

Wait for:
```
Running on http://0.0.0.0:5000
```

**Keep terminal open!**

---

## 2️⃣ Open Dashboard (Laptop Browser Tab 1)

```
http://localhost:5000
```

---

## 3️⃣ Open Laptop Camera (Laptop Browser Tab 2)

```
http://localhost:5000/monitor
```

Fill form:
```
Patient ID: person_1
Server URL: 192.168.x.x:5000
```

Find your IP:
```bash
ifconfig | grep "inet " | grep -v 127
```

Click: **Start Camera**

---

## 4️⃣ That's It! 

Laptop now:
- ✅ Captures video
- ✅ Shows metrics in real-time
- ✅ Dashboard displays results

---

## 5️⃣ Add Phone (Optional)

**On phone browser:**

Get laptop IP (same as step 3):
```
http://192.168.1.100:5000/monitor
```

Fill form:
```
Patient ID: person_2
Server URL: 192.168.1.100:5000
```

Click: **Start Camera**

---

## 🎯 Now You Have

**Laptop Tab 1 (Dashboard):**
- Shows all results
- Switch between patients
- View charts

**Laptop Tab 2 (Laptop Camera):**
- Your own camera
- Real-time metrics
- Person 1 data

**Phone (Optional):**
- Phone camera
- Sends to same server
- Person 2 data
- Visible on dashboard

---

## 📊 Switch Patients on Dashboard

```
Change: Person 1 → Person 2
Click: Load Patient

Dashboard updates instantly!
```

---

## ✅ Success When You See

- ✅ Dashboard loads empty
- ✅ Laptop camera shows video
- ✅ Status: "Live" (green)
- ✅ Metrics showing numbers
- ✅ Dashboard updates with data
- ✅ Charts drawing lines

---

## 📁 Quick File Reference

| File | Purpose |
|------|---------|
| `app_smart.py` | Backend (running) |
| `templates/monitor.html` | Camera page |
| `templates/dashboard.html` | Dashboard page |
| `static/js/monitor.js` | Camera logic |

---

## 🔗 All URLs

| Purpose | URL |
|---------|-----|
| Dashboard | http://localhost:5000 |
| Laptop Camera | http://localhost:5000/monitor |
| Phone Camera | http://192.168.x.x:5000/monitor |

---

## 🎓 Understanding Patient IDs

```
Different IDs = Different sessions:
  Laptop: person_1 → Tracked separately
  Phone:  person_2 → Tracked separately
  Dashboard: Can view either

Same ID = Same session:
  Laptop: shared → Frames combined
  Phone:  shared → Frames combined
  Dashboard: Combined metrics
```

---

## ⚠️ Common Mistakes Avoided

❌ Wrong: Use `http://localhost` on phone
✅ Right: Use `192.168.x.x` on phone

❌ Wrong: Include `http://` in Server URL field
✅ Right: Just `192.168.x.x:5000`

❌ Wrong: Close terminal before opening pages
✅ Right: Keep terminal OPEN

---

## 🆘 Quick Troubleshooting

| Problem | Fix |
|---------|-----|
| Dashboard blank | Refresh page (Cmd+R) |
| Camera not showing | Grant permission + restart |
| Server not running | Run `./start_smart.sh` |
| Connection refused | Check IP, same WiFi |

---

## 🎉 You're Ready!

```bash
./start_smart.sh
```

Then:
1. Dashboard: http://localhost:5000
2. Camera: http://localhost:5000/monitor
3. Start Camera
4. Done!

---

**Optional:** Add phone camera same way with different patient ID.

**Questions?** See `VISUAL_GUIDE_MULTI_CLIENT.md`
