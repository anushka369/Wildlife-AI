#!/usr/bin/env python3
"""
Upload processed datasets to Edge Impulse Studio
Requires: edge-impulse-cli (npm install -g edge-impulse-cli)
"""

import os
import subprocess
from pathlib import Path
import json


# Configuration
AUDIO_DIR = Path("data/processed/audio")
VISION_DIR = Path("data/processed/vision")


def check_edge_impulse_cli():
    """Check if Edge Impulse CLI is installed"""
    try:
        result = subprocess.run(
            ['edge-impulse-uploader', '--version'],
            capture_output=True,
            text=True
        )
        print(f"✅ Edge Impulse CLI found: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("❌ Edge Impulse CLI not found!")
        print("   Install with: npm install -g edge-impulse-cli")
        return False


def upload_audio_dataset():
    """Upload audio dataset to Edge Impulse"""
    print("\n" + "=" * 60)
    print("Uploading Audio Dataset to Edge Impulse")
    print("=" * 60)
    
    if not AUDIO_DIR.exists():
        print(f"❌ Audio dataset not found at {AUDIO_DIR}")
        print("   Run data/audio/preprocess_audio.py first")
        return False
    
    # Upload training data
    print("\n📤 Uploading training data...")
    train_dir = AUDIO_DIR / "train"
    
    for category_dir in train_dir.iterdir():
        if category_dir.is_dir():
            category = category_dir.name
            print(f"\n  Uploading {category}...")
            
            cmd = [
                'edge-impulse-uploader',
                '--category', 'training',
                '--label', category,
                str(category_dir / '*.wav')
            ]
            
            try:
                subprocess.run(cmd, check=True)
                print(f"  ✅ {category} uploaded")
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Error uploading {category}: {e}")
    
    # Upload testing data
    print("\n📤 Uploading testing data...")
    test_dir = AUDIO_DIR / "test"
    
    for category_dir in test_dir.iterdir():
        if category_dir.is_dir():
            category = category_dir.name
            print(f"\n  Uploading {category}...")
            
            cmd = [
                'edge-impulse-uploader',
                '--category', 'testing',
                '--label', category,
                str(category_dir / '*.wav')
            ]
            
            try:
                subprocess.run(cmd, check=True)
                print(f"  ✅ {category} uploaded")
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Error uploading {category}: {e}")
    
    print("\n✅ Audio dataset upload complete!")
    return True


def upload_vision_dataset():
    """Upload vision dataset to Edge Impulse"""
    print("\n" + "=" * 60)
    print("Uploading Vision Dataset to Edge Impulse")
    print("=" * 60)
    
    if not VISION_DIR.exists():
        print(f"❌ Vision dataset not found at {VISION_DIR}")
        print("   Run data/vision/preprocess_vision.py first")
        return False
    
    # Upload training data
    print("\n📤 Uploading training data...")
    train_dir = VISION_DIR / "train"
    
    for species_dir in train_dir.iterdir():
        if species_dir.is_dir():
            species = species_dir.name
            print(f"\n  Uploading {species}...")
            
            cmd = [
                'edge-impulse-uploader',
                '--category', 'training',
                '--label', species,
                str(species_dir / '*.jpg')
            ]
            
            try:
                subprocess.run(cmd, check=True)
                print(f"  ✅ {species} uploaded")
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Error uploading {species}: {e}")
    
    # Upload testing data
    print("\n📤 Uploading testing data...")
    test_dir = VISION_DIR / "test"
    
    for species_dir in test_dir.iterdir():
        if species_dir.is_dir():
            species = species_dir.name
            print(f"\n  Uploading {species}...")
            
            cmd = [
                'edge-impulse-uploader',
                '--category', 'testing',
                '--label', species,
                str(species_dir / '*.jpg')
            ]
            
            try:
                subprocess.run(cmd, check=True)
                print(f"  ✅ {species} uploaded")
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Error uploading {species}: {e}")
    
    print("\n✅ Vision dataset upload complete!")
    return True


def main():
    """Main execution"""
    print("=" * 60)
    print("WildGuard AI - Edge Impulse Dataset Uploader")
    print("=" * 60)
    
    # Check CLI
    if not check_edge_impulse_cli():
        return
    
    print("\n⚠️  Make sure you're logged in to Edge Impulse:")
    print("   Run: edge-impulse-login")
    print("\n   And connected to your project:")
    print("   Run: edge-impulse-uploader --info")
    
    input("\nPress Enter to continue...")
    
    # Upload datasets
    print("\nSelect dataset to upload:")
    print("1. Audio dataset")
    print("2. Vision dataset")
    print("3. Both")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        upload_audio_dataset()
    elif choice == '2':
        upload_vision_dataset()
    elif choice == '3':
        upload_audio_dataset()
        upload_vision_dataset()
    else:
        print("Invalid choice")
    
    print("\n" + "=" * 60)
    print("🎉 Upload process complete!")
    print("=" * 60)
    print("\n📊 Next steps:")
    print("1. Go to Edge Impulse Studio (studio.edgeimpulse.com)")
    print("2. Create Impulse (processing blocks + learning blocks)")
    print("3. Configure parameters and train models")
    print("4. Test and validate model performance")
    print("5. Deploy to edge devices")


if __name__ == "__main__":
    main()
