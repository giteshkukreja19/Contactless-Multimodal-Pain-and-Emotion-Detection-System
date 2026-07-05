"""
database/db_manager.py
Abstraction layer to switch between SQLite and Supabase
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Get database backend from environment (default: sqlite)
DATABASE_BACKEND = os.getenv("DATABASE_BACKEND", "sqlite").lower()

print(f"🗄️  Using database backend: {DATABASE_BACKEND.upper()}")

# Import the appropriate database module
if DATABASE_BACKEND == "supabase":
    print("Connecting to Supabase...")
    from database.supabase_db import *
    from database import supabase_db as db_module
elif DATABASE_BACKEND == "sqlite":
    print("Using SQLite...")
    from database.patient_db import *
    from database import patient_db as db_module
else:
    raise ValueError(f"Unknown DATABASE_BACKEND: {DATABASE_BACKEND}")


# Export all functions from the selected module
__all__ = [
    # Patient Management
    "add_patient",
    "update_patient",
    "delete_patient",
    "discharge_patient",
    "get_all_patients",
    "get_patient",
    
    # Medical History & Medications
    "add_medical_history",
    "get_medical_history",
    "add_medication",
    "get_medications",
    
    # Vitals
    "write_vitals",
    "get_latest_vitals",
    "get_vitals_history",
    
    # Emotions
    "write_emotion",
    "get_latest_emotion",
    "get_emotion_history",
    
    # Alerts
    "create_alert",
    "has_recent_unacked_alert",
    "get_active_alerts",
    "acknowledge_alert",
    "get_alert_log",
    
    # Clinical Notes
    "add_note",
    "get_notes",
    
    # Initialization
    "init_db"
]
