#!/usr/bin/env python3
"""
Preprocess audio files for Edge Impulse training
- Convert to WAV format
- Resample to 16kHz
- Convert to mono
- Normalize audio levels
- Split into training/validation/test sets
"""

import os
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
from tqdm import tqdm
import json
from sklearn.model_selection import train_test_split


# Configuration
RAW_DIR = Path("data/raw/audio")
PROCESSED_DIR = Path("data/processed/audio")
TARGET_SR = 16000  # 16kHz sample rate
DURATION = 3  # 3 seconds per sample
TRAIN_SPLIT = 0.7
VAL_SPLIT = 0.15
TEST_SPLIT = 0.15


def create_output_dirs():
    """Create output directory structure"""
    for split in ['train', 'val', 'test']:
        for category in ['wildlife', 'threats', 'background']:
            (PROCESSED_DIR / split / category).mkdir(parents=True, exist_ok=True)


def preprocess_audio_file(input_path, output_path, target_sr=TARGET_SR, duration=DURATION):
    """
    Preprocess a single audio file
    """
    try:
        # Load audio file
        audio, sr = librosa.load(input_path, sr=target_sr, mono=True)
        
        # Normalize audio
        audio = librosa.util.normalize(audio)
        
        # Split into fixed-duration segments
        segments = []
        total_samples = len(audio)
        segment_samples = int(duration * target_sr)
        
        for start in range(0, total_samples, segment_samples):
            end = start + segment_samples
            segment = audio[start:end]
            
            # Pad if necessary
            if len(segment) < segment_samples:
                segment = np.pad(segment, (0, segment_samples - len(segment)), mode='constant')
            
            segments.append(segment)
        
        return segments
    
    except Exception as e:
        print(f"Error processing {input_path}: {e}")
        return []


def process_category(category, split_ratios):
    """
    Process all files in a category and split into train/val/test
    """
    print(f"\nProcessing {category} category...")
    
    input_dir = RAW_DIR / category
    if not input_dir.exists():
        print(f"Directory {input_dir} not found. Skipping.")
        return
    
    # Get all audio files
    audio_files = list(input_dir.glob("*.mp3")) + list(input_dir.glob("*.wav"))
    
    if not audio_files:
        print(f"No audio files found in {input_dir}")
        return
    
    # Split files into train/val/test
    train_files, temp_files = train_test_split(
        audio_files, 
        train_size=split_ratios['train'], 
        random_state=42
    )
    val_files, test_files = train_test_split(
        temp_files,
        train_size=split_ratios['val']/(split_ratios['val'] + split_ratios['test']),
        random_state=42
    )
    
    splits = {
        'train': train_files,
        'val': val_files,
        'test': test_files
    }
    
    stats = {'train': 0, 'val': 0, 'test': 0}
    
    # Process each split
    for split_name, files in splits.items():
        print(f"  Processing {split_name} split ({len(files)} files)...")
        
        for file_path in tqdm(files, desc=f"{category}/{split_name}"):
            # Preprocess and get segments
            segments = preprocess_audio_file(file_path, None)
            
            # Save each segment
            for idx, segment in enumerate(segments):
                output_filename = f"{file_path.stem}_seg{idx}.wav"
                output_path = PROCESSED_DIR / split_name / category / output_filename
                
                # Save as WAV
                sf.write(output_path, segment, TARGET_SR)
                stats[split_name] += 1
    
    print(f"  ✅ {category}: Train={stats['train']}, Val={stats['val']}, Test={stats['test']}")
    return stats


def generate_dataset_info():
    """Generate dataset information file"""
    info = {
        "dataset": "WildGuard Audio Dataset",
        "version": "1.0",
        "format": "WAV",
        "sample_rate": TARGET_SR,
        "channels": 1,
        "duration_per_sample": DURATION,
        "splits": {
            "train": TRAIN_SPLIT,
            "validation": VAL_SPLIT,
            "test": TEST_SPLIT
        },
        "categories": {}
    }
    
    # Count samples per category and split
    for category in ['wildlife', 'threats', 'background']:
        info['categories'][category] = {}
        for split in ['train', 'val', 'test']:
            split_dir = PROCESSED_DIR / split / category
            if split_dir.exists():
                count = len(list(split_dir.glob("*.wav")))
                info['categories'][category][split] = count
    
    # Save info
    info_path = PROCESSED_DIR / "dataset_info.json"
    with open(info_path, 'w') as f:
        json.dump(info, f, indent=2)
    
    print(f"\n📄 Dataset info saved to {info_path}")
    return info


def main():
    """Main execution"""
    print("=" * 60)
    print("WildGuard AI - Audio Preprocessing")
    print("=" * 60)
    
    # Create output directories
    create_output_dirs()
    
    # Define split ratios
    split_ratios = {
        'train': TRAIN_SPLIT,
        'val': VAL_SPLIT,
        'test': TEST_SPLIT
    }
    
    # Process each category
    categories = ['wildlife', 'threats', 'background']
    total_stats = {'train': 0, 'val': 0, 'test': 0}
    
    for category in categories:
        stats = process_category(category, split_ratios)
        if stats:
            for split in ['train', 'val', 'test']:
                total_stats[split] += stats[split]
    
    # Generate dataset info
    info = generate_dataset_info()
    
    print("\n" + "=" * 60)
    print("✅ Preprocessing Complete!")
    print("=" * 60)
    print(f"Total samples:")
    print(f"  Training:   {total_stats['train']}")
    print(f"  Validation: {total_stats['val']}")
    print(f"  Test:       {total_stats['test']}")
    print(f"\n📁 Processed files saved to: {PROCESSED_DIR}")
    print("\n🚀 Ready for Edge Impulse upload!")


if __name__ == "__main__":
    main()
