"""
Download AWBW terrain and unit sprites for visualization.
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

# Common terrain sprites to download
TERRAIN_SPRITES = [
    # Basic terrain
    "plain.gif",
    "mountain.gif",
    "wood.gif",
    "sea.gif",
    "shoal.gif",
    "reef.gif",
    
    # Roads (simplified - just get a few key ones)
    "road.gif",
    "hroad.gif",
    "vroad.gif",
    "eroad.gif",
    "wroad.gif",
    "nroad.gif",
    "sroad.gif",
    
    # Rivers (simplified)
    "river.gif",
    "hriver.gif",
    "vriver.gif",
    
    # Bridges
    "hbridge.gif",
    "vbridge.gif",
    
    # Properties - Neutral
    "neutralcity.gif",
    "neutralbase.gif",
    "neutralairport.gif",
    "neutralport.gif",
    
    # Properties - Orange Star (OS)
    "orangestarcity.gif",
    "orangestarbase.gif",
    "orangestarairport.gif",
    "orangestarport.gif",
    "orangestarhq.gif",
    
    # Properties - Blue Moon (BM)
    "bluemooncity.gif",
    "bluemoonbase.gif",
    "bluemoonairport.gif",
    "bluemoonport.gif",
    "bluemoonhq.gif",
    
    # Other
    "hpipeseam.gif",
    "vpipeseam.gif",
    "missilesiloempty.gif",
]

# Unit sprites (simplified set)
UNIT_SPRITES = [
    # Orange Star units
    "osinfantry.gif",
    "osmech.gif",
    "osrecon.gif",
    "ostank.gif",
    "osmdtank.gif",
    "osapc.gif",
    "osartillery.gif",
    "osrocket.gif",
    "osmissile.gif",
    
    # Blue Moon units
    "bminfantry.gif",
    "bmmech.gif",
    "bmrecon.gif",
    "bmtank.gif",
    "bmmdtank.gif",
    "bmapc.gif",
    "bmartillery.gif",
    "bmrocket.gif",
    "bmmissile.gif",
]


def download_sprite(sprite_name: str, base_url: str = BASE_URL) -> bool:
    """Download a single sprite."""
    url = f"{base_url}/{sprite_name}"
    filepath = SPRITE_DIR / sprite_name
    
    # Skip if already exists
    if filepath.exists():
        return True
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        return True
    except Exception as e:
        print(f"Failed to download {sprite_name}: {e}")
        return False


def download_all_sprites():
    """Download all required sprites."""
    print("Downloading terrain sprites...")
    success_count = 0
    
    for sprite in tqdm(TERRAIN_SPRITES, desc="Terrain"):
        if download_sprite(sprite):
            success_count += 1
        time.sleep(0.1)  # Be nice to the server
    
    print(f"\nDownloaded {success_count}/{len(TERRAIN_SPRITES)} terrain sprites")
    
    print("\nDownloading unit sprites...")
    success_count = 0
    
    for sprite in tqdm(UNIT_SPRITES, desc="Units"):
        if download_sprite(sprite):
            success_count += 1
        time.sleep(0.1)
    
    print(f"Downloaded {success_count}/{len(UNIT_SPRITES)} unit sprites")
    print(f"\nAll sprites saved to: {SPRITE_DIR.absolute()}")


if __name__ == '__main__':
    download_all_sprites()
