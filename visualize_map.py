"""
Visualize AWBW maps using actual sprite tiles.
"""

import numpy as np
from PIL import Image
from pathlib import Path
import json
import sys
sys.path.append('src')

from preprocessing import TileMapper, MapPreprocessor


SPRITE_DIR = Path("sprites")
TILE_SIZE = 16  # AWBW tiles are 16x16 pixels


# Mapping from canonical tile names to sprite filenames
TILE_SPRITES = {
    # Basic terrain
    'Plain': 'plain.gif',
    'Mountain': 'mountain.gif',
    'Wood': 'wood.gif',
    'Sea': 'sea.gif',
    'Shoal': 'hshoal.gif',
    'Reef': 'reef.gif',
    
    # Roads
    'Road': 'hroad.gif',
    
    # Rivers
    'River': 'hriver.gif',
    
    # Bridges
    'Bridge': 'hbridge.gif',
    
    # Pipes
    'Pipe': 'hpipe.gif',  # Regular pipes
    'Pipe_Seam': 'hpipeseam.gif',  # Pipe seams
    'Pipe_Rubble': 'hpiperubble.gif',  # Pipe rubble
    
    # Silos
    'Silo': 'missilesiloempty.gif',
    
    # Neutral properties
    'City_Neutral': 'neutralcity.gif',
    'Base_Neutral': 'neutralbase.gif',
    'Airport_Neutral': 'neutralairport.gif',
    'Port_Neutral': 'neutralport.gif',
    'ComTower_Neutral': 'neutralcomtower.gif',
    
    # Orange Star (P1)
    'HQ_P1': 'orangestarhq.gif',
    'City_P1': 'orangestarcity.gif',
    'Base_P1': 'orangestarbase.gif',
    'Airport_P1': 'orangestarairport.gif',
    'Port_P1': 'orangestarport.gif',
    'ComTower_P1': 'orangestarcomtower.gif',
    
    # Blue Moon (P2)
    'HQ_P2': 'bluemoonhq.gif',
    'City_P2': 'bluemooncity.gif',
    'Base_P2': 'bluemoonbase.gif',
    'Airport_P2': 'bluemoonairport.gif',
    'Port_P2': 'bluemoonport.gif',
    'ComTower_P2': 'bluemooncomtower.gif',
}

# Unit sprite mapping
UNIT_SPRITES = {
    'Infantry_P1': 'osinfantry.gif',
    'Mech_P1': 'osmech.gif',
    'Recon_P1': 'osrecon.gif',
    'Tank_P1': 'ostank.gif',
    'Mdtank_P1': 'osmdtank.gif',
    'Apc_P1': 'osapc.gif',
    'Artillery_P1': 'osartillery.gif',
    'Rocket_P1': 'osrocket.gif',
    'Missile_P1': 'osmissile.gif',
    
    'Infantry_P2': 'bminfantry.gif',
    'Mech_P2': 'bmmech.gif',
    'Recon_P2': 'bmrecon.gif',
    'Tank_P2': 'bmtank.gif',
    'Mdtank_P2': 'bmmdtank.gif',
    'Apc_P2': 'bmapc.gif',
    'Artillery_P2': 'bmartillery.gif',
    'Rocket_P2': 'bmrocket.gif',
    'Missile_P2': 'bmmissile.gif',
}


def load_sprite(sprite_name: str, preserve_alpha: bool = False, default_color=(128, 128, 128)) -> np.ndarray:
    """
    Load a sprite image.
    
    Args:
        sprite_name: Name of the sprite file
        preserve_alpha: If True, return RGBA; if False, return RGB
        default_color: RGB color to use if sprite not found
        
    Returns:
        numpy array (H, W, 3) or (H, W, 4)
    """
    sprite_path = SPRITE_DIR / sprite_name
    
    if sprite_path.exists():
        try:
            if preserve_alpha:
                img = Image.open(sprite_path).convert('RGBA')
            else:
                img = Image.open(sprite_path).convert('RGB')
            
            # Don't resize if sprite is larger than 16x16
            # This allows larger sprites (like buildings) to extend beyond their tile
            if img.size[0] < TILE_SIZE or img.size[1] < TILE_SIZE:
                from PIL import Image as PILImage
                img = img.resize((TILE_SIZE, TILE_SIZE), PILImage.Resampling.NEAREST)
            
            return np.array(img)
        except Exception as e:
            print(f"Error loading {sprite_name}: {e}")
    
    # Return solid color tile if sprite not found
    if preserve_alpha:
        result = np.full((TILE_SIZE, TILE_SIZE, 4), (*default_color, 255), dtype=np.uint8)
    else:
        result = np.full((TILE_SIZE, TILE_SIZE, 3), default_color, dtype=np.uint8)
    return result


def composite_sprite(background: np.ndarray, foreground_rgba: np.ndarray) -> np.ndarray:
    """
    Composite a foreground sprite with alpha over a background.
    
    Args:
        background: Background RGB image (H, W, 3)
        foreground_rgba: Foreground RGBA image (H, W, 4)
        
    Returns:
        Composited RGB image (H, W, 3)
    """
    # Extract alpha channel (0-255)
    alpha = foreground_rgba[:, :, 3:4] / 255.0
    
    # Extract RGB channels
    foreground_rgb = foreground_rgba[:, :, :3]
    
    # Alpha composite: result = foreground * alpha + background * (1 - alpha)
    result = (foreground_rgb * alpha + background * (1 - alpha)).astype(np.uint8)
    
    return result


def visualize_map_with_sprites(terrain_file: str, units_file: str = None, output_file: str = None):
    """
    Visualize an AWBW map using actual sprite tiles.
    
    Args:
        terrain_file: Path to terrain CSV file
        units_file: Optional path to units JSON file
        output_file: Optional path to save the visualization
    """
    # Initialize preprocessor
    mapper = TileMapper()
    preprocessor = MapPreprocessor(mapper)
    
    # Parse terrain
    raw_terrain = preprocessor.parse_map_file(terrain_file)
    canonical_terrain = preprocessor.canonicalize_map(raw_terrain)
    
    H, W = raw_terrain.shape
    
    # Create output image
    output_height = H * TILE_SIZE
    output_width = W * TILE_SIZE
    map_image = np.zeros((output_height, output_width, 3), dtype=np.uint8)
    
    # Render terrain (from top to bottom, so lower tiles draw on top)
    print(f"Rendering {H}x{W} map...")
    
    # First, fill entire map with plains background
    plains_sprite = load_sprite('plain.gif', preserve_alpha=False)
    for y in range(H):
        for x in range(W):
            y_start = y * TILE_SIZE
            x_start = x * TILE_SIZE
            map_image[y_start:y_start+TILE_SIZE, x_start:x_start+TILE_SIZE] = plains_sprite
    
    # Then render terrain tiles with transparency over plains
    for y in range(H):
        for x in range(W):
            tile_id = canonical_terrain[y, x]
            
            if 0 <= tile_id < len(mapper.canonical_tiles):
                tile_name = mapper.canonical_tiles[tile_id]
                
                # Skip plains since we already rendered them as background
                if tile_name == 'Plain':
                    continue
                
                sprite_name = TILE_SPRITES.get(tile_name, 'plain.gif')
                
                # Load sprite with alpha channel for transparency
                sprite_rgba = load_sprite(sprite_name, preserve_alpha=True)
                sprite_h, sprite_w = sprite_rgba.shape[:2]
                
                # Position sprite - align bottom-left corner to tile position
                # This allows larger sprites to extend upward
                y_end = (y + 1) * TILE_SIZE
                y_start = y_end - sprite_h
                x_start = x * TILE_SIZE
                x_end = x_start + sprite_w
                
                # Clip to image bounds
                sprite_to_draw = sprite_rgba
                draw_y_start = y_start
                draw_y_end = y_end
                draw_x_start = x_start
                draw_x_end = x_end
                
                if y_start < 0:
                    sprite_to_draw = sprite_to_draw[-y_start:, :]
                    draw_y_start = 0
                if x_end > output_width:
                    sprite_to_draw = sprite_to_draw[:, :output_width - x_start]
                    draw_x_end = output_width
                if y_end > output_height:
                    sprite_to_draw = sprite_to_draw[:output_height - y_start, :]
                    draw_y_end = output_height
                if x_start < 0:
                    sprite_to_draw = sprite_to_draw[:, -x_start:]
                    draw_x_start = 0
                
                # Get the background (plains)
                background = map_image[draw_y_start:draw_y_end, draw_x_start:draw_x_end]
                
                # Composite terrain over plains
                if background.shape[:2] == sprite_to_draw.shape[:2]:
                    composited = composite_sprite(background, sprite_to_draw)
                    map_image[draw_y_start:draw_y_end, draw_x_start:draw_x_end] = composited
    
    # Render units if provided (from top to bottom, so lower units draw on top)
    if units_file and Path(units_file).exists():
        with open(units_file, 'r') as f:
            units = json.load(f)
        
        # Sort units by y-coordinate (top to bottom) so lower units render last
        units_sorted = sorted(units, key=lambda u: u['y'])
        
        print(f"Rendering {len(units)} units...")
        for unit in units_sorted:
            # Convert pixel to grid coordinates
            grid_x = unit['x'] // TILE_SIZE
            grid_y = unit['y'] // TILE_SIZE
            
            # Get canonical unit name
            canonical_name = mapper.map_unit(unit['army'], unit['unit'])
            
            # Get sprite
            sprite_name = UNIT_SPRITES.get(canonical_name)
            
            if sprite_name and 0 <= grid_y < H and 0 <= grid_x < W:
                # Load unit sprite with alpha channel
                unit_sprite_rgba = load_sprite(sprite_name, preserve_alpha=True)
                sprite_h, sprite_w = unit_sprite_rgba.shape[:2]
                
                # Position sprite - align bottom-left corner to tile position
                y_end = (grid_y + 1) * TILE_SIZE
                y_start = y_end - sprite_h
                x_start = grid_x * TILE_SIZE
                x_end = x_start + sprite_w
                
                # Clip to image bounds
                sprite_to_draw = unit_sprite_rgba
                draw_y_start = y_start
                draw_y_end = y_end
                draw_x_start = x_start
                draw_x_end = x_end
                
                if y_start < 0:
                    sprite_to_draw = sprite_to_draw[-y_start:, :]
                    draw_y_start = 0
                if x_end > output_width:
                    sprite_to_draw = sprite_to_draw[:, :output_width - x_start]
                    draw_x_end = output_width
                if y_end > output_height:
                    sprite_to_draw = sprite_to_draw[:output_height - y_start, :]
                    draw_y_end = output_height
                if x_start < 0:
                    sprite_to_draw = sprite_to_draw[:, -x_start:]
                    draw_x_start = 0
                
                # Get the background terrain
                background = map_image[draw_y_start:draw_y_end, draw_x_start:draw_x_end]
                
                # Composite unit over terrain
                if background.shape[:2] == sprite_to_draw.shape[:2]:
                    composited = composite_sprite(background, sprite_to_draw)
                    map_image[draw_y_start:draw_y_end, draw_x_start:draw_x_end] = composited
    
    # Convert to PIL Image and save/show
    result_image = Image.fromarray(map_image)
    
    if output_file:
        result_image.save(output_file)
        print(f"✓ Saved sprite-based visualization to: {output_file}")
    else:
        result_image.show()
    
    return result_image


if __name__ == '__main__':
    # Visualize the example map
    terrain_file = 'data/raw/Brush With Death_56354.txt'
    units_file = 'data/raw/Brush With Death_56354_units.json'
    output_file = 'data/raw/Brush_With_Death_sprites.png'
    
    if Path(terrain_file).exists():
        if not SPRITE_DIR.exists() or not list(SPRITE_DIR.glob('*.gif')):
            print("Sprites not found! Run download_sprites.py first.")
        else:
            print("Creating sprite-based map visualization...")
            visualize_map_with_sprites(terrain_file, units_file, output_file)
    else:
        print(f"Terrain file not found: {terrain_file}")
        print("Run test_scraper.py first to download the map.")
