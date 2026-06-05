"""
Signal Processing: Smoothing, Filtering, and Alert Debouncing
Ensures stable output and prevents alert spam
"""

from collections import deque
from typing import List, Optional, Dict
import numpy as np
import logging

logger = logging.getLogger(__name__)


class SignalSmoother:
    """
    Smooths time-series data using multiple techniques:
    - Exponential Moving Average (EMA)
    - Rolling average
    - Median filter
    """
    
    def __init__(self, window_size: int = 7, alpha: float = 0.15):
        """
        Args:
            window_size: Size of rolling window
            alpha: EMA smoothing factor (0-1; lower = smoother)
        """
        self.window_size = window_size
        self.alpha = alpha
        self.buffer = deque(maxlen=window_size)
        self.ema_value = None
        self.last_valid = None
    
    def smooth(self, value: Optional[float]) -> float:
        """
        Apply smoothing to incoming value
        """
        if value is None or (isinstance(value, float) and np.isnan(value)):
            # Return last valid value if NaN
            return self.last_valid if self.last_valid is not None else 0.0
        
        # Add to buffer
        self.buffer.append(float(value))
        
        # Median of buffer
        if len(self.buffer) > 0:
            median_val = float(np.median(list(self.buffer)))
        else:
            median_val = value
        
        # EMA
        if self.ema_value is None:
            self.ema_value = median_val
        else:
            self.ema_value = self.alpha * median_val + (1 - self.alpha) * self.ema_value
        
        self.last_valid = self.ema_value
        return float(self.ema_value)
    
    def reset(self):
        """Reset smoother state"""
        self.buffer.clear()
        self.ema_value = None
        self.last_valid = None


class AlertDebouncer:
    """
    Prevents alert spam by requiring condition to persist
    for N consecutive frames before triggering alert
    """
    
    def __init__(self, threshold_frames: int = 5, cooldown_seconds: int = 30, fps: int = 1):
        """
        Args:
            threshold_frames: Frames above threshold before alert
            cooldown_seconds: Prevent same alert for this duration
            fps: Frame rate for cooldown calculation
        """
        self.threshold_frames = threshold_frames
        self.cooldown_frames = cooldown_seconds * fps
        self.fps = fps
        
        self.active_alerts = {}  # alert_type -> (frame_count, last_triggered_at)
    
    def should_trigger_alert(self, alert_type: str, condition: bool, 
                            current_frame: int) -> bool:
        """
        Determine if alert should trigger
        
        Args:
            alert_type: Name of alert (e.g., 'high_heartrate')
            condition: Boolean indicating if condition is met
            current_frame: Current frame number
        
        Returns:
            True if alert should be triggered
        """
        if alert_type not in self.active_alerts:
            self.active_alerts[alert_type] = {'frame_count': 0, 'triggered_at': -999999}
        
        state = self.active_alerts[alert_type]
        
        if condition:
            # Increment frame counter
            state['frame_count'] += 1
        else:
            # Reset counter if condition no longer met
            state['frame_count'] = 0
        
        # Check if threshold met AND cooldown expired
        threshold_met = state['frame_count'] >= self.threshold_frames
        cooldown_expired = (current_frame - state['triggered_at']) >= self.cooldown_frames
        
        should_alert = threshold_met and cooldown_expired
        
        if should_alert:
            state['triggered_at'] = current_frame
        
        return should_alert
    
    def reset(self):
        """Reset all alert states"""
        self.active_alerts.clear()


class MultimodalFusion:
    """
    Fuses multiple signals into unified output
    """
    
    def __init__(self):
        self.emotion_smoother = SignalSmoother(window_size=5, alpha=0.2)
        self.heart_rate_smoother = SignalSmoother(window_size=7, alpha=0.15)
        self.pain_score_smoother = SignalSmoother(window_size=3, alpha=0.25)
        self.alert_debouncer = AlertDebouncer(threshold_frames=5)
        self.frame_count = 0
    
    def fuse(self, emotion_score: float, hr: int, 
             pain_score: int) -> Dict:
        """
        Fuse multiple signals with smoothing
        
        Returns:
            Dictionary with smoothed values and alert status
        """
        self.frame_count += 1
        
        # Smooth individual signals
        smooth_emotion = self.emotion_smoother.smooth(emotion_score)
        smooth_hr = int(round(self.heart_rate_smoother.smooth(float(hr))))
        smooth_pain = int(round(self.pain_score_smoother.smooth(float(pain_score))))
        
        # Check alert conditions
        high_pain_alert = self.alert_debouncer.should_trigger_alert(
            'high_pain', smooth_pain >= 70, self.frame_count
        )
        
        high_hr_alert = self.alert_debouncer.should_trigger_alert(
            'high_hr', smooth_hr > 120, self.frame_count
        )
        
        low_hr_alert = self.alert_debouncer.should_trigger_alert(
            'low_hr', smooth_hr < 50 and smooth_hr > 0, self.frame_count
        )
        
        return {
            'smooth_emotion': smooth_emotion,
            'smooth_hr': smooth_hr,
            'smooth_pain': smooth_pain,
            'alerts': {
                'high_pain': high_pain_alert,
                'high_hr': high_hr_alert,
                'low_hr': low_hr_alert
            }
        }
    
    def reset(self):
        """Reset all smoothers and debouncers"""
        self.emotion_smoother.reset()
        self.heart_rate_smoother.reset()
        self.pain_score_smoother.reset()
        self.alert_debouncer.reset()
        self.frame_count = 0
