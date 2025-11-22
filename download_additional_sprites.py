"""
Download additional AWBW sprites for Pink Cosmos and Grey Sky.
"""

import requests
from pathlib import Path
from tqdm import tqdm
import time

# Base URL for AWBW sprites
BASE_URL = "https://awbw.amarriner.com/terrain/aw1"

# Sprite directory
SPRITE_DIR = Path("sprites")
SPRITE_DIR.mkdir(exist_ok=True)

# Additional sprites needed
ADDITIONAL_SPRITES = [
    # Pink Cosmos properties
    "pinkcosmoshq.gif",
    "pinkcosmoscity.gif",
    "pinkcosmosbase.gif",
    "pinkcosmosairport.gif",
    "pinkcosmosport.gif",
    
    # Grey Sky properties
    "greyskyhq.gif",
    "greyskycity.gif",
    "greyskybase.gif",
    "greyskyairport.gif",
    "greyskyport.gif",
    
    # Com tower
    "neutralcomtower.gif",
]


def download_sprite(sprite_name: str, base_url: str = BASE_URL) -> bool:
    """Download a single sprite."""
    url = f"{base_url}/{sprite_name}"
    filepath = SPRITE_DIR / sprite_name
    
    # Skip if already exists
    if filepath.exists():
        print(f"✓ {sprite_name} already exists")
        return True
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        print(f"✓ Downloaded {sprite_name}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {sprite_name}: {e}")
        return False


def download_additional_sprites():
    """Download all additional sprites."""
    print("Downloading additional sprites...")
    success_count = 0
    
    for sprite in ADDITIONAL_SPRITES:
        if download_sprite(sprite):
            success_count += 1
        time.sleep(0.1)  # Be nice to the server
    
    print(f"\nDownloaded {success_count}/{len(ADDITIONAL_SPRITES)} additional sprites")


if __name__ == '__main__':
    download_additional_sprites()
