#!/usr/bin/env python3
"""
Download and prepare audio dataset for wildlife detection
Sources: Xeno-canto, FreeSound
"""

import os
import json
import requests
from pathlib import Path
from tqdm import tqdm
import time

# Configuration
OUTPUT_DIR = Path("data/raw/audio")
METADATA_FILE = OUTPUT_DIR / "metadata.json"

# Wildlife species to collect (bird and mammal calls)
SPECIES_LIST = [
    "Panthera leo",  # Lion
    "Loxodonta africana",  # African Elephant
    "Panthera pardus",  # Leopard
    "Giraffa camelopardalis",  # Giraffe
    "Equus quagga",  # Zebra
    "Syncerus caffer",  # Buffalo
    "Hippopotamus amphibius",  # Hippo
    "Crocodylus niloticus",  # Nile Crocodile
    "Aquila rapax",  # Tawny Eagle
    "Bubo africanus",  # Spotted Eagle-Owl
]

# Threat sounds to collect
THREAT_SOUNDS = [
    "gunshot",
    "vehicle engine",
    "chainsaw",
    "human voices",
]


def create_directories():
    """Create necessary directories"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "wildlife").mkdir(exist_ok=True)
    (OUTPUT_DIR / "threats").mkdir(exist_ok=True)
    (OUTPUT_DIR / "background").mkdir(exist_ok=True)


def download_xenocanto_samples(species, max_samples=50):
    """
    Download wildlife audio samples from Xeno-canto API
    """
    print(f"\nDownloading samples for: {species}")
    
    # Xeno-canto API endpoint
    api_url = f"https://xeno-canto.org/api/2/recordings?query={species}"
    
    try:
        response = requests.get(api_url)
        data = response.json()
        
        recordings = data.get('recordings', [])[:max_samples]
        
        for idx, recording in enumerate(tqdm(recordings, desc=species)):
            try:
                # Get download URL
                file_url = recording.get('file')
                if not file_url:
                    continue
                
                # Create filename
                species_name = species.replace(' ', '_')
                filename = f"{species_name}_{recording['id']}.mp3"
                filepath = OUTPUT_DIR / "wildlife" / filename
                
                # Download file
                audio_response = requests.get(file_url, stream=True)
                if audio_response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        for chunk in audio_response.iter_content(chunk_size=8192):
                            f.write(chunk)
                
                # Small delay to respect API limits
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error downloading {recording.get('id')}: {e}")
                continue
        
        print(f"Downloaded {len(recordings)} samples for {species}")
        
    except Exception as e:
        print(f"Error accessing Xeno-canto API: {e}")


def download_freesound_samples(query, category, max_samples=30):
    """
    Download threat/background sounds from FreeSound
    Note: Requires FreeSound API key
    """
    print(f"\nDownloading {category} sounds: {query}")
    
    # Note: This is a placeholder. Users need to:
    # 1. Register at freesound.org
    # 2. Get API key
    # 3. Replace YOUR_API_KEY below
    
    api_key = os.getenv('FREESOUND_API_KEY', 'YOUR_API_KEY')
    
    if api_key == 'YOUR_API_KEY':
        print("⚠️  FreeSound API key not set. Skipping FreeSound downloads.")
        print("   Set FREESOUND_API_KEY environment variable to enable.")
        return
    
    api_url = "https://freesound.org/apiv2/search/text/"
    params = {
        'query': query,
        'token': api_key,
        'fields': 'id,name,previews',
        'page_size': max_samples
    }
    
    try:
        response = requests.get(api_url, params=params)
        data = response.json()
        
        results = data.get('results', [])
        
        for idx, sound in enumerate(tqdm(results, desc=query)):
            try:
                # Get preview URL (high quality)
                preview_url = sound['previews'].get('preview-hq-mp3')
                if not preview_url:
                    continue
                
                # Create filename
                filename = f"{query.replace(' ', '_')}_{sound['id']}.mp3"
                filepath = OUTPUT_DIR / category / filename
                
                # Download file
                audio_response = requests.get(preview_url)
                if audio_response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        f.write(audio_response.content)
                
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error downloading {sound.get('id')}: {e}")
                continue
        
        print(f"Downloaded {len(results)} samples for {query}")
        
    except Exception as e:
        print(f"Error accessing FreeSound API: {e}")


def generate_metadata():
    """Generate metadata file for the dataset"""
    metadata = {
        "dataset_name": "WildGuard Audio Dataset",
        "version": "1.0",
        "description": "Audio dataset for wildlife detection and threat identification",
        "classes": {
            "wildlife": SPECIES_LIST,
            "threats": THREAT_SOUNDS,
            "background": ["forest ambient", "rain", "wind"]
        },
        "sources": [
            "Xeno-canto (xeno-canto.org) - CC licenses",
            "FreeSound (freesound.org) - CC licenses"
        ],
        "format": "MP3, to be converted to WAV 16kHz mono",
        "total_samples": 0
    }
    
    # Count samples
    for category in ["wildlife", "threats", "background"]:
        category_path = OUTPUT_DIR / category
        if category_path.exists():
            count = len(list(category_path.glob("*.mp3")))
            metadata[f"{category}_count"] = count
            metadata["total_samples"] += count
    
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\nMetadata saved to {METADATA_FILE}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("WildGuard AI - Audio Dataset Downloader")
    print("=" * 60)
    
    create_directories()
    
    # Download wildlife sounds from Xeno-canto
    print("\n📥 Downloading wildlife sounds from Xeno-canto...")
    for species in SPECIES_LIST:
        download_xenocanto_samples(species, max_samples=50)
    
    # Download threat sounds from FreeSound
    print("\n📥 Downloading threat sounds from FreeSound...")
    for threat in THREAT_SOUNDS:
        download_freesound_samples(threat, "threats", max_samples=30)
    
    # Download background sounds
    print("\n📥 Downloading background sounds...")
    background_sounds = ["forest ambient", "rain forest", "wind nature"]
    for bg_sound in background_sounds:
        download_freesound_samples(bg_sound, "background", max_samples=20)
    
    # Generate metadata
    generate_metadata()
    
    print("\n✅ Dataset download complete!")
    print(f"📁 Files saved to: {OUTPUT_DIR}")
    print("\n⚠️  Note: Remember to check licenses for each audio file")
    print("   and ensure they allow commercial use for your project.")


if __name__ == "__main__":
    main()
