# 📚 Documentation Index - All Guides

## 🚀 START HERE

**If you have 5 minutes:**
→ [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md)

**If you have 10 minutes:**
→ [QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md)

**If you have 20 minutes:**
→ [LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md](LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md)

---

## 📖 Complete Documentation

### Quick References
| Document | Purpose | Read Time |
|----------|---------|-----------|
| [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md) | Fastest setup | 2 min |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | Cheat sheet | 2 min |
| [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) | Architecture overview | 3 min |

### Setup & Configuration
| Document | Purpose | Read Time |
|----------|---------|-----------|
| [QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md) | Visual quick start | 5 min |
| [LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md](LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md) | Detailed setup | 10 min |
| [DEVICE_SETUP.md](DEVICE_SETUP.md) | Step-by-step walkthrough | 15 min |
| [PHONE_CAPTURES_LAPTOP_DISPLAYS.md](PHONE_CAPTURES_LAPTOP_DISPLAYS.md) | Device role setup | 10 min |

### Technical Guides
| Document | Purpose | Read Time |
|----------|---------|-----------|
| [VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md) | Architecture diagrams | 10 min |
| [MULTI_CLIENT_SUPPORT_VERIFIED.md](MULTI_CLIENT_SUPPORT_VERIFIED.md) | Technical verification | 8 min |
| [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) | Comprehensive reference | 30 min |

### Troubleshooting
| Document | Purpose | Read Time |
|----------|---------|-----------|
| [FIX_REVERSED_SETUP.md](FIX_REVERSED_SETUP.md) | Fix if roles reversed | 5 min |
| [COMPLETE_SETUP_SUMMARY.md](COMPLETE_SETUP_SUMMARY.md) | Full troubleshooting | 10 min |

### Feature Overviews
| Document | Purpose | Read Time |
|----------|---------|-----------|
| [README_SMART.md](README_SMART.md) | System features | 5 min |
| [AI_EMOTION_PAIN_DETECTION_README.md](AI_EMOTION_PAIN_DETECTION_README.md) | AI models | 10 min |
| [CNN_LSTM_IMPLEMENTATION.md](CNN_LSTM_IMPLEMENTATION.md) | Deep learning details | 15 min |

---

## 🎯 Find by Use Case

### "I just want to get it working NOW!"
1. Read: [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md)
2. Run: `./start_smart.sh`
3. Open: `http://localhost:5000`
4. Done!

### "I want laptop + phone setup"
1. Read: [QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md)
2. Setup laptop as server + client
3. Setup phone as client
4. View all data on dashboard

### "I need detailed step-by-step"
1. Read: [LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md](LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md)
2. Follow each section
3. Verify each step
4. Ask questions about specific parts

### "I want to understand the architecture"
1. Read: [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)
2. Read: [VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md)
3. Read: [MULTI_CLIENT_SUPPORT_VERIFIED.md](MULTI_CLIENT_SUPPORT_VERIFIED.md)

### "Something is broken!"
1. Read: [FIX_REVERSED_SETUP.md](FIX_REVERSED_SETUP.md)
2. Check: [COMPLETE_SETUP_SUMMARY.md](COMPLETE_SETUP_SUMMARY.md)
3. Try: Troubleshooting section in [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md)

### "I need API documentation"
→ [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - API section

### "I want to modify the code"
1. Read: [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - Configuration section
2. Read: [MULTI_CLIENT_SUPPORT_VERIFIED.md](MULTI_CLIENT_SUPPORT_VERIFIED.md) - How it works

### "I want to deploy to production"
→ [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - Production deployment section

---

## 📁 Files You'll Edit

### Configuration Changes
- `static/js/monitor.js` - Line 13: Change frame rate
- `app_smart.py` - Line 235: Change alert threshold
- `ai_pipeline.py` - Line 35: Tune face detection

### UI Customization
- `templates/monitor.html` - Customize camera page
- `templates/dashboard.html` - Customize dashboard
- `static/css/style.css` - Change colors/styling

### Deployment
- `requirements_smart.txt` - Python dependencies
- `start_smart.sh` - Launch script (macOS/Linux)
- `start_smart.bat` - Launch script (Windows)

---

## 🔑 Key Concepts

### Patient ID
Each device gets a patient_id (e.g., "person_1", "person_2")
→ Tracks them separately on server
→ Dashboard can switch between patients

### Server URL
Format: `192.168.1.100:5000` (NO `http://`)
→ Tells client where to send frames
→ Found via: `ifconfig | grep "inet " | grep -v 127`

### Three Roles
1. **Server**: Flask app (always on laptop)
2. **Client-Camera**: Any device with camera (laptop, phone)
3. **Client-Dashboard**: Any device viewing results (laptop, phone)

---

## 📊 Document Decision Tree

```
START
  │
  ├─ "How do I start?" 
  │  → 5_MINUTE_SETUP.md
  │
  ├─ "What URLs do I use?"
  │  → QUICK_REFERENCE.md
  │
  ├─ "How does it work?"
  │  → VISUAL_GUIDE_MULTI_CLIENT.md
  │
  ├─ "Step-by-step setup?"
  │  → LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md
  │
  ├─ "Something broken?"
  │  → FIX_REVERSED_SETUP.md
  │
  ├─ "Need details?"
  │  → SMART_SYSTEM_GUIDE.md
  │
  └─ "I need help!"
     → See troubleshooting section in any guide
```

---

## 🎓 Learning Path

**Day 1: Get it working**
1. [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md)
2. Start server & capture
3. Check dashboard

**Day 2: Add phone**
1. [QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md)
2. Understand multi-client
3. Test with phone

**Day 3: Master it**
1. [VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md)
2. [MULTI_CLIENT_SUPPORT_VERIFIED.md](MULTI_CLIENT_SUPPORT_VERIFIED.md)
3. Understand all parts

**Day 4: Deploy**
1. [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - Deployment section
2. Setup database
3. Move to production

---

## ⚡ Emergency Guide

**Dashboard blank?**
→ [FIX_REVERSED_SETUP.md](FIX_REVERSED_SETUP.md)

**Can't connect?**
→ [DEVICE_SETUP.md](DEVICE_SETUP.md) - Troubleshooting

**Metrics jumping?**
→ [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - Signal processing

**Need API endpoints?**
→ [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) - API documentation

**Want to modify code?**
→ [MULTI_CLIENT_SUPPORT_VERIFIED.md](MULTI_CLIENT_SUPPORT_VERIFIED.md) - How it works

---

## 📞 Support Map

| Question | Answer |
|----------|--------|
| Which file do I read first? | [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md) |
| How do I use laptop + phone? | [QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md) |
| What are the URLs? | [QUICK_REFERENCE.md](QUICK_REFERENCE.md) |
| How does it work? | [VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md) |
| Complete setup? | [LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md](LAPTOP_SERVER_CLIENT_PHONE_CLIENT.md) |
| Troubleshooting? | [FIX_REVERSED_SETUP.md](FIX_REVERSED_SETUP.md) |
| API endpoints? | [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md) |

---

## ✅ Verification Checklist

After reading each doc, verify:

**[5_MINUTE_SETUP.md](5_MINUTE_SETUP.md)**
- [ ] Server runs
- [ ] Dashboard loads
- [ ] Camera starts
- [ ] Dashboard updates

**[QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md](QUICK_START_LAPTOP_SERVER_PHONE_CLIENT.md)**
- [ ] Understand laptop role
- [ ] Understand phone role
- [ ] Know which URLs to use
- [ ] Can explain patient_id concept

**[VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md)**
- [ ] Understand data flow
- [ ] Can draw architecture
- [ ] Know how server stores data
- [ ] Understand dashboard queries

---

## 🚀 You're Ready!

Pick a guide from "START HERE" and begin!

**Most Popular Starting Point:**
→ [5_MINUTE_SETUP.md](5_MINUTE_SETUP.md)

**Most Comprehensive Guide:**
→ [SMART_SYSTEM_GUIDE.md](SMART_SYSTEM_GUIDE.md)

**Best for Visual Learners:**
→ [VISUAL_GUIDE_MULTI_CLIENT.md](VISUAL_GUIDE_MULTI_CLIENT.md)

---

**Questions? Pick a guide and start reading!** 📖✨
