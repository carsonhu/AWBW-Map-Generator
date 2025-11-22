"""
Download missing sprites for visualization.
"""

import requests
from pathlib import Path
import time

BASE_URL = "https://awbw.amarriner.com/terrain/aw1"
SPRITE_DIR = Path("sprites")
SPRITE_DIR.mkdir(exist_ok=True)

# Missing sprites
MISSING_SPRITES = [
    "hshoal.gif",
    "hpipe.gif",
    "vpipe.gif",
    "hpiperubble.gif",
    "vpiperubble.gif",
    "orangestarcomtower.gif",
    "bluemooncomtower.gif",
]

def download_sprite(sprite_name: str) -> bool:
    """Download a single sprite."""
    url = f"{BASE_URL}/{sprite_name}"
    filepath = SPRITE_DIR / sprite_name
    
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

if __name__ == '__main__':
    print("Downloading missing sprites...")
    success = 0
    for sprite in MISSING_SPRITES:
        if download_sprite(sprite):
            success += 1
        time.sleep(0.1)
    
    print(f"\nDownloaded {success}/{len(MISSING_SPRITES)} sprites")
