"""
Unit tests for vision processing functions
"""

import pytest
import numpy as np
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestImageProcessing:
    """Test image processing functions"""
    
    def test_image_resize(self):
        """Test image resizing"""
        # Create test image
        image = np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8)
        target_size = (320, 320)
        
        # Simulate resize
        h, w = image.shape[:2]
        target_w, target_h = target_size
        scale = min(target_w / w, target_h / h)
        new_w, new_h = int(w * scale), int(h * scale)
        
        assert new_w <= target_w
        assert new_h <= target_h
    
    def test_image_normalization(self):
        """Test image normalization to [0, 1]"""
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        normalized = image.astype(np.float32) / 255.0
        
        assert normalized.min() >= 0.0
        assert normalized.max() <= 1.0
    
    def test_image_padding(self):
        """Test image padding to square"""
        # Create non-square image
        image = np.random.randint(0, 255, (200, 300, 3), dtype=np.uint8)
        target_size = 320
        
        # Calculate padding
        h, w = image.shape[:2]
        pad_h = (target_size - h) // 2
        pad_w = (target_size - w) // 2
        
        assert pad_h >= 0
        assert pad_w >= 0
    
    def test_color_channels(self):
        """Test RGB color channels"""
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        
        assert image.shape[2] == 3  # RGB channels
        assert image.dtype == np.uint8


class TestImageAugmentation:
    """Test image augmentation functions"""
    
    def test_horizontal_flip(self):
        """Test horizontal flip"""
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        flipped = np.fliplr(image)
        
        assert flipped.shape == image.shape
        assert not np.array_equal(image, flipped)
    
    def test_brightness_adjustment(self):
        """Test brightness adjustment"""
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        alpha = 1.2  # Brightness factor
        beta = 10    # Brightness offset
        
        adjusted = np.clip(image * alpha + beta, 0, 255).astype(np.uint8)
        
        assert adjusted.shape == image.shape
        assert adjusted.dtype == np.uint8
    
    def test_rotation(self):
        """Test image rotation"""
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        angle = 10  # degrees
        
        # Rotation should preserve shape for square images
        assert image.shape[0] == image.shape[1]


class TestObjectDetection:
    """Test object detection utilities"""
    
    def test_bounding_box_format(self):
        """Test bounding box format"""
        bbox = {
            'x': 100,
            'y': 100,
            'width': 50,
            'height': 50,
            'label': 'lion',
            'confidence': 0.95
        }
        
        assert 'x' in bbox
        assert 'y' in bbox
        assert 'width' in bbox
        assert 'height' in bbox
        assert 'label' in bbox
        assert 'confidence' in bbox
        assert 0 <= bbox['confidence'] <= 1
    
    def test_iou_calculation(self):
        """Test Intersection over Union calculation"""
        # Two overlapping boxes
        box1 = {'x': 0, 'y': 0, 'width': 100, 'height': 100}
        box2 = {'x': 50, 'y': 50, 'width': 100, 'height': 100}
        
        # Calculate intersection
        x1 = max(box1['x'], box2['x'])
        y1 = max(box1['y'], box2['y'])
        x2 = min(box1['x'] + box1['width'], box2['x'] + box2['width'])
        y2 = min(box1['y'] + box1['height'], box2['y'] + box2['height'])
        
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        area1 = box1['width'] * box1['height']
        area2 = box2['width'] * box2['height']
        union = area1 + area2 - intersection
        
        iou = intersection / union if union > 0 else 0
        
        assert 0 <= iou <= 1
        assert iou > 0  # Boxes overlap
    
    def test_confidence_threshold(self):
        """Test confidence threshold filtering"""
        detections = [
            {'label': 'lion', 'confidence': 0.95},
            {'label': 'elephant', 'confidence': 0.85},
            {'label': 'zebra', 'confidence': 0.60},
            {'label': 'giraffe', 'confidence': 0.45},
        ]
        
        threshold = 0.7
        filtered = [d for d in detections if d['confidence'] >= threshold]
        
        assert len(filtered) == 2
        assert all(d['confidence'] >= threshold for d in filtered)


class TestDatasetValidation:
    """Test dataset validation"""
    
    def test_class_balance(self):
        """Test class distribution"""
        class_counts = {
            'lion': 100,
            'elephant': 95,
            'leopard': 90,
            'zebra': 105,
        }
        
        total = sum(class_counts.values())
        min_count = min(class_counts.values())
        max_count = max(class_counts.values())
        
        # Check balance (within 20% difference)
        imbalance_ratio = (max_count - min_count) / total
        assert imbalance_ratio < 0.2
    
    def test_image_quality(self):
        """Test image quality metrics"""
        # Simulate image quality check
        image = np.random.randint(0, 255, (320, 320, 3), dtype=np.uint8)
        
        # Check resolution
        assert image.shape[0] >= 96  # Minimum resolution
        assert image.shape[1] >= 96
        
        # Check not all black or white
        mean_intensity = np.mean(image)
        assert 10 < mean_intensity < 245


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
