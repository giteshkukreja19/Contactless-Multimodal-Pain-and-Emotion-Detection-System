# Supabase Integration Guide

## ✅ What's Been Set Up

1. ✅ **Supabase Python Client** installed
2. ✅ **supabase_db.py** - All database functions work with Supabase
3. ✅ **db_manager.py** - Automatic switching between SQLite & Supabase
4. ✅ **.env file** - Store Supabase credentials securely
5. ✅ **supabase_schema.sql** - PostgreSQL schema file

---

## 🚀 Quick Start (5 minutes)

### 1. Create Supabase Project
```
- Visit https://supabase.com
- Sign up (free tier available)
- Create new project: "healthcare-monitor"
- Wait for initialization (~2-3 minutes)
```

### 2. Get Supabase Credentials
```
- Go to: Settings → API
- Copy: SUPABASE_URL (Project URL)
- Copy: SUPABASE_KEY (your anon public key)
```

### 3. Update .env File
```bash
# Edit .env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
DATABASE_BACKEND=supabase
```

### 4. Create Database Schema
```
- Go to Supabase Dashboard → SQL Editor
- Open: database/supabase_schema.sql
- Copy ALL SQL code
- Paste into SQL Editor
- Click "Execute" (play button)
- Wait for confirmation ✓
```

### 5. Test Connection
```bash
cd /Users/giteshkukreja/Downloads/healthcare_monitor_fixed\ 4
python3 -c "from database.db_manager import init_db; init_db()"
```

---

## 📝 How to Use (Updated Code)

### OLD (SQLite only):
```python
from database.patient_db import add_patient, get_patient
```

### NEW (Works with both):
```python
from database.db_manager import add_patient, get_patient

# Rest of code stays THE SAME!
add_patient({...})
get_patient(1)
```

**The good news:** Your existing app code doesn't need changes!

---

## 🔄 Switching Databases

### Use SQLite:
```bash
# In .env:
DATABASE_BACKEND=sqlite
```

### Use Supabase:
```bash
# In .env:
DATABASE_BACKEND=supabase
```

Restart the app and it automatically switches!

---

## 🧪 Test with Example Code

```python
from database.db_manager import (
    init_db, add_patient, get_patient,
    write_vitals, write_emotion, create_alert
)

# Initialize
init_db()

# Add a test patient
patient_id = add_patient({
    'full_name': 'Test Patient',
    'age': 45,
    'gender': 'Male',
    'ward': 'ICU',
    'bed_number': '101',
    'admission_date': '2026-04-13',
    'diagnosis': 'Testing'
})

# Write vitals
write_vitals(patient_id, hr=75, spo2=97.0, rr=16)

# Write emotion data
write_emotion(patient_id, {
    'pain_score': 3.5,
    'composite_score': 50.0,
    'dominant_emotion': 'Neutral'
})

# Create alert
create_alert(patient_id, 'info', 'Patient registered in Supabase')

print(f"✓ Test successful! Patient {patient_id} in Supabase")
```

---

## 📊 Advantages of Supabase

| Feature | SQLite | Supabase |
|---------|--------|----------|
| **Multi-user access** | ❌ Limited | ✅ Yes |
| **Remote access** | ❌ No | ✅ Yes |
| **Real-time sync** | ❌ No | ✅ Yes |
| **Scalability** | ❌ Limited | ✅ Unlimited |
| **Auth integration** | ❌ Manual | ✅ Built-in |
| **Backup/Recovery** | ❌ Manual | ✅ Automatic |
| **Cost** | ✅ Free | ✅ Free (generous tier) |

---

## 🆘 Troubleshooting

### Error: "SUPABASE_URL not found"
```bash
# Check .env file exists:
ls -la /Users/giteshkukreja/Downloads/healthcare_monitor_fixed\ 4/.env

# Update .env with your credentials
```

### Error: "Connection refused"
```bash
# Check internet connection
# Check SUPABASE_URL format (should start with https://)
# Verify your project is still running (check Supabase dashboard)
```

### Error: "Table doesn't exist"
```bash
# Run the SQL schema again:
# 1. Go to Supabase SQL Editor
# 2. Copy supabase_schema.sql
# 3. Click Execute
```

### Slow queries?
```
- Check Supabase dashboard for query performance
- Add more indexes (already included in schema.sql)
- Use limit() in queries
```

---

## 📋 File Structure

```
database/
  ├── db_init.py          ← SQLite initialization
  ├── patient_db.py       ← SQLite functions
  ├── supabase_db.py      ← Supabase functions (NEW)
  ├── db_manager.py       ← Abstraction layer (NEW)
  ├── supabase_schema.sql ← PostgreSQL schema (NEW)
  └── healthcare.db       ← SQLite file (keep for now)

.env                      ← Credentials (NEW)
requirements.txt          ← Updated with Supabase
```

---

## 🔒 Security Notes

1. **Never commit .env to Git** - Add to .gitignore (already done)
2. **Use Supabase Service Role Key for admin tasks** only
3. **Enable Row-Level Security (RLS)** in production
4. **Set Supabase APIs to public if needed** for mobile clients
5. **Use HTTPS** always

---

## 🎯 Next Steps

- [ ] Create Supabase account
- [ ] Run `supabase_schema.sql` in Supabase
- [ ] Update `.env` with credentials
- [ ] Test connection with example code
- [ ] Update your app imports (use db_manager)
- [ ] Run full app test
- [ ] Once stable, remove SQLite imports

---

## 📞 Support

- **Supabase Docs:** https://supabase.com/docs
- **Python Client:** https://github.com/supabase/supabase-py
- **Contact:** Need help? Check database/db_manager.py for available functions
