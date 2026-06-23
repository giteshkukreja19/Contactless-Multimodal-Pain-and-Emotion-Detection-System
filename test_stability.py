#!/usr/bin/env python3
"""
Test stability improvements in all modules
"""

import numpy as np
import sys

def test_rpg_noise_filtering():
    '''Test if rPPG filters noise effectively'''
    print("\n[TEST] rPPG Noise Filtering...")
    
    try:
        from modules.rpg_pipeline import GreenChannelExtractor, BandpassFilter
        
        # Create noisy signal
        t = np.linspace(0, 10, 300)
        clean_signal = 10 * np.sin(1.5 * t)  # 45 bpm
        noise = np.random.normal(0, 2, len(t))
        noisy_signal = clean_signal + noise
        
        # Filter it
        bpf = BandpassFilter(fps=30, order=8)
        filtered = bpf.apply(noisy_signal)
        
        # Check if noise is reduced
        input_std = np.std(noisy_signal - clean_signal)
        output_std = np.std(filtered - clean_signal)
        snr_improvement = input_std / (output_std + 1e-6)
        
        print(f"   Input SNR: {input_std:.3f}")
        print(f"   Output SNR: {output_std:.3f}")
        print(f"   Improvement: {snr_improvement:.1f}x")
        
        assert snr_improvement > 1.5, "Noise reduction insufficient"
        print("   ✓ PASS: Noise reduction working")
        return True
    except Exception as e:
        print(f"   ✗ FAIL: {e}")
        return False


def test_emotion_smoothing():
    '''Test if emotion predictions are temporally smooth'''
    print("\n[TEST] Emotion Temporal Smoothing...")
    
    try:
        from modules.cnn_lstm_emotion import ProbabilitySmoother
        
        # Simulate noisy predictions
        smoother = ProbabilitySmoother(alpha=0.4)
        
        # Create jumping predictions: 0.8, 0.2, 0.8, 0.2...
        predictions = np.array([
            [0.8, 0.1, 0.1],
            [0.2, 0.7, 0.1],
            [0.8, 0.1, 0.1],
            [0.2, 0.7, 0.1],
        ])
        
        smoothed = []
        for pred in predictions:
            smoothed.append(smoother.smooth(pred))
        
        # Check smoothing (adjacent frames should be closer)
        jump = abs(predictions[0, 0] - predictions[1, 0])
        smooth_jump = abs(smoothed[0][0] - smoothed[1][0])
        smoothing_factor = jump / (smooth_jump + 1e-6)
        
        print(f"   Original jump: {jump:.3f}")
        print(f"   Smoothed jump: {smooth_jump:.3f}")
        print(f"   Smoothing factor: {smoothing_factor:.1f}x")
        
        assert smoothing_factor > 1.5, "Smoothing insufficient"
        print("   ✓ PASS: Emotion smoothing working")
        return True
    except Exception as e:
        print(f"   ✗ FAIL: {e}")
        return False


def test_pain_thresholds():
    '''Test if pain detection has strict thresholds'''
    print("\n[TEST] Pain Detection Thresholds...")
    
    try:
        from modules.pain_fusion import ThresholdAlertSystem
        
        alert_system = ThresholdAlertSystem(pain_threshold=0.65)
        
        # Test 1: Low confidence shouldn't trigger
        result1 = alert_system.check_alert(0.8, confidence=0.4)
        assert not result1['alert_triggered'], "Low confidence alert triggered!"
        print("   ✓ Low confidence check passed")
        
        # Test 2: High confidence + high pain needs consecutive frames
        for i in range(2):
            result = alert_system.check_alert(0.8, confidence=0.9)
        assert not result['alert_triggered'], "Alert shouldn't trigger after 2 frames"
        print("   ✓ Consecutive frame requirement passed")
        
        # Test 3: Third high pain frame triggers
        result3 = alert_system.check_alert(0.8, confidence=0.9)
        assert result3['alert_triggered'], "Alert should trigger after 3 frames"
        print("   ✓ Alert triggered correctly")
        print("   ✓ PASS: Pain thresholds working")
        return True
    except Exception as e:
        print(f"   ✗ FAIL: {e}")
        return False


if __name__ == '__main__':
    print("\n" + "="*50)
    print("STABILITY IMPROVEMENTS TEST SUITE")
    print("="*50)
    
    results = []
    results.append(("rPPG Noise Filtering", test_rpg_noise_filtering()))
    results.append(("Emotion Smoothing", test_emotion_smoothing()))
    results.append(("Pain Thresholds", test_pain_thresholds()))
    
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n✓ All stability tests passed!")
        sys.exit(0)
    else:
        print(f"\n✗ {total - passed} test(s) failed")
        sys.exit(1)
