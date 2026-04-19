# 🚀 Supabase Setup - Next Steps

Your Supabase is connected! Now create the database schema:

## Step 1: Open Supabase SQL Editor

1. Go to: https://supabase.com/dashboard/project/juzkdfdevchtpywmtjzv
2. Click **SQL Editor** (left sidebar)
3. Click **New Query** or **New SQL File**

## Step 2: Copy & Paste This SQL

Copy everything below and paste into the SQL editor:

```sql
-- Healthcare Monitor Database Schema
-- Paste this into Supabase SQL Editor

CREATE TABLE IF NOT EXISTS patients (
    id BIGSERIAL PRIMARY KEY,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    blood_group TEXT,
    weight_kg REAL,
    height_cm REAL,
    ward TEXT NOT NULL,
    bed_number TEXT NOT NULL,
    admission_date TEXT NOT NULL,
    diagnosis TEXT,
    allergies TEXT DEFAULT 'None known',
    doctor_name TEXT,
    nurse_name TEXT,
    is_active BOOLEAN DEFAULT true,
    discharge_date TEXT,
    discharge_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medical_history (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    condition TEXT NOT NULL,
    year INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medications (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    dose TEXT NOT NULL,
    frequency TEXT,
    route TEXT DEFAULT 'Oral',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vitals (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    heart_rate INTEGER,
    spo2 REAL,
    respiratory_rate INTEGER,
    temperature_c REAL,
    systolic_bp INTEGER,
    diastolic_bp INTEGER,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emotion_readings (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    pain_score REAL DEFAULT 0,
    stress_score REAL DEFAULT 0,
    discomfort_score REAL DEFAULT 0,
    distress_score REAL DEFAULT 0,
    calm_score REAL DEFAULT 0,
    neutral_score REAL DEFAULT 0,
    composite_score REAL DEFAULT 0,
    pain_level_nrs INTEGER DEFAULT 0,
    dominant_emotion TEXT,
    micro_expr_flags JSONB,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    severity TEXT NOT NULL CHECK (severity IN ('info', 'warning', 'danger')),
    message TEXT NOT NULL,
    is_acknowledged BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS clinical_notes (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    author TEXT NOT NULL,
    note TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alert_thresholds (
    id BIGSERIAL PRIMARY KEY,
    patient_id BIGINT UNIQUE REFERENCES patients(id) ON DELETE CASCADE,
    distress_threshold INTEGER DEFAULT 70,
    hr_upper INTEGER DEFAULT 100,
    hr_lower INTEGER DEFAULT 50,
    spo2_lower REAL DEFAULT 94.0,
    rr_upper INTEGER DEFAULT 24,
    rr_lower INTEGER DEFAULT 10,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_patients_active ON patients(is_active);
CREATE INDEX idx_vitals_patient ON vitals(patient_id, recorded_at DESC);
CREATE INDEX idx_emotion_patient ON emotion_readings(patient_id, recorded_at DESC);
CREATE INDEX idx_alerts_patient ON alerts(patient_id, is_acknowledged);
CREATE INDEX idx_medical_history_patient ON medical_history(patient_id);
```

## Step 3: Execute SQL

1. Click **Execute** button (play icon) in SQL editor
2. Wait for confirmation ✅
3. Tables should appear in **Table Editor** (left sidebar)

## Step 4: Test It

Run this from terminal:

```bash
cd "/Users/giteshkukreja/Downloads/healthcare_monitor_fixed 4"
python3 << 'EOF'
from database.db_manager import add_patient, get_patient

# Add test patient
patient_id = add_patient({
    'full_name': 'Test Patient Supabase',
    'age': 50,
    'gender': 'Male',
    'blood_group': 'O+',
    'weight_kg': 75.0,
    'height_cm': 180,
    'ward': 'ICU',
    'bed_number': '101',
    'admission_date': '2026-04-13',
    'diagnosis': 'Testing Supabase',
    'doctor_name': 'Dr. Test'
})

print(f"✅ Patient created with ID: {patient_id}")

# Retrieve patient
patient = get_patient(patient_id)
print(f"📋 Retrieved: {patient['full_name']} in ward {patient['ward']}")
EOF
```

## Step 5: Verify in Supabase Dashboard

1. Go to **Table Editor** (left sidebar)
2. Click **patients** table
3. See your test patient record ✓

---

## ⚠️ Security Note

**Your API keys were shared in chat - they may be compromised.**

### Recommended: Regenerate Keys

1. Go to: https://supabase.com/dashboard/project/juzkdfdevchtpywmtjzv
2. Settings → API
3. Click **Regenerate** next to your keys
4. Update `.env` with new keys
5. Restart your app

### Keep Keys Safe

- ✅ Store in `.env` (not in Git)
- ✅ Use different keys for production
- ✅ Use Service Role Key only for admin operations
- ✅ Enable Row Level Security (RLS) in production

---

## 📊 Available Commands Now

```python
from database.db_manager import *

# Patients
add_patient(data)
get_patient(id)
get_all_patients()
update_patient(id, data)
discharge_patient(id)

# Vitals
write_vitals(patient_id, hr, spo2, rr, temp, sys_bp, dia_bp)
get_latest_vitals(patient_id)
get_vitals_history(patient_id, limit=60)

# Emotions
write_emotion(patient_id, scores)
get_latest_emotion(patient_id)
get_emotion_history(patient_id)

# Alerts
create_alert(patient_id, severity, message)
get_active_alerts(patient_id)
acknowledge_alert(alert_id)
```

All functions work with Supabase automatically! 🚀
