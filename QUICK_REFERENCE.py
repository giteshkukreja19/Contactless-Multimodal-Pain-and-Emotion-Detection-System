"""
Quick Reference Guide - CNN-LSTM Emotion & Pain Detection System

Copy-paste ready code examples for common use cases.
"""

# ============================================================================
# 1. BASIC USAGE - Single Frame Processing
# ============================================================================

from modules.integrated_monitoring import create_monitoring_system
import cv2

# Initialize once
monitor = create_monitoring_system(use_gpu=False)

# In your main loop
cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

while True:
    ret, frame = cap.read()
    
    # Detect face
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.05, 8, minSize=(60,60))
    
    if len(faces) > 0:
        x, y, w, h = faces[0]
        
        # Process through AI system
        result = monitor.process_frame(
            frame=frame,
            face_bbox=(x, y, w, h),
            frame_is_bgr=True
        )
        
        # Extract values
        emotion = result['emotion']['label']
        hr = int(result['heart_rate']['bpm'])
        pain = result['pain_score']
        alert = result['alert']['alert_triggered']
        
        print(f"Emotion: {emotion}, HR: {hr} bpm, Pain: {pain:.2f}, Alert: {alert}")


# ============================================================================
# 2. FLASK-SOCKETIO INTEGRATION
# ============================================================================

from flask import Flask
from flask_socketio import SocketIO, emit
from modules.integrated_monitoring import create_monitoring_system
import cv2
import threading

app = Flask(__name__)
socketio = SocketIO(app)
monitor = create_monitoring_system()

monitoring = False
cap = None

@socketio.on('start_monitoring')
def start_monitoring():
    global monitoring, cap
    
    monitoring = True
    cap = cv2.VideoCapture(0)
    
    def monitor_loop():
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        while monitoring:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.05, 8, minSize=(60,60))
            
            data = {
                'emotion': 'neutral',
                'heart_rate': 0,
                'pain_score': 0.0
            }
            
            if len(faces) > 0:
                result = monitor.process_frame(
                    frame=frame,
                    face_bbox=faces[0],
                    frame_is_bgr=True
                )
                
                data['emotion'] = result['emotion']['label']
                data['heart_rate'] = int(result['heart_rate']['bpm'])
                data['pain_score'] = float(result['pain_score'])
                
                if result['alert']['alert_triggered']:
                    data['alert'] = result['alert']['alert_type']
                    data['severity'] = result['alert']['severity']
            
            socketio.emit('patient_update', data)
    
    # Run in background thread
    thread = threading.Thread(target=monitor_loop)
    thread.daemon = True
    thread.start()

@socketio.on('stop_monitoring')
def stop_monitoring():
    global monitoring
    monitoring = False
    if cap:
        cap.release()


# ============================================================================
# 3. EMOTION DETECTION ONLY
# ============================================================================

from modules.cnn_lstm_emotion import EmotionLSTMPredictor
import cv2
import numpy as np

detector = EmotionLSTMPredictor(seq_len=15, device='cpu')

# Extract face and convert to RGB
face_frame = np.zeros((64, 64, 3), dtype=np.uint8)  # Your face frame

# Add frame to buffer
result = detector.predict(face_frame)

if result['buffer_full']:
    print(f"Emotion: {result['emotion']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Probabilities: {result['probabilities']}")


# ============================================================================
# 4. HEART RATE EXTRACTION ONLY
# ============================================================================

from modules.rpg_pipeline import StabilizedRPPGPipeline
import cv2
import numpy as np

rpg = StabilizedRPPGPipeline(fps=30, buffer_size=300, smooth_window=10)

# In your monitoring loop
for frame in video_frames:
    # Extract face region (RGB)
    result = rpg.process_frame(face_frame)
    
    if result['buffer_full'] and result['status'] == 'valid':
        print(f"Heart Rate: {result['heart_rate']:.0f} bpm")
        print(f"Confidence: {result['confidence']:.2f}")


# ============================================================================
# 5. PAIN FUSION ONLY (If you have emotion + HR from other sources)
# ============================================================================

from modules.pain_fusion import PainDetectionPipeline

pain_detector = PainDetectionPipeline()

# Your emotion detection (0-1)
emotion_score = 0.7

# Your heart rate
heart_rate = 120  # bpm

# Measurement confidence
confidence = 0.9

# Process
result = pain_detector.process(
    emotion_score=emotion_score,
    heart_rate=heart_rate,
    confidence=confidence
)

print(f"Pain Score: {result['pain_score']:.2f}")
print(f"Components: Emotion={result['components']['emotion']:.2f}, HR={result['components']['heart_rate']:.2f}")
print(f"Alert: {result['alert']['alert_triggered']}")
print(f"Trend: {result['trend']['trend']}")


# ============================================================================
# 6. BATCH PROCESSING (Multiple Frames with Buffering)
# ============================================================================

from modules.integrated_monitoring import create_monitoring_system
import cv2
import time

monitor = create_monitoring_system()
results_buffer = []

def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.05, 8, minSize=(60,60))
        
        if len(faces) > 0:
            result = monitor.process_frame(
                frame=frame,
                face_bbox=faces[0],
                frame_is_bgr=True
            )
            
            results_buffer.append({
                'frame': frame_count,
                'emotion': result['emotion']['label'],
                'heart_rate': int(result['heart_rate']['bpm']),
                'pain_score': result['pain_score'],
                'timestamp': time.time()
            })
        
        frame_count += 1
    
    cap.release()
    return results_buffer

# Process video
results = process_video('patient_video.mp4')

# Analyze results
pain_events = [r for r in results if r['pain_score'] > 0.6]
avg_hr = sum(r['heart_rate'] for r in results) / len(results)
print(f"Pain events: {len(pain_events)}")
print(f"Average HR: {avg_hr:.0f} bpm")


# ============================================================================
# 7. CUSTOM THRESHOLD TUNING
# ============================================================================

from modules.pain_fusion import MultimodalPainDetector

# Create detector with custom parameters
detector = MultimodalPainDetector(
    emotion_weight=0.6,          # 60% weight to emotion
    heart_rate_weight=0.4,       # 40% weight to HR
    ema_alpha=0.2,               # Smoothing: 0.2 * current + 0.8 * previous
    pain_threshold=0.65          # Alert when pain_score >= 0.65
)

# Test with different scenarios
test_cases = [
    (0.2, 70),   # Low emotion, normal HR
    (0.8, 80),   # High emotion, slightly elevated HR
    (0.5, 130),  # Medium emotion, high HR
    (0.9, 140),  # High emotion, very high HR
]

for emotion, hr in test_cases:
    result = detector.fuse(emotion, hr, confidence=0.9)
    alert = result['alert']['alert_triggered']
    print(f"Emotion: {emotion:.1f}, HR: {hr}, Pain: {result['pain_score']:.2f}, Alert: {alert}")


# ============================================================================
# 8. ERROR HANDLING & FALLBACK
# ============================================================================

from modules.integrated_monitoring import create_monitoring_system
import cv2

monitor = create_monitoring_system()

def process_frame_safe(frame, face_bbox, max_retries=3):
    """Process frame with error handling and retries"""
    
    for attempt in range(max_retries):
        try:
            result = monitor.process_frame(
                frame=frame,
                face_bbox=face_bbox,
                frame_is_bgr=True
            )
            
            if result['status'] == 'valid':
                return result
            elif result['status'] == 'processing':
                # Still buffering, this is OK
                return result
            else:
                raise Exception(f"Invalid status: {result['status']}")
        
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"Attempt {attempt+1} failed: {e}. Retrying...")
                continue
            else:
                print(f"Failed after {max_retries} attempts: {e}")
                return None
    
    return None


# ============================================================================
# 9. DATABASE LOGGING
# ============================================================================

from modules.integrated_monitoring import create_monitoring_system
import sqlite3
from datetime import datetime

monitor = create_monitoring_system()
db = sqlite3.connect('monitoring.db')

# Create table if not exists
db.execute('''
    CREATE TABLE IF NOT EXISTS monitoring_data (
        id INTEGER PRIMARY KEY,
        timestamp DATETIME,
        patient_id INT,
        emotion TEXT,
        heart_rate INT,
        pain_score REAL,
        alert BOOLEAN
    )
''')

# Process and log
result = monitor.process_frame(frame, face_bbox)

if result['status'] == 'valid':
    db.execute('''
        INSERT INTO monitoring_data 
        (timestamp, patient_id, emotion, heart_rate, pain_score, alert)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        datetime.now(),
        patient_id,
        result['emotion']['label'],
        int(result['heart_rate']['bpm']),
        result['pain_score'],
        result['alert']['alert_triggered']
    ))
    
    db.commit()


# ============================================================================
# 10. SYSTEM STATUS & DIAGNOSTICS
# ============================================================================

from modules.integrated_monitoring import create_monitoring_system

monitor = create_monitoring_system()

# Get system statistics
stats = monitor.get_statistics()

print(f"System Status:")
print(f"  Frames processed: {stats['frame_count']}")
print(f"  Face currently detected: {stats['face_detected']}")
print(f"  Emotion detector ready: {stats['emotion_detector']}")
print(f"  rPPG pipeline ready: {stats['rpg_pipeline']}")
print(f"  Pain detector ready: {stats['pain_detector']}")

if 'pain_detector_state' in stats:
    state = stats['pain_detector_state']
    print(f"  Pain detector state:")
    print(f"    Emotion smoothed: {state['emotion_smoothed']:.2f}")
    print(f"    HR smoothed: {state['hr_smoothed']:.2f}")
    print(f"    Pain score: {state['pain_score_smoothed']:.2f}")
    print(f"    History size: {state['history_length']}")

# Reset system if needed
monitor.reset()
print("System reset complete")


# ============================================================================
# 11. REAL-TIME VISUALIZATION (OpenCV)
# ============================================================================

import cv2
import numpy as np
from modules.integrated_monitoring import create_monitoring_system

monitor = create_monitoring_system()
cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.05, 8, minSize=(60,60))
    
    if len(faces) > 0:
        x, y, w, h = faces[0]
        result = monitor.process_frame(frame, (x, y, w, h), frame_is_bgr=True)
        
        # Draw face box
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Draw emotion text
        emotion_color = {
            'neutral': (200, 200, 200),
            'stress': (0, 255, 255),
            'pain': (0, 0, 255)
        }
        color = emotion_color.get(result['emotion']['label'], (255, 255, 255))
        
        cv2.putText(frame,
                   f"Emotion: {result['emotion']['label']} ({result['emotion']['score']:.2f})",
                   (x, y-30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Draw HR
        cv2.putText(frame,
                   f"HR: {int(result['heart_rate']['bpm'])} bpm",
                   (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw pain score
        pain_color = (int(result['pain_score']*255), 0, int(255 - result['pain_score']*255))
        cv2.putText(frame,
                   f"Pain: {result['pain_score']:.2f}",
                   (x, y+h+25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, pain_color, 2)
    
    cv2.imshow('AI Monitoring', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()


# ============================================================================
# CONFIGURATION CONSTANTS
# ============================================================================

# rPPG Parameters
RPG_CONFIG = {
    'fps': 30,
    'buffer_size': 300,           # ~10 seconds at 30fps
    'smooth_window': 10,          # Moving average window
    'bandpass_lowcut': 0.7,       # Hz (42 bpm minimum)
    'bandpass_highcut': 4.0,      # Hz (240 bpm maximum)
}

# Emotion Detection Parameters
EMOTION_CONFIG = {
    'seq_len': 15,                # LSTM sequence length
    'device': 'cpu',              # or 'cuda' for GPU
    'batch_size': 1,
}

# Pain Fusion Parameters
PAIN_CONFIG = {
    'emotion_weight': 0.6,        # 60% emotion influence
    'heart_rate_weight': 0.4,     # 40% HR influence
    'ema_alpha': 0.2,             # Smoothing factor
    'pain_threshold': 0.6,        # Alert threshold
    'alert_lockout_frames': 30,   # ~1 second at 30fps
}

# Clinical Thresholds
CLINICAL_CONFIG = {
    'hr_normal_min': 60,
    'hr_normal_max': 100,
    'hr_max_threshold': 150,
    'hr_min_threshold': 40,
}
