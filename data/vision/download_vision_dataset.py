#!/usr/bin/env python3
"""
Download and prepare vision dataset for wildlife detection
Sources: iNaturalist, LILA BC (Labeled Information Library of Alexandria)
"""

import os
import json
import requests
from pathlib import Path
from tqdm import tqdm
import time
from urllib.parse import urlparse


# Configuration
OUTPUT_DIR = Path("data/raw/vision")
METADATA_FILE = OUTPUT_DIR / "metadata.json"

# Wildlife species to collect
SPECIES_LIST = [
    "lion",
    "elephant",
    "leopard",
    "giraffe",
    "zebra",
    "buffalo",
    "hippopotamus",
    "rhinoceros",
    "cheetah",
    "hyena",
    "wildebeest",
    "impala",
    "warthog",
    "baboon",
    "crocodile"
]


def create_directories():
    """Create necessary directories"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for species in SPECIES_LIST:
        (OUTPUT_DIR / species.replace(' ', '_')).mkdir(exist_ok=True)
    (OUTPUT_DIR / "empty").mkdir(exist_ok=True)  # For negative samples


def download_inaturalist_samples(species, max_samples=100):
    """
    Download wildlife images from iNaturalist API
    """
    print(f"\nDownloading images for: {species}")
    
    # iNaturalist API endpoint
    api_url = "https://api.inaturalist.org/v1/observations"
    
    params = {
        'taxon_name': species,
        'quality_grade': 'research',
        'photos': 'true',
        'per_page': max_samples,
        'order': 'desc',
        'order_by': 'created_at'
    }
    
    try:
        response = requests.get(api_url, params=params)
        data = response.json()
        
        results = data.get('results', [])
        downloaded = 0
        
        for observation in tqdm(results, desc=species):
            try:
                # Get photo URL
                photos = observation.get('photos', [])
                if not photos:
                    continue
                
                photo_url = photos[0].get('url')
                if not photo_url:
                    continue
                
                # Get medium resolution image
                photo_url = photo_url.replace('square', 'medium')
                
                # Create filename
                obs_id = observation.get('id')
                filename = f"{species.replace(' ', '_')}_{obs_id}.jpg"
                filepath = OUTPUT_DIR / species.replace(' ', '_') / filename
                
                # Download image
                img_response = requests.get(photo_url, stream=True, timeout=10)
                if img_response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        for chunk in img_response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    downloaded += 1
                
                # Respect API limits
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error downloading observation {observation.get('id')}: {e}")
                continue
        
        print(f"Downloaded {downloaded} images for {species}")
        return downloaded
        
    except Exception as e:
        print(f"Error accessing iNaturalist API: {e}")
        return 0


def download_lila_dataset_info():
    """
    Download dataset information from LILA BC
    Note: LILA BC provides links to large datasets
    """
    print("\n📋 LILA BC Dataset Information")
    print("=" * 60)
    print("LILA BC provides access to camera trap datasets.")
    print("Visit: https://lila.science/datasets")
    print("\nRecommended datasets:")
    print("  - Snapshot Serengeti")
    print("  - Caltech Camera Traps")
    print("  - ENA24 Detection Challenge")
    print("\nThese datasets are large (100GB+). Download manually if needed.")
    print("=" * 60)
    
    # Save LILA info
    lila_info = {
        "source": "LILA BC - Labeled Information Library of Alexandria: Biology and Conservation",
        "url": "https://lila.science/datasets",
        "recommended_datasets": [
            {
                "name": "Snapshot Serengeti",
                "url": "https://lila.science/datasets/snapshot-serengeti",
                "size": "~100GB",
                "species": "African wildlife"
            },
            {
                "name": "Caltech Camera Traps",
                "url": "https://lila.science/datasets/caltech-camera-traps",
                "size": "~50GB",
                "species": "Various wildlife"
            }
        ],
        "license": "Various CC licenses - check individual datasets",
        "note": "Download manually due to large size"
    }
    
    lila_file = OUTPUT_DIR / "lila_info.json"
    with open(lila_file, 'w') as f:
        json.dump(lila_info, f, indent=2)
    
    print(f"ℹ️  LILA info saved to {lila_file}")


def download_empty_samples():
    """
    Download background/empty images (no animals)
    """
    print("\n📥 Downloading empty/background samples...")
    
    # Use Unsplash API for nature backgrounds
    # Note: Requires Unsplash API key
    api_key = os.getenv('UNSPLASH_ACCESS_KEY', 'YOUR_ACCESS_KEY')
    
    if api_key == 'YOUR_ACCESS_KEY':
        print("⚠️  Unsplash API key not set. Skipping background downloads.")
        print("   Set UNSPLASH_ACCESS_KEY environment variable to enable.")
        return 0
    
    queries = ["savanna", "grassland", "forest path", "wilderness"]
    downloaded = 0
    
    for query in queries:
        api_url = "https://api.unsplash.com/search/photos"
        headers = {"Authorization": f"Client-ID {api_key}"}
        params = {"query": query, "per_page": 25}
        
        try:
            response = requests.get(api_url, headers=headers, params=params)
            data = response.json()
            
            results = data.get('results', [])
            
            for idx, photo in enumerate(tqdm(results, desc=query)):
                try:
                    photo_url = photo['urls']['regular']
                    filename = f"empty_{query.replace(' ', '_')}_{photo['id']}.jpg"
                    filepath = OUTPUT_DIR / "empty" / filename
                    
                    img_response = requests.get(photo_url, timeout=10)
                    if img_response.status_code == 200:
                        with open(filepath, 'wb') as f:
                            f.write(img_response.content)
                        downloaded += 1
                    
                    time.sleep(0.5)
                    
                except Exception as e:
                    print(f"Error downloading photo: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error accessing Unsplash API: {e}")
    
    print(f"Downloaded {downloaded} empty/background images")
    return downloaded


def generate_metadata():
    """Generate metadata file for the dataset"""
    metadata = {
        "dataset_name": "WildGuard Vision Dataset",
        "version": "1.0",
        "description": "Image dataset for wildlife detection and classification",
        "classes": SPECIES_LIST + ["empty"],
        "sources": [
            "iNaturalist (inaturalist.org) - CC licenses",
            "LILA BC (lila.science) - Various CC licenses",
            "Unsplash (unsplash.com) - Unsplash License"
        ],
        "format": "JPEG",
        "total_images": 0,
        "class_distribution": {}
    }
    
    # Count images per class
    for species in SPECIES_LIST + ["empty"]:
        species_dir = OUTPUT_DIR / species.replace(' ', '_')
        if species_dir.exists():
            count = len(list(species_dir.glob("*.jpg")))
            metadata["class_distribution"][species] = count
            metadata["total_images"] += count
    
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n📄 Metadata saved to {METADATA_FILE}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("WildGuard AI - Vision Dataset Downloader")
    print("=" * 60)
    
    create_directories()
    
    # Download from iNaturalist
    print("\n📥 Downloading wildlife images from iNaturalist...")
    total_downloaded = 0
    for species in SPECIES_LIST:
        count = download_inaturalist_samples(species, max_samples=100)
        total_downloaded += count
    
    # Download empty/background samples
    empty_count = download_empty_samples()
    total_downloaded += empty_count
    
    # LILA BC information
    download_lila_dataset_info()
    
    # Generate metadata
    generate_metadata()
    
    print("\n" + "=" * 60)
    print("✅ Dataset download complete!")
    print("=" * 60)
    print(f"📁 Files saved to: {OUTPUT_DIR}")
    print(f"📊 Total images downloaded: {total_downloaded}")
    print("\n⚠️  Important:")
    print("   1. Check licenses for each image")
    print("   2. Consider downloading LILA BC datasets for more data")
    print("   3. Collect custom camera trap images for best results")


if __name__ == "__main__":
    main()
