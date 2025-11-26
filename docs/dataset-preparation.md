# Dataset Preparation Guide

## Overview

This document details the dataset preparation process for WildGuard AI, including data collection, preprocessing, and quality assurance.

## Audio Dataset

### Data Sources

1. **Xeno-canto** (xeno-canto.org)
   - License: Creative Commons (various)
   - Content: Wildlife vocalizations, bird calls
   - Quality: High-quality field recordings
   - Species covered: 10+ African wildlife species

2. **FreeSound** (freesound.org)
   - License: Creative Commons (various)
   - Content: Environmental sounds, threat sounds
   - Quality: Variable, filtered for quality
   - Categories: Gunshots, vehicles, human activity

3. **Custom Recordings**
   - License: Own data
   - Content: Field recordings from conservation areas
   - Quality: Controlled recording conditions

### Data Collection Process

1. **Download Scripts**
   ```bash
   cd data/audio
   python3 download_audio_dataset.py
   ```

2. **Manual Curation**
   - Review downloaded samples
   - Remove low-quality recordings
   - Verify labels
   - Check licenses

3. **Dataset Statistics**
   - Total samples: 5000+
   - Wildlife sounds: 3000+
   - Threat sounds: 1500+
   - Background sounds: 500+

### Preprocessing Steps

1. **Format Conversion**
   - Convert all audio to WAV format
   - Standardize to 16kHz sample rate
   - Convert to mono channel

2. **Segmentation**
   - Split long recordings into 3-second segments
   - Apply overlap for better coverage
   - Pad short segments with silence

3. **Normalization**
   - Apply audio level normalization
   - Remove DC offset
   - Apply noise reduction (optional)

4. **Augmentation** (Training set only)
   - Time stretching (±10%)
   - Pitch shifting (±2 semitones)
   - Background noise addition
   - Volume variation

5. **Dataset Split**
   - Training: 70%
   - Validation: 15%
   - Test: 15%

### Quality Assurance

- Manual listening of random samples
- Verification of labels
- Check for corrupted files
- Balance class distribution

## Vision Dataset

### Data Sources

1. **iNaturalist** (inaturalist.org)
   - License: Creative Commons (various)
   - Content: Wildlife observations
   - Quality: Research-grade observations
   - Species: 15+ African wildlife species

2. **LILA BC** (lila.science)
   - License: Various CC licenses
   - Content: Camera trap images
   - Quality: Professional camera traps
   - Datasets: Snapshot Serengeti, Caltech Camera Traps

3. **Unsplash** (unsplash.com)
   - License: Unsplash License
   - Content: Background/empty scenes
   - Quality: High-resolution photography

### Data Collection Process

1. **Automated Download**
   ```bash
   cd data/vision
   python3 download_vision_dataset.py
   ```

2. **Manual Collection**
   - Download LILA BC datasets manually (large files)
   - Collect custom camera trap images
   - Organize by species

3. **Dataset Statistics**
   - Total images: 10,000+
   - Wildlife images: 9,000+
   - Empty/background: 1,000+
   - Species classes: 15

### Preprocessing Steps

1. **Image Resizing**
   - Target resolution: 320x320 pixels
   - Maintain aspect ratio
   - Center crop or pad as needed

2. **Quality Filtering**
   - Remove blurry images
   - Filter out poor lighting
   - Remove duplicate images
   - Verify species labels

3. **Augmentation** (Training set only)
   - Horizontal flip
   - Rotation (±10 degrees)
   - Brightness adjustment (±20%)
   - Contrast adjustment
   - Random crop and zoom

4. **Dataset Split**
   - Training: 70% (with augmentation)
   - Validation: 15% (no augmentation)
   - Test: 15% (no augmentation)

### Annotation

For object detection models:
- Bounding box annotations
- Species labels
- Confidence scores
- Metadata (location, time, etc.)

## License Compliance

### Verification Checklist

- [ ] All datasets have permissive licenses
- [ ] Commercial use is allowed
- [ ] Attribution requirements documented
- [ ] License files included in repository
- [ ] Source URLs documented

### Attribution

All data sources are properly attributed in:
- README.md
- Dataset metadata files
- Project documentation

## Data Quality Metrics

### Audio Dataset
- Signal-to-noise ratio: >20dB
- Sample rate: 16kHz
- Duration: 3 seconds per sample
- Format: WAV, mono

### Vision Dataset
- Resolution: 320x320 pixels
- Format: JPEG
- Quality: >90% JPEG quality
- Lighting: Varied (day/night)

## Continuous Improvement

### Feedback Loop
1. Monitor model performance
2. Identify misclassifications
3. Collect additional data for weak classes
4. Retrain and validate

### Data Versioning
- Use dataset version numbers
- Document changes between versions
- Maintain changelog
- Archive old versions

## Tools Used

- Python 3.8+
- librosa (audio processing)
- OpenCV (image processing)
- scikit-learn (dataset splitting)
- requests (API access)

## Next Steps

After dataset preparation:
1. Upload to Edge Impulse Studio
2. Create Impulse design
3. Configure processing blocks
4. Train models
5. Validate performance
