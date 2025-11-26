#!/usr/bin/env python3
"""
Preprocess vision dataset for Edge Impulse training
- Resize images
- Augment dataset
- Split into train/val/test sets
- Generate annotations for object detection
"""

import os
import cv2
import numpy as np
from pathlib import Path
from tqdm import tqdm
import json
from sklearn.model_selection import train_test_split
import shutil


# Configuration
RAW_DIR = Path("data/raw/vision")
PROCESSED_DIR = Path("data/processed/vision")
TARGET_SIZE = (320, 320)  # Edge-friendly resolution
TRAIN_SPLIT = 0.7
VAL_SPLIT = 0.15
TEST_SPLIT = 0.15


def create_output_dirs():
    """Create output directory structure"""
    for split in ['train', 'val', 'test']:
        (PROCESSED_DIR / split).mkdir(parents=True, exist_ok=True)


def resize_image(image, target_size=TARGET_SIZE):
    """Resize image while maintaining aspect ratio"""
    h, w = image.shape[:2]
    target_w, target_h = target_size
    
    # Calculate scaling factor
    scale = min(target_w / w, target_h / h)
    new_w, new_h = int(w * scale), int(h * scale)
    
    # Resize image
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Create canvas and center image
    canvas = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    y_offset = (target_h - new_h) // 2
    x_offset = (target_w - new_w) // 2
    canvas[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
    
    return canvas


def augment_image(image):
    """Apply data augmentation"""
    augmented = []
    
    # Original
    augmented.append(image)
    
    # Horizontal flip
    augmented.append(cv2.flip(image, 1))
    
    # Brightness adjustment
    bright = cv2.convertScaleAbs(image, alpha=1.2, beta=10)
    augmented.append(bright)
    
    dark = cv2.convertScaleAbs(image, alpha=0.8, beta=-10)
    augmented.append(dark)
    
    # Slight rotation
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    for angle in [-10, 10]:
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h))
        augmented.append(rotated)
    
    return augmented


def process_images(species_dir, output_dir, augment=True):
    """Process all images in a species directory"""
    image_files = list(species_dir.glob("*.jpg")) + list(species_dir.glob("*.jpeg"))
    
    if not image_files:
        return 0
    
    processed_count = 0
    
    for img_path in tqdm(image_files, desc=species_dir.name):
        try:
            # Read image
            image = cv2.imread(str(img_path))
            if image is None:
                continue
            
            # Resize
            resized = resize_image(image)
            
            # Augment if training data
            if augment:
                images = augment_image(resized)
            else:
                images = [resized]
            
            # Save processed images
            for idx, img in enumerate(images):
                if idx == 0:
                    output_filename = f"{img_path.stem}.jpg"
                else:
                    output_filename = f"{img_path.stem}_aug{idx}.jpg"
                
                output_path = output_dir / output_filename
                cv2.imwrite(str(output_path), img)
                processed_count += 1
        
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
            continue
    
    return processed_count


def split_and_process_dataset():
    """Split dataset and process each split"""
    print("\n📊 Splitting and processing dataset...")
    
    # Get all species directories
    species_dirs = [d for d in RAW_DIR.iterdir() if d.is_dir()]
    
    stats = {
        'train': {},
        'val': {},
        'test': {}
    }
    
    for species_dir in species_dirs:
        species_name = species_dir.name
        print(f"\nProcessing {species_name}...")
        
        # Get all images
        image_files = list(species_dir.glob("*.jpg")) + list(species_dir.glob("*.jpeg"))
        
        if not image_files:
            print(f"  No images found for {species_name}")
            continue
        
        # Split into train/val/test
        train_files, temp_files = train_test_split(
            image_files,
            train_size=TRAIN_SPLIT,
            random_state=42
        )
        val_files, test_files = train_test_split(
            temp_files,
            train_size=VAL_SPLIT/(VAL_SPLIT + TEST_SPLIT),
            random_state=42
        )
        
        splits = {
            'train': (train_files, True),   # (files, augment)
            'val': (val_files, False),
            'test': (test_files, False)
        }
        
        # Process each split
        for split_name, (files, augment) in splits.items():
            # Create species subdirectory in split
            split_species_dir = PROCESSED_DIR / split_name / species_name
            split_species_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy and process files
            count = 0
            for img_path in tqdm(files, desc=f"{species_name}/{split_name}"):
                try:
                    image = cv2.imread(str(img_path))
                    if image is None:
                        continue
                    
                    resized = resize_image(image)
                    
                    if augment:
                        images = augment_image(resized)
                    else:
                        images = [resized]
                    
                    for idx, img in enumerate(images):
                        if idx == 0:
                            output_filename = f"{img_path.stem}.jpg"
                        else:
                            output_filename = f"{img_path.stem}_aug{idx}.jpg"
                        
                        output_path = split_species_dir / output_filename
                        cv2.imwrite(str(output_path), img)
                        count += 1
                
                except Exception as e:
                    print(f"Error: {e}")
                    continue
            
            stats[split_name][species_name] = count
            print(f"  {split_name}: {count} images")
    
    return stats


def generate_dataset_info(stats):
    """Generate dataset information file"""
    info = {
        "dataset": "WildGuard Vision Dataset",
        "version": "1.0",
        "format": "JPEG",
        "image_size": TARGET_SIZE,
        "splits": {
            "train": TRAIN_SPLIT,
            "validation": VAL_SPLIT,
            "test": TEST_SPLIT
        },
        "augmentation": {
            "train": "horizontal flip, brightness, rotation",
            "val": "none",
            "test": "none"
        },
        "statistics": stats
    }
    
    # Calculate totals
    for split in ['train', 'val', 'test']:
        total = sum(stats[split].values())
        info[f"total_{split}"] = total
    
    # Save info
    info_path = PROCESSED_DIR / "dataset_info.json"
    with open(info_path, 'w') as f:
        json.dump(info, f, indent=2)
    
    print(f"\n📄 Dataset info saved to {info_path}")
    return info


def main():
    """Main execution"""
    print("=" * 60)
    print("WildGuard AI - Vision Dataset Preprocessing")
    print("=" * 60)
    
    # Create output directories
    create_output_dirs()
    
    # Split and process dataset
    stats = split_and_process_dataset()
    
    # Generate dataset info
    info = generate_dataset_info(stats)
    
    print("\n" + "=" * 60)
    print("✅ Preprocessing Complete!")
    print("=" * 60)
    print(f"Total images:")
    print(f"  Training:   {info.get('total_train', 0)}")
    print(f"  Validation: {info.get('total_val', 0)}")
    print(f"  Test:       {info.get('total_test', 0)}")
    print(f"\n📁 Processed files saved to: {PROCESSED_DIR}")
    print("\n🚀 Ready for Edge Impulse upload!")


if __name__ == "__main__":
    main()
