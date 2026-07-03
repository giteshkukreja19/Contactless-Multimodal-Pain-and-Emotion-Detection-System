"""
database/db_init.py
Creates the SQLite database schema for the healthcare monitoring system.
Works on PC and Raspberry Pi — no external DB server needed.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "healthcare.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")   # safe concurrent reads/writes
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # ── Patients ────────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name       TEXT    NOT NULL,
            age             INTEGER NOT NULL,
            gender          TEXT    NOT NULL CHECK(gender IN ('Male','Female','Other')),
            blood_group     TEXT,
            weight_kg       REAL,
            height_cm       REAL,
            ward            TEXT    NOT NULL,
            bed_number      TEXT    NOT NULL,
            admission_date  TEXT    NOT NULL,
            diagnosis       TEXT,
            allergies       TEXT    DEFAULT 'None known',
            doctor_name     TEXT,
            nurse_name      TEXT,
            is_active       INTEGER DEFAULT 1,
            created_at      TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ── Discharge columns (added via migration if not present) ─────────────────
    for col, defn in [("discharge_date", "TEXT"), ("discharge_reason", "TEXT")]:
        try:
            conn.execute(f"ALTER TABLE patients ADD COLUMN {col} {defn}")
            conn.commit()
        except Exception:
            pass  # column already exists

    # ── Medical history (one row per condition per patient) ──────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS medical_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            condition   TEXT    NOT NULL,
            year        INTEGER
        )
    """)

    # ── Medications ─────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            name        TEXT    NOT NULL,
            dose        TEXT    NOT NULL,
            frequency   TEXT,
            route       TEXT    DEFAULT 'Oral',
            is_active   INTEGER DEFAULT 1
        )
    """)

    # ── Real-time vitals (written every ~2 s by the monitoring engine) ───────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS vitals (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id      INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            heart_rate      INTEGER,
            spo2            REAL,
            respiratory_rate INTEGER,
            temperature_c   REAL,
            systolic_bp     INTEGER,
            diastolic_bp    INTEGER,
            recorded_at     TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── Emotion / discomfort readings (written every ~5 s by AI engine) ─────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS emotion_readings (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id      INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            pain_score      REAL    DEFAULT 0,
            stress_score    REAL    DEFAULT 0,
            discomfort_score REAL   DEFAULT 0,
            distress_score  REAL    DEFAULT 0,
            calm_score      REAL    DEFAULT 0,
            neutral_score   REAL    DEFAULT 0,
            composite_score REAL    DEFAULT 0,
            pain_level_nrs  INTEGER DEFAULT 0,
            dominant_emotion TEXT,
            micro_expr_flags TEXT,          -- JSON array stored as text
            recorded_at     TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── Alerts ──────────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id      INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            severity        TEXT    NOT NULL CHECK(severity IN ('info','warning','danger')),
            message         TEXT    NOT NULL,
            is_acknowledged INTEGER DEFAULT 0,
            created_at      TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── Clinical notes ──────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS clinical_notes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
            author      TEXT    NOT NULL,
            note        TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ── Alert threshold settings per patient ────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS alert_thresholds (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id          INTEGER UNIQUE REFERENCES patients(id) ON DELETE CASCADE,
            distress_threshold  INTEGER DEFAULT 70,
            hr_upper            INTEGER DEFAULT 100,
            hr_lower            INTEGER DEFAULT 50,
            spo2_lower          REAL    DEFAULT 94.0,
            rr_upper            INTEGER DEFAULT 24,
            rr_lower            INTEGER DEFAULT 10
        )
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Database initialised at: {DB_PATH}")


if __name__ == "__main__":
    init_db()
