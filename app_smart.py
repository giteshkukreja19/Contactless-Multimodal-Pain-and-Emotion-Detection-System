"""
Backend Flask App: Receives frames from client and processes with AI pipeline
Author: Healthcare Monitor System
"""

import os
import json
import logging
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
from datetime import datetime

# Custom modules
from ai_pipeline import get_pipeline
from signal_processor import MultimodalFusion

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global state
pipeline = get_pipeline()
fusion = MultimodalFusion()

# Patient sessions (in-memory; use DB in production)
patient_sessions = {}


# ═══════════════════════════════════════════════════════════════
#  Static files and templates
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Dashboard homepage"""
    return render_template('dashboard.html')


@app.route('/monitor')
def monitor():
    """Patient monitoring page (camera capture)"""
    return render_template('monitor.html')


@app.route('/static/<path:path>')
def send_static(path):
    """Serve static files"""
    return send_from_directory('static', path)


# ═══════════════════════════════════════════════════════════════
#  API: Frame Upload and Processing
# ═══════════════════════════════════════════════════════════════

@app.route('/api/upload_frame', methods=['POST'])
def upload_frame():
    """
    Receive base64 frame from client and process
    
    Request JSON:
    {
        "frame": "data:image/jpeg;base64,/9j/...",
        "patient_id": "patient_001"
    }
    
    Response JSON:
    {
        "success": true,
        "data": {
            "face_detected": true,
            "emotion": "neutral",
            "heart_rate": 72,
            "pain_score": 22,
            "alert": false,
            "timestamp": "2026-04-13T10:30:45Z"
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'frame' not in data:
            return jsonify({'success': False, 'error': 'Missing frame data'}), 400
        
        frame_base64 = data['frame']
        patient_id = data.get('patient_id', 'unknown')
        
        # Process frame
        result = pipeline.process_base64_frame(frame_base64)
        
        # Apply smoothing and debouncing
        if result['face_detected']:
            fused = fusion.fuse(
                result['emotion_confidence'],
                result['heart_rate'],
                result['pain_score']
            )
            
            result['heart_rate'] = fused['smooth_hr']
            result['pain_score'] = fused['smooth_pain']
            result['alert'] = any(fused['alerts'].values())
        
        result['timestamp'] = datetime.utcnow().isoformat() + 'Z'
        
        # Store in session
        if patient_id not in patient_sessions:
            patient_sessions[patient_id] = {
                'results': [],
                'started_at': datetime.utcnow().isoformat()
            }
        
        patient_sessions[patient_id]['results'].append(result)
        
        # Keep only last 100 results
        if len(patient_sessions[patient_id]['results']) > 100:
            patient_sessions[patient_id]['results'].pop(0)
        
        logger.info(f"[{patient_id}] Face: {result['face_detected']}, "
                   f"Emotion: {result['emotion']}, "
                   f"HR: {result['heart_rate']}, "
                   f"Pain: {result['pain_score']}")
        
        return jsonify({
            'success': True,
            'data': result
        })
    
    except Exception as e:
        logger.error(f"Frame upload error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════
#  API: Patient Session Management
# ═══════════════════════════════════════════════════════════════

@app.route('/api/patients/<patient_id>/start', methods=['POST'])
def start_patient_session(patient_id):
    """Start monitoring session for patient"""
    fusion.reset()  # Reset smoothing state
    
    patient_sessions[patient_id] = {
        'results': [],
        'started_at': datetime.utcnow().isoformat(),
        'status': 'active'
    }
    
    return jsonify({
        'success': True,
        'message': f'Session started for {patient_id}',
        'patient_id': patient_id
    })


@app.route('/api/patients/<patient_id>/stop', methods=['POST'])
def stop_patient_session(patient_id):
    """Stop monitoring session"""
    if patient_id in patient_sessions:
        patient_sessions[patient_id]['status'] = 'stopped'
    
    return jsonify({
        'success': True,
        'message': f'Session stopped for {patient_id}'
    })


@app.route('/api/patients/<patient_id>/results', methods=['GET'])
def get_patient_results(patient_id):
    """Get all results for patient in session"""
    if patient_id not in patient_sessions:
        return jsonify({'success': False, 'error': 'No session found'}), 404
    
    results = patient_sessions[patient_id]['results']
    
    # Calculate statistics
    face_detected_count = sum(1 for r in results if r['face_detected'])
    avg_pain = np.mean([r['pain_score'] for r in results if r['face_detected']]) if results else 0
    avg_hr = np.mean([r['heart_rate'] for r in results if r['face_detected'] and r['heart_rate'] > 0]) if results else 0
    max_pain = max([r['pain_score'] for r in results if r['face_detected']], default=0)
    alert_count = sum(1 for r in results if r['alert'])
    
    return jsonify({
        'success': True,
        'patient_id': patient_id,
        'total_frames': len(results),
        'face_detected_frames': face_detected_count,
        'statistics': {
            'avg_pain_score': round(avg_pain, 1),
            'max_pain_score': max_pain,
            'avg_heart_rate': int(avg_hr),
            'total_alerts': alert_count
        },
        'recent_results': results[-20:]  # Last 20 frames
    })


@app.route('/api/patients/<patient_id>/latest', methods=['GET'])
def get_latest_result(patient_id):
    """Get latest result for patient"""
    if patient_id not in patient_sessions or not patient_sessions[patient_id]['results']:
        return jsonify({'success': False, 'error': 'No data yet'}), 404
    
    latest = patient_sessions[patient_id]['results'][-1]
    
    return jsonify({
        'success': True,
        'data': latest
    })


# ═══════════════════════════════════════════════════════════════
#  Health check
# ═══════════════════════════════════════════════════════════════

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat(),
        'active_patients': len(patient_sessions)
    })


# ═══════════════════════════════════════════════════════════════
#  Error handlers
# ═══════════════════════════════════════════════════════════════

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'Frame too large (max 16MB)'}), 413


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


# ═══════════════════════════════════════════════════════════════
#  Main
# ═══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    # Get IP address
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print("\n" + "="*70)
    print("Healthcare Monitoring System - Backend Server")
    print("="*70)
    print(f"\n✓ Server running on: http://{local_ip}:5000")
    print(f"✓ Dashboard: http://{local_ip}:5000/")
    print(f"✓ Monitor: http://{local_ip}:5000/monitor")
    print(f"\nTo access from mobile:")
    print(f"  → Open browser and go to: http://{local_ip}:5000/monitor")
    print("\nAPI Endpoints:")
    print(f"  → POST /api/upload_frame - Upload frame for processing")
    print(f"  → GET  /api/patients/<id>/latest - Get latest result")
    print("="*70 + "\n")
    
    # Run server
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=False,
        threaded=True
    )
