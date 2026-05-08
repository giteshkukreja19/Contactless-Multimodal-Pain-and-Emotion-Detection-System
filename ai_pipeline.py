"""
AI Pipeline: Emotion Detection + rPPG Heart Rate + Pain Fusion
Processes frames received from client (browser)
"""

import cv2
import numpy as np
from typing import Dict, Optional, Tuple
import base64
from io import BytesIO
from PIL import Image
import logging

logger = logging.getLogger(__name__)


class FaceDetector:
    """Detects faces using Haar Cascade"""
    def __init__(self):
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        if self.face_cascade.empty():
            logger.error("Failed to load face cascade classifier")
    
    def detect(self, frame: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Detect face in frame
        Returns: (x, y, w, h) or None
        """
        if frame is None:
            return None
        
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=5,
                minSize=(50, 50),
                maxSize=(600, 600)
            )
            
            if len(faces) > 0:
                # Return largest face
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                return (x, y, w, h)
        except Exception as e:
            logger.warning(f"Face detection error: {e}")
        
        return None


class EmotionDetector:
    """Detects emotions from face using DeepFace"""
    def __init__(self):
        try:
            from deepface import DeepFace
            self.DeepFace = DeepFace
            self.available = True
        except ImportError:
            logger.warning("DeepFace not available, emotion detection disabled")
            self.available = False
    
    def detect(self, face_roi: np.ndarray) -> Dict:
        """
        Detect emotion from face ROI
        Returns: {'emotion': str, 'confidence': float, 'scores': dict}
        """
        if not self.available or face_roi is None:
            return {'emotion': 'unknown', 'confidence': 0.0, 'scores': {}}
        
        try:
            results = self.DeepFace.analyze(
                face_roi,
                actions=['emotion'],
                enforce_detection=False,
                silent=True
            )
            
            if results and len(results) > 0:
                emotion_scores = results[0]['emotion']
                dominant = results[0]['dominant_emotion']
                confidence = emotion_scores.get(dominant, 0.0) / 100.0
                
                return {
                    'emotion': dominant,
                    'confidence': confidence,
                    'scores': emotion_scores
                }
        except Exception as e:
            logger.warning(f"Emotion detection error: {e}")
        
        return {'emotion': 'unknown', 'confidence': 0.0, 'scores': {}}


class rPPGHeartRateExtractor:
    """Extracts heart rate using rPPG (remote Photoplethysmography)"""
    def __init__(self, fps: int = 30, buffer_size: int = 300):
        self.fps = fps
        self.buffer_size = buffer_size
        self.green_buffer = []
        self.last_valid_hr = 0
    
    def extract_forehead_roi(self, frame: np.ndarray, 
                            face_bbox: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
        """Extract forehead region from face"""
        if frame is None or face_bbox is None:
            return None
        
        x, y, w, h = face_bbox
        # Forehead is upper 30% of face, centered horizontally
        forehead_y1 = max(0, y)
        forehead_y2 = min(frame.shape[0], y + int(h * 0.30))
        forehead_x1 = max(0, x + int(w * 0.15))
        forehead_x2 = min(frame.shape[1], x + int(w * 0.85))
        
        if forehead_y2 > forehead_y1 and forehead_x2 > forehead_x1:
            roi = frame[forehead_y1:forehead_y2, forehead_x1:forehead_x2]
            return roi
        
        return None
    
    def extract_green_signal(self, roi: np.ndarray) -> float:
        """Extract green channel mean (rPPG signal)"""
        if roi is None or roi.size == 0:
            return 0.0
        
        try:
            # Extract green channel (BGR format)
            green_ch = roi[:, :, 1].astype(np.uint8)
            
            # Apply bilateral filter for noise reduction
            green_filt = cv2.bilateralFilter(green_ch, 9, 75, 75)
            
            # Extract mean signal
            signal = np.mean(green_filt)
            return float(signal)
        except Exception as e:
            logger.warning(f"Green signal extraction error: {e}")
            return 0.0
    
    def compute_heart_rate(self) -> int:
        """
        Compute heart rate from green channel buffer
        Returns: HR in bpm
        """
        if len(self.green_buffer) < 90:  # Need at least 3 seconds @ 30fps
            return 0
        
        try:
            signal = np.array(self.green_buffer[-300:], dtype=float)  # Last 10 seconds
            
            # Remove trend
            x = np.arange(len(signal))
            z = np.polyfit(x, signal, 2)
            p = np.poly1d(z)
            signal = signal - p(x)
            
            # Normalize
            signal -= np.mean(signal)
            signal /= np.std(signal) if np.std(signal) > 0 else 1
            
            # Apply Hann window
            signal *= np.hanning(len(signal))
            
            # FFT
            fft = np.abs(np.fft.rfft(signal))
            freqs = np.fft.rfftfreq(len(signal), 1.0 / self.fps)
            
            # Heart rate band: 0.7-4 Hz
            mask = (freqs > 0.7) & (freqs < 4.0)
            if not np.any(mask):
                return int(self.last_valid_hr)
            
            # Find peak
            peak_idx = np.argmax(fft[mask])
            peak_freq = freqs[mask][peak_idx]
            hr = int(round(peak_freq * 60))
            
            # Sanity check
            if 40 <= hr <= 180:
                self.last_valid_hr = hr
                return hr
        except Exception as e:
            logger.warning(f"Heart rate computation error: {e}")
        
        return int(self.last_valid_hr)
    
    def update(self, frame: np.ndarray, face_bbox: Optional[Tuple]) -> int:
        """Process frame and return heart rate"""
        if face_bbox is None:
            return 0
        
        forehead_roi = self.extract_forehead_roi(frame, face_bbox)
        if forehead_roi is not None:
            signal = self.extract_green_signal(forehead_roi)
            if signal > 0:
                self.green_buffer.append(signal)
                if len(self.green_buffer) > self.buffer_size:
                    self.green_buffer.pop(0)
        
        return self.compute_heart_rate()


class PainScoreFusion:
    """Fuses emotion + heart rate into pain score"""
    
    # Emotion to pain mapping
    EMOTION_PAIN_MAP = {
        'pain': 0.8,
        'angry': 0.6,
        'fear': 0.5,
        'sad': 0.4,
        'disgust': 0.3,
        'surprise': 0.2,
        'neutral': 0.0,
        'happy': 0.0
    }
    
    def __init__(self):
        self.emotion_weight = 0.60
        self.heart_rate_weight = 0.40
    
    def compute_pain_score(self, emotion: str, emotion_conf: float, 
                          heart_rate: int) -> Dict:
        """
        Compute pain score by fusing emotion + heart rate
        Output: pain_score (0-100), alert (bool)
        """
        # Emotion-based pain
        emotion_pain = self.EMOTION_PAIN_MAP.get(emotion, 0.0) * emotion_conf
        
        # Heart rate-based pain (elevated HR indicates distress)
        # Normal HR: 60-100 bpm, Stressed HR: 100+ bpm
        if heart_rate > 0:
            hr_normalized = min(1.0, (heart_rate - 60) / 120.0)  # 0-1 scale
            hr_pain = max(0.0, hr_normalized)
        else:
            hr_pain = 0.0
        
        # Fused score
        pain_score = (
            emotion_pain * self.emotion_weight +
            hr_pain * self.heart_rate_weight
        )
        pain_score = min(1.0, max(0.0, pain_score))  # Clamp 0-1
        pain_score_100 = int(round(pain_score * 100))
        
        # Alert threshold
        alert = pain_score_100 >= 60
        
        return {
            'pain_score': pain_score_100,
            'emotion_component': int(emotion_pain * 100),
            'hr_component': int(hr_pain * 100),
            'alert': alert
        }


class AIPipeline:
    """Main AI processing pipeline"""
    def __init__(self):
        self.face_detector = FaceDetector()
        self.emotion_detector = EmotionDetector()
        self.hr_extractor = rPPGHeartRateExtractor()
        self.pain_fusion = PainScoreFusion()
        self.frame_count = 0
    
    def process_base64_frame(self, base64_str: str) -> Dict:
        """
        Process base64 encoded frame
        Input: base64 string
        Output: JSON with emotion, heart rate, pain score
        """
        try:
            # Decode base64
            if base64_str.startswith('data:image'):
                base64_str = base64_str.split(',')[1]
            
            image_data = base64.b64decode(base64_str)
            image = Image.open(BytesIO(image_data)).convert('RGB')
            frame = np.array(image)
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            return self.process_frame(frame)
        except Exception as e:
            logger.error(f"Base64 decoding error: {e}")
            return self.empty_result()
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Process OpenCV frame
        Output: JSON with all metrics
        """
        self.frame_count += 1
        
        result = {
            'frame_count': self.frame_count,
            'face_detected': False,
            'emotion': 'unknown',
            'emotion_confidence': 0.0,
            'heart_rate': 0,
            'pain_score': 0,
            'alert': False,
            'timestamp': None
        }
        
        # Detect face
        face_bbox = self.face_detector.detect(frame)
        if face_bbox is None:
            return result
        
        result['face_detected'] = True
        x, y, w, h = face_bbox
        
        # Extract emotion
        face_roi = frame[y:y+h, x:x+w]
        emotion_result = self.emotion_detector.detect(face_roi)
        result['emotion'] = emotion_result['emotion']
        result['emotion_confidence'] = emotion_result['confidence']
        
        # Extract heart rate
        heart_rate = self.hr_extractor.update(frame, face_bbox)
        result['heart_rate'] = heart_rate
        
        # Fuse into pain score
        pain_result = self.pain_fusion.compute_pain_score(
            emotion_result['emotion'],
            emotion_result['confidence'],
            heart_rate
        )
        result['pain_score'] = pain_result['pain_score']
        result['alert'] = pain_result['alert']
        
        return result
    
    def empty_result(self) -> Dict:
        """Return empty result on error"""
        return {
            'frame_count': self.frame_count,
            'face_detected': False,
            'emotion': 'unknown',
            'emotion_confidence': 0.0,
            'heart_rate': 0,
            'pain_score': 0,
            'alert': False,
            'error': 'Processing failed'
        }


# Global pipeline instance
_pipeline = None

def get_pipeline() -> AIPipeline:
    """Get singleton pipeline instance"""
    global _pipeline
    if _pipeline is None:
        _pipeline = AIPipeline()
    return _pipeline
