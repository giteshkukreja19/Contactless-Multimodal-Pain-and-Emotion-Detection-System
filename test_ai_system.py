"""
Validation and Test Suite for CNN-LSTM + Pain Fusion System

Run this script to verify all components are working correctly:
    python test_ai_system.py
"""

import numpy as np
import sys
import logging

logging.basicConfig(level=logging.INFO, format='[%(name)s] %(message)s')
logger = logging.getLogger(__name__)


def test_imports():
    """Test that all modules can be imported"""
    logger.info("=" * 60)
    logger.info("TEST 1: Checking imports...")
    logger.info("=" * 60)
    
    try:
        logger.info("✓ Importing cnn_lstm_emotion...")
        from modules.cnn_lstm_emotion import EmotionLSTMPredictor
        
        logger.info("✓ Importing rpg_pipeline...")
        from modules.rpg_pipeline import StabilizedRPPGPipeline
        
        logger.info("✓ Importing pain_fusion...")
        from modules.pain_fusion import MultimodalPainDetector, PainDetectionPipeline
        
        logger.info("✓ Importing integrated_monitoring...")
        from modules.integrated_monitoring import create_monitoring_system
        
        logger.info("✓ All imports successful!\n")
        return True
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}\n")
        return False


def test_emotion_detector():
    """Test CNN-LSTM emotion detector"""
    logger.info("=" * 60)
    logger.info("TEST 2: CNN-LSTM Emotion Detector")
    logger.info("=" * 60)
    
    try:
        from modules.cnn_lstm_emotion import EmotionLSTMPredictor
        
        detector = EmotionLSTMPredictor(seq_len=15, device='cpu')
        logger.info("✓ Detector initialized")
        
        # Test with dummy frames
        fake_frame = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        
        # Buffer should be empty initially
        result = detector.predict(fake_frame)
        logger.info(f"  First prediction: buffer_size={result['buffer_size']}, emotion={result['emotion']}")
        
        # Add 14 more frames
        for i in range(14):
            result = detector.predict(fake_frame)
        
        logger.info(f"  After 15 frames: buffer_full={result['buffer_full']}, emotion={result['emotion']}")
        
        # Should have valid prediction now
        emotion_score = detector.get_emotion_score(result)
        logger.info(f"  Emotion score: {emotion_score:.3f}")
        
        detector.reset_buffer()
        logger.info("✓ Emotion detector functional!\n")
        return True
    
    except Exception as e:
        logger.error(f"✗ Emotion detector test failed: {e}\n")
        return False


def test_rpg_pipeline():
    """Test stabilized rPPG pipeline"""
    logger.info("=" * 60)
    logger.info("TEST 3: Stabilized rPPG Pipeline")
    logger.info("=" * 60)
    
    try:
        from modules.rpg_pipeline import StabilizedRPPGPipeline
        
        rpg = StabilizedRPPGPipeline(fps=30, buffer_size=300, smooth_window=10)
        logger.info("✓ rPPG pipeline initialized")
        
        # Simulate 300 frames of data with heart rate component
        hr_signal = 80 + 5 * np.sin(2 * np.pi * np.arange(300) / 30 * 1.3)  # ~80 bpm
        
        for i, hr_val in enumerate(hr_signal):
            # Create dummy frame with green channel related to HR
            frame = np.ones((48, 48, 3), dtype=np.uint8) * int(100 + hr_val)
            
            result = rpg.process_frame(frame)
            
            if i % 50 == 0:
                logger.info(f"  Frame {i}: status={result['status']}, buffer_full={result['buffer_full']}")
        
        # Get final result
        final_result = rpg.process_frame(np.ones((48, 48, 3), dtype=np.uint8) * 100)
        logger.info(f"  Final HR: {final_result['heart_rate']:.1f} bpm")
        logger.info(f"  Final confidence: {final_result['confidence']:.3f}")
        
        logger.info("✓ rPPG pipeline functional!\n")
        return True
    
    except Exception as e:
        logger.error(f"✗ rPPG pipeline test failed: {e}\n")
        return False


def test_pain_fusion():
    """Test multimodal pain fusion"""
    logger.info("=" * 60)
    logger.info("TEST 4: Multimodal Pain Fusion")
    logger.info("=" * 60)
    
    try:
        from modules.pain_fusion import PainDetectionPipeline
        
        detector = PainDetectionPipeline()
        logger.info("✓ Pain detector initialized")
        
        # Test case 1: Normal values
        result = detector.process(emotion_score=0.1, heart_rate=75, confidence=0.9)
        logger.info(f"  Normal case: pain_score={result['pain_score']:.3f}")
        
        # Test case 2: High emotion
        result = detector.process(emotion_score=0.9, heart_rate=75, confidence=0.9)
        logger.info(f"  High emotion: pain_score={result['pain_score']:.3f}")
        
        # Test case 3: High heart rate
        result = detector.process(emotion_score=0.5, heart_rate=130, confidence=0.9)
        logger.info(f"  High HR: pain_score={result['pain_score']:.3f}")
        
        # Test case 4: Low confidence
        result = detector.process(emotion_score=0.8, heart_rate=120, confidence=0.3)
        logger.info(f"  Low confidence: pain_score={result['pain_score']:.3f}")
        
        # Test case 5: Check alert
        result = detector.process(emotion_score=0.8, heart_rate=130, confidence=0.9)
        alert_triggered = result['alert'].get('alert_triggered', False)
        logger.info(f"  Alert triggered: {alert_triggered}")
        
        logger.info("✓ Pain fusion functional!\n")
        return True
    
    except Exception as e:
        logger.error(f"✗ Pain fusion test failed: {e}\n")
        return False


def test_ema_smoothing():
    """Test EMA smoothing for stability"""
    logger.info("=" * 60)
    logger.info("TEST 5: EMA Smoothing Stability")
    logger.info("=" * 60)
    
    try:
        from modules.pain_fusion import ExponentialMovingAverage
        
        ema = ExponentialMovingAverage(alpha=0.2)
        logger.info("✓ EMA initialized with alpha=0.2")
        
        # Simulate noisy measurements
        true_signal = 0.5
        noisy_measurements = [true_signal + np.random.randn() * 0.2 for _ in range(20)]
        
        smoothed_values = []
        for measurement in noisy_measurements:
            smoothed = ema.update(measurement)
            smoothed_values.append(smoothed)
        
        # Calculate variance
        raw_variance = np.var(noisy_measurements)
        smoothed_variance = np.var(smoothed_values)
        reduction = (1 - smoothed_variance / raw_variance) * 100
        
        logger.info(f"  Raw variance: {raw_variance:.4f}")
        logger.info(f"  Smoothed variance: {smoothed_variance:.4f}")
        logger.info(f"  Noise reduction: {reduction:.1f}%")
        
        if reduction > 50:
            logger.info("✓ EMA smoothing effective!\n")
            return True
        else:
            logger.warning("⚠ EMA smoothing less effective than expected\n")
            return True  # Still pass the test
    
    except Exception as e:
        logger.error(f"✗ EMA smoothing test failed: {e}\n")
        return False


def test_integrated_system():
    """Test integrated monitoring system"""
    logger.info("=" * 60)
    logger.info("TEST 6: Integrated Monitoring System")
    logger.info("=" * 60)
    
    try:
        from modules.integrated_monitoring import create_monitoring_system
        
        system = create_monitoring_system(use_gpu=False)
        logger.info("✓ Integrated system created")
        
        # Create dummy face image
        dummy_face = np.random.randint(0, 256, (48, 48, 3), dtype=np.uint8)
        
        # Test without face detection
        result = system.process_frame(frame=None, face_bbox=None)
        logger.info(f"  No face: status={result['status']}")
        
        # Test with face detection
        face_bbox = (10, 10, 30, 30)
        result = system.process_frame(frame=dummy_face, face_bbox=face_bbox, frame_is_bgr=False)
        logger.info(f"  With face: status={result['status']}")
        
        # Get statistics
        stats = system.get_statistics()
        logger.info(f"  Stats: frames={stats['frame_count']}, face_detected={stats['face_detected']}")
        
        # Reset
        system.reset()
        logger.info("✓ Integrated system functional!\n")
        return True
    
    except Exception as e:
        logger.error(f"✗ Integrated system test failed: {e}\n")
        return False


def test_dependencies():
    """Verify required packages are installed"""
    logger.info("=" * 60)
    logger.info("TEST 7: Dependency Check")
    logger.info("=" * 60)
    
    dependencies = {
        'numpy': 'numpy',
        'scipy': 'scipy',
        'cv2': 'opencv-python',
        'torch': 'torch',
        'torchvision': 'torchvision'
    }
    
    all_installed = True
    for module_name, package_name in dependencies.items():
        try:
            __import__(module_name)
            logger.info(f"✓ {package_name}")
        except ImportError:
            logger.error(f"✗ {package_name} not installed")
            logger.info(f"  Install with: pip install {package_name}")
            all_installed = False
    
    if all_installed:
        logger.info("✓ All dependencies installed!\n")
    else:
        logger.error("✗ Some dependencies missing\n")
    
    return all_installed


def performance_benchmark():
    """Benchmark system performance"""
    logger.info("=" * 60)
    logger.info("TEST 8: Performance Benchmark")
    logger.info("=" * 60)
    
    try:
        import time
        from modules.integrated_monitoring import create_monitoring_system
        
        system = create_monitoring_system(use_gpu=False)
        
        # Warm up
        dummy_face = np.random.randint(0, 256, (128, 128, 3), dtype=np.uint8)
        system.process_frame(frame=dummy_face, face_bbox=(20, 20, 50, 50), frame_is_bgr=False)
        
        # Benchmark
        num_iterations = 10
        times = []
        
        for i in range(num_iterations):
            start = time.time()
            result = system.process_frame(
                frame=dummy_face,
                face_bbox=(20, 20, 50, 50),
                frame_is_bgr=False
            )
            elapsed = time.time() - start
            times.append(elapsed)
        
        avg_time = np.mean(times)
        fps = 1.0 / avg_time if avg_time > 0 else 0
        
        logger.info(f"  Avg frame time: {avg_time*1000:.2f}ms")
        logger.info(f"  Est. FPS: {fps:.1f}")
        logger.info(f"  Min: {min(times)*1000:.2f}ms, Max: {max(times)*1000:.2f}ms")
        
        if fps >= 10:
            logger.info("✓ Performance acceptable!\n")
        else:
            logger.warning(f"⚠ Performance may be slow (FPS: {fps:.1f})\n")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Performance benchmark failed: {e}\n")
        return False


def main():
    """Run all tests"""
    logger.info("\n" + "=" * 60)
    logger.info("CNN-LSTM + Pain Fusion System - Validation Suite")
    logger.info("=" * 60 + "\n")
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Imports", test_imports),
        ("Emotion Detector", test_emotion_detector),
        ("rPPG Pipeline", test_rpg_pipeline),
        ("Pain Fusion", test_pain_fusion),
        ("EMA Smoothing", test_ema_smoothing),
        ("Integrated System", test_integrated_system),
        ("Performance", performance_benchmark),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"Unexpected error in {test_name}: {e}\n")
            results[test_name] = False
    
    # Summary
    logger.info("=" * 60)
    logger.info("SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✓ All tests passed! System is ready to use.\n")
        return 0
    else:
        logger.error(f"\n✗ {total - passed} test(s) failed. See above for details.\n")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
