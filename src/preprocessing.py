"""
Tile mapping and normalization utilities for AWBW terrain data.

This module handles:
1. Canonicalizing rotational tile variants (e.g., 11 road types → 1 "Road" type)
2. Normalizing army-specific terrain (e.g., all P1 HQs → Orange Star HQ)
"""

import numpy as np
from typing import Dict, List, Tuple
import json
from pathlib import Path


class TileMapper:
    """Maps raw AWBW tile IDs to canonical tile types."""
    
    def __init__(self, mapping_file: str = None):
        """
        Initialize the tile mapper.
        
        Args:
            mapping_file: Optional JSON file with custom tile mappings
        """
        self.tile_to_canonical = {}
        self.canonical_to_id = {}
        self.canonical_tiles = []
        
        if mapping_file and Path(mapping_file).exists():
            self.load_mapping(mapping_file)
        else:
            self._create_default_mapping()
    
    def _create_default_mapping(self):
        """
        Create default tile mapping based on AWBW terrain map.
        
        Based on https://awbw.amarriner.com/terrain_map.php
        """
        # Define canonical tile types
        canonical_tiles = [
            # Terrain types
            "Plain",           # 0
            "Mountain",        # 1
            "Wood",            # 2
            "River",           # 3
            "Road",            # 4
            "Bridge",          # 5
            "Sea",             # 6
            "Shoal",           # 7
            "Reef",            # 8
            "Pipe",            # 9 - Regular pipes
            "Pipe_Seam",       # 10 - Pipe seams
            "Pipe_Rubble",     # 11 - Destroyed pipes
            "Silo",            # 12
            "City_Neutral",    # 13
            "Base_Neutral",    # 14
            "Airport_Neutral", # 15
            "Port_Neutral",    # 16
            "ComTower_Neutral",# 17
            "ComTower_P1",     # 18
            "ComTower_P2",     # 19
            "HQ_P1",           # 20 (Orange Star)
            "City_P1",         # 21
            "Base_P1",         # 22
            "Airport_P1",      # 23
            "Port_P1",         # 24
            "HQ_P2",           # 25 (Blue Moon)
            "City_P2",         # 26
            "Base_P2",         # 27
            "Airport_P2",      # 28
            "Port_P2",         # 29
            # Unit types (P1 = Orange Star, P2 = Blue Moon)
            "Infantry_P1",     # 30
            "Infantry_P2",     # 31
            "Mech_P1",         # 32
            "Mech_P2",         # 33
            "Recon_P1",        # 34
            "Recon_P2",        # 35
            "Tank_P1",         # 36
            "Tank_P2",         # 37
            "Mdtank_P1",       # 38
            "Mdtank_P2",       # 39
            "Apc_P1",          # 40
            "Apc_P2",          # 41
            "Artillery_P1",    # 42
            "Artillery_P2",    # 43
            "Rocket_P1",       # 44
            "Rocket_P2",       # 45
            "Missile_P1",      # 46
            "Missile_P2",      # 47
            "Empty",           # 48 (no unit on this tile)
        ]
        
        self.canonical_tiles = canonical_tiles
        
        # Create reverse mapping
        for i, tile in enumerate(canonical_tiles):
            self.canonical_to_id[tile] = i
        
        # Map raw tile IDs to canonical types
        # Based on official AWBW terrain map at https://awbw.amarriner.com/terrain_map.php
        self.tile_to_canonical = {
            1: "Plain",
            2: "Mountain",
            3: "Wood",
            # Rivers (4-14)
            4: "River", 5: "River", 6: "River", 7: "River",
            8: "River", 9: "River", 10: "River", 11: "River",
            12: "River", 13: "River", 14: "River",
            # Roads (15-25)
            15: "Road", 16: "Road", 17: "Road", 18: "Road",
            19: "Road", 20: "Road", 21: "Road", 22: "Road",
            23: "Road", 24: "Road", 25: "Road",
            # Bridges (26-27)
            26: "Bridge", 27: "Bridge",
            # Sea (28)
            28: "Sea",
            # Shoals (29-32)
            29: "Shoal", 30: "Shoal", 31: "Shoal", 32: "Shoal",
            # Reef (33)
            33: "Reef",
            # Neutral properties (34-37)
            34: "City_Neutral",
            35: "Base_Neutral",
            36: "Airport_Neutral",
            37: "Port_Neutral",
            # Orange Star (38-42) - P1
            38: "City_P1",
            39: "Base_P1",
            40: "Airport_P1",
            41: "Port_P1",
            42: "HQ_P1",
            # Blue Moon (43-47) - P2
            43: "City_P2",
            44: "Base_P2",
            45: "Airport_P2",
            46: "Port_P2",
            47: "HQ_P2",
            # Green Earth (48-52) - P1
            48: "City_P1",
            49: "Base_P1",
            50: "Airport_P1",
            51: "Port_P1",
            52: "HQ_P1",
            # Yellow Comet (53-57) - P2
            53: "City_P2",
            54: "Base_P2",
            55: "Airport_P2",
            56: "Port_P2",
            57: "HQ_P2",
            # Red Fire (81-85) - P2
            81: "City_P2",
            82: "Base_P2",
            83: "Airport_P2",
            84: "Port_P2",
            85: "HQ_P2",
            # Grey Sky (86-90) - P2
            86: "City_P2",
            87: "Base_P2",
            88: "Airport_P2",
            89: "Port_P2",
            90: "HQ_P2",
            # Black Hole (91-95) - P1
            91: "City_P1",
            92: "Base_P1",
            93: "Airport_P1",
            94: "Port_P1",
            95: "HQ_P1",
            # Brown Desert (96-100) - P1
            96: "City_P1",
            97: "Base_P1",
            98: "Airport_P1",
            99: "Port_P1",
            100: "HQ_P1",
            # Pipes (101-110)
            101: "Pipe", 102: "Pipe", 103: "Pipe", 104: "Pipe",
            105: "Pipe", 106: "Pipe", 107: "Pipe", 108: "Pipe",
            109: "Pipe", 110: "Pipe",
            # Missile Silos (111-112)
            111: "Silo", 112: "Silo",
            # Pipe Seams (113-114)
            113: "Pipe_Seam", 114: "Pipe_Seam",
            # Pipe Rubble (115-116)
            115: "Pipe_Rubble", 116: "Pipe_Rubble",
            # Amber Blossom (117-121) - P1
            117: "Airport_P1", 118: "Base_P1", 119: "City_P1",
            120: "HQ_P1", 121: "Port_P1",
            # Jade Sun (122-126) - P2
            122: "Airport_P2", 123: "Base_P2", 124: "City_P2",
            125: "HQ_P2", 126: "Port_P2",
            # Com Towers (127-137)
            127: "ComTower_P1", 128: "ComTower_P1", 129: "ComTower_P2",
            130: "ComTower_P1", 131: "ComTower_P1", 132: "ComTower_P2",
            133: "ComTower_Neutral", 134: "ComTower_P1", 135: "ComTower_P2",
            136: "ComTower_P2", 137: "ComTower_P2",
            # Labs (138-148) - Treat as neutral cities
            138: "City_Neutral", 139: "City_Neutral", 140: "City_Neutral",
            141: "City_Neutral", 142: "City_Neutral", 143: "City_Neutral",
            144: "City_Neutral", 145: "City_Neutral", 146: "City_Neutral",
            147: "City_Neutral", 148: "City_Neutral",
            # Cobalt Ice (149-155) - P2
            149: "Airport_P2", 150: "Base_P2", 151: "City_P2",
            152: "ComTower_P2", 153: "HQ_P2", 154: "City_Neutral",
            155: "Port_P2",
            # Pink Cosmos (156-162) - P1
            156: "Airport_P1", 157: "Base_P1", 158: "City_P1",
            159: "ComTower_P1", 160: "HQ_P1", 161: "City_Neutral",
            162: "Port_P1",
            # Teal Galaxy (163-169) - P1
            163: "Airport_P1", 164: "Base_P1", 165: "City_P1",
            166: "ComTower_P1", 167: "HQ_P1", 168: "City_Neutral",
            169: "Port_P1",
            # Purple Lightning (170-176) - P2
            170: "Airport_P2", 171: "Base_P2", 172: "City_P2",
            173: "ComTower_P2", 174: "HQ_P2", 175: "City_Neutral",
            176: "Port_P2",
            # Acid Rain (181-187) - P1
            181: "Airport_P1", 182: "Base_P1", 183: "City_P1",
            184: "ComTower_P1", 185: "HQ_P1", 186: "City_Neutral",
            187: "Port_P1",
            # White Nova (188-194) - P2
            188: "Airport_P2", 189: "Base_P2", 190: "City_P2",
            191: "ComTower_P2", 192: "HQ_P2", 193: "City_Neutral",
            194: "Port_P2",
            # Teleporter (195)
            195: "Plain",
            # Azure Asteroid (196-202) - P1
            196: "Airport_P1", 197: "Base_P1", 198: "City_P1",
            199: "ComTower_P1", 200: "HQ_P1", 201: "City_Neutral",
            202: "Port_P1",
            # Noir Eclipse (203-209) - P2
            203: "Airport_P2", 204: "Base_P2", 205: "City_P2",
            206: "ComTower_P2", 207: "HQ_P2", 208: "City_Neutral",
            209: "Port_P2",
            # Silver Claw (210-216) - P1
            210: "Airport_P1", 211: "Base_P1", 212: "City_P1",
            213: "ComTower_P1", 214: "HQ_P1", 215: "City_Neutral",
            216: "Port_P1",
            # Umber Wilds (217-223) - P2
            217: "Airport_P2", 218: "Base_P2", 219: "City_P2",
            220: "ComTower_P2", 221: "HQ_P2", 222: "City_Neutral",
            223: "Port_P2",
        }
        
        # Army code to player mapping (for unit normalization)
        self.army_to_player = {
            'os': 'P1', 'bm': 'P2',  # Orange Star, Blue Moon
            'ge': 'P1', 'yc': 'P2',  # Green Earth, Yellow Comet
            'bh': 'P1', 'rf': 'P2',  # Black Hole, Red Fire
            'gs': 'P2', 'bd': 'P1',  # Grey Sky (P2!), Brown Desert
            'ab': 'P1', 'js': 'P2',  # Amber Blaze, Jade Sun
            'pc': 'P1', 'ci': 'P2',  # Pink Cosmos, Cobalt Ice
            'tg': 'P1', 'pl': 'P2',  # Teal Galaxy, Purple Lightning
            'ar': 'P1', 'wn': 'P2',  # Acid Rain, White Nova
            'az': 'P1', 'ne': 'P2',  # Azure Asteroid, Noir Eclipse
            'sc': 'P1', 'uw': 'P2',  # Silver Claw, Umber Wilds
        }
    
    def map_unit(self, army_code: str, unit_type: str) -> str:
        """
        Map a unit (army + type) to canonical unit name.
        
        Args:
            army_code: Two-letter army code (e.g., 'pc', 'gs')
            unit_type: Unit type (e.g., 'infantry', 'tank')
            
        Returns:
            Canonical unit name (e.g., 'Infantry_P1')
        """
        # Normalize army to P1 or P2
        player = self.army_to_player.get(army_code.lower(), 'P1')
        
        # Capitalize unit type
        unit_canonical = unit_type.capitalize()
        
        return f"{unit_canonical}_{player}"
    
    def map_tile(self, tile_id: int) -> str:
        """
        Map a raw tile ID to its canonical type.
        
        Args:
            tile_id: Raw AWBW tile ID
            
        Returns:
            Canonical tile name
        """
        return self.tile_to_canonical.get(tile_id, f"Unknown_{tile_id}")
    
    def get_canonical_id(self, canonical_name: str) -> int:
        """Get the canonical ID for a tile name."""
        return self.canonical_to_id.get(canonical_name, -1)
    
    def save_mapping(self, filepath: str):
        """Save the current mapping to a JSON file."""
        data = {
            'canonical_tiles': self.canonical_tiles,
            'tile_to_canonical': {str(k): v for k, v in self.tile_to_canonical.items()},
            'canonical_to_id': self.canonical_to_id
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_mapping(self, filepath: str):
        """Load mapping from a JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        self.canonical_tiles = data['canonical_tiles']
        self.tile_to_canonical = {int(k): v for k, v in data['tile_to_canonical'].items()}
        self.canonical_to_id = data['canonical_to_id']


class MapPreprocessor:
    """Preprocesses raw map data into tensors."""
    
    def __init__(self, tile_mapper: TileMapper):
        """
        Initialize the preprocessor.
        
        Args:
            tile_mapper: TileMapper instance for canonicalization
        """
        self.tile_mapper = tile_mapper
        self.num_channels = len(tile_mapper.canonical_tiles)
    
    def parse_map_file(self, filepath: str) -> np.ndarray:
        """
        Parse a map file into a 2D array of tile IDs.
        
        Args:
            filepath: Path to the map text file
            
        Returns:
            2D numpy array of tile IDs
        """
        with open(filepath, 'r') as f:
            lines = f.readlines()
        
        # Parse CSV data
        map_data = []
        for line in lines:
            line = line.strip()
            if line:
                row = [int(x) for x in line.split(',') if x.strip()]
                if row:  # Only add non-empty rows
                    map_data.append(row)
        
        return np.array(map_data, dtype=np.int32)
    
    def to_one_hot(self, map_array: np.ndarray) -> np.ndarray:
        """
        Convert map array to one-hot encoded tensor.
        
        Args:
            map_array: 2D array of canonical tile IDs
            
        Returns:
            3D array (C, H, W) with one-hot encoding
        """
        H, W = map_array.shape
        one_hot = np.zeros((self.num_channels, H, W), dtype=np.float32)
        
        for i in range(H):
            for j in range(W):
                tile_id = map_array[i, j]
                if 0 <= tile_id < self.num_channels:
                    one_hot[tile_id, i, j] = 1.0
        
        return one_hot
    
    def canonicalize_map(self, map_array: np.ndarray) -> np.ndarray:
        """
        Convert raw tile IDs to canonical IDs.
        
        Args:
            map_array: 2D array of raw AWBW tile IDs
            
        Returns:
            2D array of canonical tile IDs
        """
        H, W = map_array.shape
        canonical = np.zeros((H, W), dtype=np.int32)
        
        for i in range(H):
            for j in range(W):
                raw_id = map_array[i, j]
                canonical_name = self.tile_mapper.map_tile(raw_id)
                canonical_id = self.tile_mapper.get_canonical_id(canonical_name)
                canonical[i, j] = canonical_id if canonical_id >= 0 else 0
        
        return canonical
    
    def parse_units_file(self, filepath: str) -> List[Dict]:
        """
        Parse a units JSON file.
        
        Args:
            filepath: Path to the units JSON file
            
        Returns:
            List of unit dictionaries
        """
        with open(filepath, 'r') as f:
            units = json.load(f)
        return units
    
    def units_to_grid(self, units: List[Dict], grid_shape: Tuple[int, int], tile_size: int = 16) -> np.ndarray:
        """
        Convert unit positions to a 2D grid of canonical unit IDs.
        
        Args:
            units: List of unit dictionaries from JSON
            grid_shape: (H, W) shape of the terrain grid
            tile_size: Pixel size of each tile (default 16 for AWBW)
            
        Returns:
            2D array of canonical unit IDs (same shape as terrain)
        """
        H, W = grid_shape
        unit_grid = np.zeros((H, W), dtype=np.int32)
        
        # Get the "Empty" canonical ID for tiles with no units
        empty_id = self.tile_mapper.get_canonical_id("Empty")
        unit_grid.fill(empty_id)
        
        for unit in units:
            # Convert pixel coordinates to grid coordinates
            grid_x = unit['x'] // tile_size
            grid_y = unit['y'] // tile_size
            
            # Check bounds
            if 0 <= grid_y < H and 0 <= grid_x < W:
                # Get canonical unit name
                canonical_name = self.tile_mapper.map_unit(unit['army'], unit['unit'])
                canonical_id = self.tile_mapper.get_canonical_id(canonical_name)
                
                if canonical_id >= 0:
                    unit_grid[grid_y, grid_x] = canonical_id
        
        return unit_grid
    
    def merge_terrain_and_units(self, terrain_tensor: np.ndarray, units_tensor: np.ndarray) -> np.ndarray:
        """
        Merge terrain and unit tensors into a single multi-channel tensor.
        
        Args:
            terrain_tensor: One-hot terrain tensor (C_terrain, H, W)
            units_tensor: One-hot units tensor (C_units, H, W)
            
        Returns:
            Combined tensor (C_terrain + C_units, H, W)
        """
        return np.concatenate([terrain_tensor, units_tensor], axis=0)
    
    def check_symmetry(self, map_array: np.ndarray) -> bool:
        """
        Check if a map has 180° rotational symmetry.
        
        Args:
            map_array: 2D array of tile IDs
            
        Returns:
            True if map is rotationally symmetric
        """
        rotated = np.rot90(map_array, k=2)
        return np.array_equal(map_array, rotated)
    
    def process_map(self, terrain_filepath: str, units_filepath: str = None) -> Tuple[np.ndarray, Dict]:
        """
        Full preprocessing pipeline for a single map (terrain + units).
        
        Args:
            terrain_filepath: Path to terrain CSV file
            units_filepath: Optional path to units JSON file
            
        Returns:
            Tuple of (one-hot tensor, metadata dict)
        """
        # Parse terrain file
        raw_terrain = self.parse_map_file(terrain_filepath)
        
        # Canonicalize terrain tiles
        canonical_terrain = self.canonicalize_map(raw_terrain)
        
        # Convert terrain to one-hot
        terrain_one_hot = self.to_one_hot(canonical_terrain)
        
        # Process units if provided
        if units_filepath and Path(units_filepath).exists():
            units = self.parse_units_file(units_filepath)
            unit_grid = self.units_to_grid(units, raw_terrain.shape)
            units_one_hot = self.to_one_hot(unit_grid)
            
            # Merge terrain and units
            combined_tensor = self.merge_terrain_and_units(terrain_one_hot, units_one_hot)
        else:
            combined_tensor = terrain_one_hot
        
        # Check symmetry (on terrain only)
        is_symmetric = self.check_symmetry(canonical_terrain)
        
        metadata = {
            'terrain_filepath': terrain_filepath,
            'units_filepath': units_filepath,
            'shape': raw_terrain.shape,
            'is_symmetric': is_symmetric,
            'num_terrain_channels': terrain_one_hot.shape[0],
            'num_total_channels': combined_tensor.shape[0],
            'has_units': units_filepath is not None
        }
        
        return combined_tensor, metadata


if __name__ == '__main__':
    # Test the preprocessor
    mapper = TileMapper()
    preprocessor = MapPreprocessor(mapper)
    
    # Test with the example map
    terrain_file = 'data/raw/Brush With Death_56354.txt'
    units_file = 'data/raw/Brush With Death_56354_units.json'
    
    if Path(terrain_file).exists():
        print("Testing preprocessor with terrain + units...")
        
        # Test with units
        if Path(units_file).exists():
            tensor, metadata = preprocessor.process_map(terrain_file, units_file)
            print(f"\nWith Units:")
            print(f"  Terrain shape: {metadata['shape']}")
            print(f"  Terrain channels: {metadata['num_terrain_channels']}")
            print(f"  Total channels: {metadata['num_total_channels']}")
            print(f"  Tensor shape: {tensor.shape}")
            print(f"  Is symmetric: {metadata['is_symmetric']}")
        else:
            print(f"Units file not found: {units_file}")
            
        # Test terrain only
        tensor, metadata = preprocessor.process_map(terrain_file)
        print(f"\nTerrain Only:")
        print(f"  Map shape: {metadata['shape']}")
        print(f"  Tensor shape: {tensor.shape}")
        print(f"  Is symmetric: {metadata['is_symmetric']}")
    else:
        print(f"Test file not found: {terrain_file}")
