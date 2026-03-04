"""
Integration Guide: Connecting CNN-LSTM System to Existing Monitor Engine

This file shows how to integrate the new CNN-LSTM emotion detection and pain fusion system
with the existing monitor_engine.py without breaking current functionality.
"""

# ============================================================================
# OPTION 1: Minimal Integration (Non-Breaking Addition)
# ============================================================================
# Add this to monitor_engine.py without modifying existing code

class MonitorEngineWithAI(PatientMonitorEngine):
    """Extended monitor engine with CNN-LSTM and pain fusion"""
    
    def __init__(self, patient_id, video_path):
        super().__init__(patient_id, video_path)
        
        # Import AI components
        try:
            from modules.integrated_monitoring import create_monitoring_system
            self.ai_monitor = create_monitoring_system(use_gpu=False)
            self.use_ai = True
        except Exception as e:
            logger.warning(f"AI monitoring disabled: {e}")
            self.ai_monitor = None
            self.use_ai = False
    
    def _run(self):
        """Main monitoring loop with AI enabled"""
        
        self.fps = 30
        self.is_running = True
        n = 0
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Existing face detection code
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=8,
                minSize=(60, 60),
                maxSize=(300, 300)
            )
            
            if len(faces) > 0:
                x, y, w, h = faces[0]
                face_lm = True
            else:
                face_lm = False
            
            # NEW: AI-Enhanced Processing
            ai_result = None
            if self.use_ai and face_lm:
                try:
                    ai_result = self.ai_monitor.process_frame(
                        frame=frame,
                        face_bbox=(x, y, w, h),
                        frame_is_bgr=True
                    )
                except Exception as e:
                    logger.warning(f"AI processing error: {e}")
            
            # Prepare data for emission
            data = {
                'patient_id': self.patient_id,
                'heart_rate': self.hr,
                'face_detected': face_lm,
                'timestamp': time.time()
            }
            
            # NEW: Add AI results if available
            if ai_result:
                data.update({
                    'emotion': ai_result['emotion']['label'],
                    'pain_score': ai_result['pain_score'],
                    'pain_alert': ai_result['alert'].get('alert_triggered', False),
                    'pain_severity': ai_result['alert'].get('severity'),
                    'trend': ai_result['trend']['trend']
                })
            
            # Emit to frontend
            socketio.emit('patient_update', data, room=f"patient_{self.patient_id}")
            
            n += 1
            time.sleep(1.0 / self.fps)


# ============================================================================
# OPTION 2: Full Integration (Complete Replacement)
# ============================================================================
# Replace heart rate and emotion detection with AI system

def integrated_monitor_engine_run(self):
    """
    Completely integrated monitoring with AI.
    Replace PatientMonitorEngine._run() with this function.
    
    Benefits:
    - Single unified heart rate estimation (rPPG)
    - Temporal emotion detection (LSTM)
    - Automatic pain fusion
    - Better stability and accuracy
    """
    
    from modules.integrated_monitoring import create_monitoring_system
    
    # Initialize AI monitoring
    ai_monitor = create_monitoring_system(use_gpu=False)
    
    self.fps = 30
    self.is_running = True
    n = 0
    
    while self.is_running:
        ret, frame = self.cap.read()
        if not ret:
            break
        
        # Face detection (unchanged)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.05,
            minNeighbors=8,
            minSize=(60, 60),
            maxSize=(300, 300)
        )
        
        face_detected = len(faces) > 0
        face_bbox = faces[0] if face_detected else None
        
        # AI Processing
        ai_result = None
        if face_detected:
            try:
                ai_result = ai_monitor.process_frame(
                    frame=frame,
                    face_bbox=face_bbox,
                    frame_is_bgr=True
                )
            except Exception as e:
                logger.error(f"AI processing failed: {e}")
        
        # Extract vitals
        hr = 0
        rr = 0
        emotion = 'neutral'
        emotion_score = 0.0
        pain_score = 0.0
        pain_alert = False
        
        if ai_result and ai_result['status'] == 'valid':
            # Use AI-estimated vitals
            hr = int(ai_result['heart_rate']['bpm'])
            emotion = ai_result['emotion']['label']
            emotion_score = ai_result['emotion']['score']
            pain_score = ai_result['pain_score']
            pain_alert = ai_result['alert'].get('alert_triggered', False)
        
        # Prepare data packet
        data = {
            'patient_id': self.patient_id,
            'heart_rate': hr,
            'respiratory_rate': rr,
            'emotion': emotion,
            'emotion_score': emotion_score,
            'pain_score': pain_score,
            'face_detected': face_detected,
            'pain_alert': pain_alert,
            'timestamp': time.time(),
            'system': 'ai_unified'
        }
        
        # Store in database only when face detected
        if face_detected and n % max(1, self.fps) == 0:
            try:
                self.db.write_vitals(
                    patient_id=self.patient_id,
                    heart_rate=hr,
                    spo2=95,  # Fixed value from camera, not measured
                    respiratory_rate=rr
                )
                
                self.db.write_emotion(
                    patient_id=self.patient_id,
                    composite_score=pain_score,
                    pain_level_nrs=int(pain_score * 10),
                    dominant_emotion=emotion,
                    detection_method='ai_cnn_lstm'
                )
            except Exception as e:
                logger.warning(f"Database write failed: {e}")
        
        # Check for alerts
        if pain_alert:
            try:
                self.db.write_alert(
                    patient_id=self.patient_id,
                    alert_type='pain_detected',
                    severity=ai_result['alert'].get('severity', 'medium'),
                    details=f"Pain score: {pain_score:.2f}"
                )
            except Exception as e:
                logger.warning(f"Alert logging failed: {e}")
        
        # Emit to frontend
        socketio.emit('patient_update', data, room=f"patient_{self.patient_id}")
        
        n += 1
        time.sleep(1.0 / self.fps)


# ============================================================================
# OPTION 3: Gradual Migration Pattern
# ============================================================================
# Use AI system alongside existing system for comparison and validation

def hybrid_monitoring_run(self):
    """
    Run both old and new systems in parallel.
    Good for validation, A/B testing, and gradual migration.
    """
    
    from modules.integrated_monitoring import create_monitoring_system
    
    ai_monitor = create_monitoring_system(use_gpu=False)
    
    # Tracking for comparison
    comparison_log = []
    
    self.fps = 30
    n = 0
    
    while self.is_running:
        ret, frame = self.cap.read()
        if not ret:
            break
        
        # Face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.05, 8, minSize=(60,60))
        
        if len(faces) > 0:
            # Process with both systems
            x, y, w, h = faces[0]
            
            # Old system (existing code)
            old_hr, old_emotion = self._process_old_system(frame, (x, y, w, h))
            
            # New AI system
            ai_result = ai_monitor.process_frame(
                frame=frame,
                face_bbox=(x, y, w, h),
                frame_is_bgr=True
            )
            new_hr = int(ai_result['heart_rate']['bpm']) if ai_result else 0
            new_emotion = ai_result['emotion']['label'] if ai_result else 'neutral'
            
            # Log comparison
            comparison_log.append({
                'frame': n,
                'old_hr': old_hr,
                'new_hr': new_hr,
                'old_emotion': old_emotion,
                'new_emotion': new_emotion,
                'hr_diff': abs(old_hr - new_hr),
                'emotion_match': old_emotion == new_emotion
            })
            
            # Send both to frontend (can display both or let frontend choose)
            data = {
                'patient_id': self.patient_id,
                'vitals': {
                    'old_system': {'hr': old_hr, 'emotion': old_emotion},
                    'ai_system': {'hr': new_hr, 'emotion': new_emotion}
                },
                'timestamp': time.time()
            }
            
            socketio.emit('patient_update', data)
        
        n += 1
        time.sleep(1.0 / self.fps)
    
    # Print comparison statistics
    self._print_comparison_stats(comparison_log)


# ============================================================================
# Frontend Integration
# ============================================================================

"""
Update patient.html to display AI results:

<!-- In the waveform section -->
<div id="pain-score-display" style="display:none;">
    <h3>Pain Detection</h3>
    <div id="pain-score" style="font-size: 24px; font-weight: bold; color: red;">
        Pain: --
    </div>
    <div id="pain-alert" style="color: red; font-weight: bold; display:none;">
        ⚠️ ALERT: Pain Detected
    </div>
    <div id="pain-trend" style="color: gray;">
        Trend: --
    </div>
    <div id="pain-components" style="font-size: 12px; color: gray;">
        <div>Emotion: <span id="emotion-component">--</span></div>
        <div>Heart Rate: <span id="hr-component">--</span></div>
    </div>
</div>

<!-- Add to JavaScript socket listener -->
<script>
socket.on('patient_update', function(data) {
    // Existing code...
    
    // NEW: Update pain score display
    if (data.pain_score !== undefined) {
        document.getElementById('pain-score-display').style.display = 'block';
        
        // Pain score with color coding
        const painScore = data.pain_score;
        let color = 'green';
        if (painScore > 0.4) color = 'orange';
        if (painScore > 0.6) color = 'red';
        if (painScore > 0.8) color = 'darkred';
        
        document.getElementById('pain-score').style.color = color;
        document.getElementById('pain-score').textContent = `Pain: ${(painScore * 100).toFixed(1)}%`;
        
        // Alert display
        if (data.pain_alert) {
            document.getElementById('pain-alert').style.display = 'block';
            // Play alert sound
            playAlertSound();
        } else {
            document.getElementById('pain-alert').style.display = 'none';
        }
        
        // Trend display
        if (data.trend) {
            document.getElementById('pain-trend').textContent = 
                `Trend: ${data.trend.trend.toUpperCase()}`;
        }
    }
});
</script>
"""


# ============================================================================
# Configuration Tweaking
# ============================================================================

"""
Adjust these parameters in __init__.py or configuration file:

AI_CONFIG = {
    # CNN-LSTM
    'emotion_seq_len': 15,
    'emotion_device': 'cpu',  # or 'cuda'
    
    # rPPG
    'rpg_buffer_size': 300,
    'rpg_smooth_window': 10,
    'rpg_fps': 30,
    
    # Pain Fusion
    'emotion_weight': 0.6,
    'heart_rate_weight': 0.4,
    'ema_alpha': 0.2,
    'pain_threshold': 0.6,
    'alert_lockout_frames': 30,
    
    # Clinical Thresholds
    'hr_normal_min': 60,
    'hr_normal_max': 100,
    'hr_max_threshold': 150,
    'hr_min_threshold': 40
}
"""
