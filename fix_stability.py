#!/usr/bin/env python3
"""
Fix system stability: noise reduction + emotion smoothing + confidence thresholds
This script patches three modules with production-ready improvements.
"""

import os

BASE_DIR = "/Users/giteshkukreja/Downloads/healthcare_monitor_fixed 4"

# ============================================================================
# FIX 1: ENHANCED RPG PIPELINE WITH AGGRESSIVE NOISE FILTERING
# ============================================================================

RPG_FIXES = '''"""
Enhanced Stabilized rPPG Pipeline with AGGRESSIVE NOISE REDUCTION
- Green channel extraction with bilateral+median filters
- Strict confidence validation  
- Outlier rejection with 3-sigma clipping
- Outputs stable heart rate with high confidence
"""

import numpy as np
import cv2
from collections import deque
from scipy import signal
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class GreenChannelExtractor:
    """Extract green channel signal from facial ROI with AGGRESSIVE NOISE REDUCTION"""
    
    def __init__(self, roi_buffer_size=300):
        self.roi_buffer = deque(maxlen=roi_buffer_size)
        self.roi_buffer_size = roi_buffer_size
        self.last_valid_green = 128.0
        self.valid_count = 0
    
    def extract_green_signal(self, face_frame: np.ndarray, roi_mask: Optional[np.ndarray] = None) -> float:
        """Extract green signal with triple-layer noise filtering"""
        if face_frame is None or len(face_frame.shape) != 3 or face_frame.shape[2] < 2:
            return self.last_valid_green
        
        try:
            # Extract green channel (BGR format from cv2)
            green_ch = face_frame[:, :, 1].astype(np.uint8)
            
            # LAYER 1: Bilateral filter (edge-preserving noise reduction)
            green_bf = cv2.bilateralFilter(green_ch, 9, 75, 75)
            
            # LAYER 2: Morphological closing (fill small holes)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            green_mf = cv2.morphologyEx(green_bf, cv2.MORPH_CLOSE, kernel)
            
            # LAYER 3: Median filter (spike removal)
            green_clean = cv2.medianBlur(green_mf, 5)
            
            # Extract signal from ROI or entire face
            if roi_mask is not None and roi_mask.shape == green_clean.shape:
                mask_pix = green_clean[roi_mask > 0]
                green_sig = np.mean(mask_pix) if len(mask_pix) > 100 else np.mean(green_clean)
            else:
                # Center-weighted average for entire face
                h, w = green_clean.shape
                yy, xx = np.ogrid[:h, :w]
                weight = np.exp(-((yy - h/2)**2 + (xx - w/2)**2) / (2 * (max(h, w)/3)**2))
                green_sig = np.average(green_clean, weights=weight)
            
            # SANITY CHECKS: strict bounds + variance detection
            if np.isnan(green_sig) or green_sig < 20 or green_sig > 240:
                return self.last_valid_green
            
            # Check for frozen/bad signal
            sig_std = np.std(green_clean[green_clean > 0])
            if sig_std < 3:
                return self.last_valid_green
            
            self.valid_count = min(3, self.valid_count + 1)
            self.last_valid_green = green_sig
            return float(green_sig)
        except Exception as e:
            logger.warning(f"Green extraction error: {e}")
            return self.last_valid_green
    
    def add_sample(self, green_value: float):
        self.roi_buffer.append(green_value)
    
    def get_buffer(self) -> np.ndarray:
        return np.array(self.roi_buffer)
    
    def is_buffer_full(self) -> bool:
        return len(self.roi_buffer) >= self.roi_buffer_size
    
    def reset(self):
        self.roi_buffer.clear()


class BandpassFilter:
    """Bandpass filter (0.4-4 Hz) with higher order for steeper rolloff"""
    
    def __init__(self, fps=30, lowcut=0.4, highcut=3.5, order=8):
        self.fps = fps
        nyquist = fps / 2
        low = np.clip(lowcut / nyquist, 0.001, 0.999)
        high = np.clip(highcut / nyquist, 0.001, 0.999)
        high = max(high, low + 0.001)
        
        try:
            self.b, self.a = signal.butter(order, [low, high], btype='band')
        except:
            self.b, self.a = None, None
    
    def apply(self, signal_data: np.ndarray) -> np.ndarray:
        if len(signal_data) < 20 or self.b is None:
            return signal_data
        try:
            return signal.filtfilt(self.b, self.a, signal_data)
        except:
            return signal_data


class FFTHeartRateExtractor:
    """Extract HR with STRICT confidence requirements"""
    
    def __init__(self, fps=30, min_bpm=40, max_bpm=180):
        self.fps = fps
        self.min_bpm = min_bpm
        self.max_bpm = max_bpm
    
    def extract_heart_rate(self, signal_data: np.ndarray) -> Tuple[float, float]:
        if len(signal_data) < 100:
            return 0.0, 0.0
        
        try:
            # Preprocess
            sig = signal_data - np.mean(signal_data)
            sig = signal.detrend(sig, type='linear')
            sig_std = np.std(sig)
            if sig_std < 1e-6:
                return 0.0, 0.0
            sig = sig / sig_std
            
            # Window & FFT
            win = signal.windows.hann(len(sig))
            fft_result = np.fft.fft(sig * win, n=len(sig)*2)
            freq = np.fft.fftfreq(len(sig)*2, 1.0/self.fps)
            mag = np.abs(fft_result)
            
            # Valid HR range
            min_hz = self.min_bpm / 60.0
            max_hz = self.max_bpm / 60.0
            valid_idx = np.where((freq >= min_hz) & (freq <= max_hz))[0]
            
            if len(valid_idx) == 0:
                return 0.0, 0.0
            
            # Find peak
            peak_idx = valid_idx[np.argmax(mag[valid_idx])]
            hr_bpm = freq[peak_idx] * 60.0
            peak_mag = mag[peak_idx]
            mean_mag = np.mean(mag[valid_idx])
            
            # STRICT CONFIDENCE: require sharp, prominent peak
            confidence = min(1.0, (peak_mag / (mean_mag + 1e-6)) ** 1.5)
            
            if confidence < 0.6:
                return 0.0, 0.0
            
            # Sanity check
            if hr_bpm < self.min_bpm or hr_bpm > self.max_bpm:
                return 0.0, 0.0
            
            return float(hr_bpm), float(confidence)
        except:
            return 0.0, 0.0


class MovingAverageSmoothing:
    """Aggressive moving average (75 frames = 2.5 sec @ 30fps)"""
    
    def __init__(self, window_size=75):
        self.window_size = window_size
        self.buffer = deque(maxlen=window_size)
    
    def smooth(self, value: float) -> float:
        if value <= 0:
            return np.mean(self.buffer) if self.buffer else 0.0
        self.buffer.append(value)
        return np.mean(self.buffer) if self.buffer else value
    
    def reset(self):
        self.buffer.clear()


class StabilizedRPPGPipeline:
    """Production-ready rPPG with 3-sigma outlier rejection"""
    
    def __init__(self, fps=30, buffer_size=300, smooth_window=75):
        self.fps = fps
        self.green_extractor = GreenChannelExtractor(roi_buffer_size=buffer_size)
        self.bandpass_filter = BandpassFilter(fps=fps, lowcut=0.4, highcut=3.5, order=8)
        self.fft_extractor = FFTHeartRateExtractor(fps=fps)
        self.moving_avg = MovingAverageSmoothing(window_size=smooth_window)
        
        self.last_valid_hr = 0.0
        self.hr_history = deque(maxlen=30)
        self.consecutive_valid = 0
        self.outlier_threshold = 3  # 3-sigma
    
    def process_frame(self, face_frame: np.ndarray, roi_mask: Optional[np.ndarray] = None) -> Dict:
        result = {
            'heart_rate': self.last_valid_hr,
            'confidence': 0.0,
            'status': 'invalid'
        }
        
        # Extract green signal
        green_val = self.green_extractor.extract_green_signal(face_frame, roi_mask)
        self.green_extractor.add_sample(green_val)
        
        if not self.green_extractor.is_buffer_full():
            result['status'] = 'buffering'
            return result
        
        try:
            # Get filtered signal
            buffer = self.green_extractor.get_buffer()
            filtered = self.bandpass_filter.apply(buffer)
            
            # Extract HR
            hr, conf = self.fft_extractor.extract_heart_rate(filtered)
            
            if hr > 0 and conf > 0.5:
                # Outlier rejection
                if self.hr_history:
                    hist_mean = np.mean(self.hr_history)
                    hist_std = max(5, np.std(self.hr_history))
                    if abs(hr - hist_mean) > self.outlier_threshold * hist_std:
                        result['status'] = 'outlier'
                        result['heart_rate'] = self.last_valid_hr
                        return result
                
                self.hr_history.append(hr)
                self.consecutive_valid += 1
                
                if self.consecutive_valid >= 2:
                    smoothed_hr = self.moving_avg.smooth(hr)
                    self.last_valid_hr = smoothed_hr
                    result['heart_rate'] = smoothed_hr
                    result['confidence'] = conf
                    result['status'] = 'valid'
            else:
                self.consecutive_valid = 0
                result['status'] = 'low_confidence'
        
        except Exception as e:
            logger.warning(f"Process frame error: {e}")
            result['status'] = 'error'
        
        return result
    
    def reset_state(self):
        self.green_extractor.reset()
        self.hr_history.clear()
        self.moving_avg.reset()
        self.last_valid_hr = 0.0
        self.consecutive_valid = 0
'''

print("1/3: Fixing rPPG pipeline...")
with open(f"{BASE_DIR}/modules/rpg_pipeline.py", 'w') as f:
    f.write(RPG_FIXES)
print("   ✓ rPPG pipeline fixed")

