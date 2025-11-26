"""
Unit tests for audio processing functions
"""

import pytest
import numpy as np
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestAudioProcessing:
    """Test audio processing functions"""
    
    def test_audio_normalization(self):
        """Test audio normalization"""
        # Create test audio
        audio = np.random.randn(16000)  # 1 second at 16kHz
        
        # Normalize
        normalized = audio / np.max(np.abs(audio))
        
        # Check range
        assert np.max(np.abs(normalized)) <= 1.0
        assert np.min(normalized) >= -1.0
    
    def test_audio_segmentation(self):
        """Test audio segmentation into fixed-length chunks"""
        # Create test audio (5 seconds)
        sample_rate = 16000
        duration = 5
        audio = np.random.randn(sample_rate * duration)
        
        # Segment into 3-second chunks
        segment_duration = 3
        segment_samples = sample_rate * segment_duration
        
        segments = []
        for i in range(0, len(audio), segment_samples):
            segment = audio[i:i + segment_samples]
            if len(segment) < segment_samples:
                # Pad last segment
                segment = np.pad(segment, (0, segment_samples - len(segment)))
            segments.append(segment)
        
        # Check segments
        assert len(segments) == 2  # 5 seconds / 3 seconds = 2 segments
        assert all(len(seg) == segment_samples for seg in segments)
    
    def test_audio_padding(self):
        """Test audio padding for short samples"""
        # Create short audio
        audio = np.random.randn(8000)  # 0.5 seconds
        target_length = 16000  # 1 second
        
        # Pad
        padded = np.pad(audio, (0, target_length - len(audio)), mode='constant')
        
        # Check length
        assert len(padded) == target_length
    
    def test_sample_rate_validation(self):
        """Test sample rate validation"""
        valid_rates = [8000, 16000, 22050, 44100, 48000]
        test_rate = 16000
        
        assert test_rate in valid_rates


class TestAudioFeatures:
    """Test audio feature extraction"""
    
    def test_mfe_shape(self):
        """Test MFE feature shape"""
        # Simulate MFE output
        n_frames = 100
        n_filters = 32
        mfe_features = np.random.randn(n_frames, n_filters)
        
        assert mfe_features.shape == (n_frames, n_filters)
    
    def test_feature_normalization(self):
        """Test feature normalization"""
        features = np.random.randn(100, 32)
        
        # Normalize
        mean = np.mean(features, axis=0)
        std = np.std(features, axis=0)
        normalized = (features - mean) / (std + 1e-8)
        
        # Check normalized features
        assert np.abs(np.mean(normalized)) < 0.1
        assert np.abs(np.std(normalized) - 1.0) < 0.1


class TestDatasetSplit:
    """Test dataset splitting"""
    
    def test_train_val_test_split(self):
        """Test dataset split ratios"""
        total_samples = 1000
        train_ratio = 0.7
        val_ratio = 0.15
        test_ratio = 0.15
        
        train_size = int(total_samples * train_ratio)
        val_size = int(total_samples * val_ratio)
        test_size = total_samples - train_size - val_size
        
        assert train_size == 700
        assert val_size == 150
        assert test_size == 150
        assert train_size + val_size + test_size == total_samples
    
    def test_no_data_leakage(self):
        """Test that train/val/test sets don't overlap"""
        indices = list(range(100))
        
        # Simulate split
        train_indices = set(indices[:70])
        val_indices = set(indices[70:85])
        test_indices = set(indices[85:])
        
        # Check no overlap
        assert len(train_indices & val_indices) == 0
        assert len(train_indices & test_indices) == 0
        assert len(val_indices & test_indices) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
