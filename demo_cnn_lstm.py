"""
Demonstration script for CNN-LSTM Emotion Detection + Pain Detection Pipeline

Shows how to use the complete system with a webcam feed.
Displays real-time emotion, heart rate, pain score, and alerts.
"""

import cv2
import numpy as np
import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(name)s] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from modules.integrated_monitoring import create_monitoring_system
except ImportError as e:
    logger.error(f"Failed to import monitoring system: {e}")
    logger.error("Make sure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)


class WebcamDemo:
    """Demo application using webcam feed"""
    
    def __init__(self, use_gpu=False):
        self.monitor = create_monitoring_system(use_gpu=use_gpu)
        self.cap = None
        self.face_cascade = None
        self.running = False
        
        self._initialize_camera()
        self._initialize_face_detector()
    
    def _initialize_camera(self):
        """Initialize webcam"""
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            logger.error("Failed to open webcam")
            sys.exit(1)
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        logger.info("Webcam initialized")
    
    def _initialize_face_detector(self):
        """Initialize face detector"""
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            logger.error("Failed to load face cascade classifier")
            sys.exit(1)
        
        logger.info("Face detector initialized")
    
    def run(self):
        """Run demo"""
        self.running = True
        logger.info("Starting demo. Press 'q' to quit.")
        
        frame_count = 0
        
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame")
                break
            
            frame_count += 1
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.05,
                minNeighbors=8,
                minSize=(60, 60),
                maxSize=(300, 300)
            )
            
            # Display frame info
            info_text = f"Frame: {frame_count}"
            cv2.putText(frame, info_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            if len(faces) > 0:
                face = faces[0]  # Use first detected face
                x, y, w, h = face
                
                # Process through monitoring system
                result = self.monitor.process_frame(
                    frame=frame,
                    face_bbox=(x, y, w, h),
                    frame_is_bgr=True
                )
                
                # Draw face box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Display results on frame
                self._display_results(frame, result, x, y, w, h)
            else:
                cv2.putText(frame, "No face detected", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Show frame
            cv2.imshow('CNN-LSTM Pain Detection System', frame)
            
            # Handle key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                self.running = False
            elif key == ord('r'):
                logger.info("Resetting system...")
                self.monitor.reset()
        
        self.cleanup()
    
    def _display_results(self, frame, result, x, y, w, h):
        """Display monitoring results on frame"""
        
        h_frame = frame.shape[0]
        y_offset = 70
        line_height = 25
        
        # Emotion
        if result['emotion']:
            emotion_text = f"Emotion: {result['emotion']['label']} ({result['emotion']['score']:.2f})"
            emotion_color = self._get_emotion_color(result['emotion']['label'])
            cv2.putText(frame, emotion_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, emotion_color, 2)
        
        y_offset += line_height
        
        # Heart Rate
        if result['heart_rate']:
            hr = result['heart_rate']['bpm']
            hr_conf = result['heart_rate']['confidence']
            hr_text = f"Heart Rate: {int(hr)} bpm ({hr_conf:.2f} conf)"
            hr_color = self._get_hr_color(hr)
            cv2.putText(frame, hr_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, hr_color, 2)
        
        y_offset += line_height
        
        # Pain Score
        if result['pain_score'] is not None:
            pain = result['pain_score']
            pain_text = f"Pain Score: {pain:.3f}"
            pain_color = self._get_pain_color(pain)
            cv2.putText(frame, pain_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, pain_color, 2)
        
        y_offset += line_height
        
        # Alert
        if result['alert'] and result['alert'].get('alert_triggered'):
            alert_type = result['alert'].get('alert_type', 'unknown')
            severity = result['alert'].get('severity', 'low')
            alert_text = f"⚠️  ALERT: {alert_type} ({severity})"
            cv2.putText(frame, alert_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        y_offset += line_height
        
        # Trend
        if result['trend']:
            trend = result['trend']['trend']
            trend_text = f"Trend: {trend}"
            cv2.putText(frame, trend_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        y_offset += line_height
        
        # Status
        status_text = f"Status: {result.get('status', 'unknown')}"
        cv2.putText(frame, status_text, (10, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
        
        # Display detailed info on right side
        self._display_component_details(frame, result)
    
    def _display_component_details(self, frame, result):
        """Display detailed component information"""
        
        x_offset = frame.shape[1] - 250
        y_offset = 70
        line_height = 20
        
        cv2.putText(frame, "=== Details ===", (x_offset, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_offset += line_height
        
        # Emotion probabilities
        if result['emotion'] and result['emotion'].get('probabilities'):
            probs = result['emotion']['probabilities']
            for emotion, prob in probs.items():
                text = f"{emotion}: {prob:.2f}"
                cv2.putText(frame, text, (x_offset, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                y_offset += line_height
        
        y_offset += 5
        
        # Component scores
        if result['components']:
            cv2.putText(frame, "Components:", (x_offset, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += line_height
            
            comp = result['components']
            text = f"Emotion: {comp.get('emotion', 0):.2f}"
            cv2.putText(frame, text, (x_offset, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            y_offset += line_height
            
            text = f"HR: {comp.get('heart_rate', 0):.2f}"
            cv2.putText(frame, text, (x_offset, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
    
    @staticmethod
    def _get_emotion_color(emotion):
        """Get color based on emotion"""
        colors = {
            'neutral': (200, 200, 200),  # Gray
            'stress': (0, 255, 255),     # Yellow
            'pain': (0, 0, 255)          # Red
        }
        return colors.get(emotion, (255, 255, 255))
    
    @staticmethod
    def _get_hr_color(hr):
        """Get color based on heart rate"""
        if 60 <= hr <= 100:
            return (0, 255, 0)  # Green (normal)
        elif 40 <= hr < 60 or 100 < hr <= 120:
            return (0, 165, 255)  # Orange (elevated/low)
        else:
            return (0, 0, 255)  # Red (abnormal)
    
    @staticmethod
    def _get_pain_color(pain_score):
        """Get color based on pain score"""
        if pain_score < 0.4:
            return (0, 255, 0)  # Green
        elif pain_score < 0.6:
            return (0, 165, 255)  # Orange
        elif pain_score < 0.8:
            return (0, 0, 255)  # Red
        else:
            return (0, 0, 139)  # Dark red
    
    def cleanup(self):
        """Clean up resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        logger.info("Demo ended")


def main():
    """Main entry point"""
    
    logger.info("=" * 60)
    logger.info("CNN-LSTM Emotion Detection + Pain Detection Demo")
    logger.info("=" * 60)
    logger.info("")
    logger.info("Instructions:")
    logger.info("- Position your face in front of the webcam")
    logger.info("- Wait several seconds for emotion and HR to stabilize")
    logger.info("- Pain score combines emotion and heart rate")
    logger.info("- Alerts appear when pain score exceeds threshold (0.6)")
    logger.info("")
    logger.info("Controls:")
    logger.info("- 'q': Quit")
    logger.info("- 'r': Reset system state")
    logger.info("")
    logger.info("Starting webcam feed...")
    logger.info("")
    
    try:
        demo = WebcamDemo(use_gpu=False)
        demo.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
