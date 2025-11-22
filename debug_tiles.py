"""Debug script to see what tile IDs are actually in the map."""

import numpy as np
import sys
sys.path.append('src')

from preprocessing import MapPreprocessor, TileMapper

# Load the map
mapper = TileMapper()
preprocessor = MapPreprocessor(mapper)

terrain_file = 'data/raw/Brush With Death_56354.txt'
raw_terrain = preprocessor.parse_map_file(terrain_file)

# Get unique tile IDs
unique_ids = np.unique(raw_terrain)

print(f"Unique tile IDs in map: {len(unique_ids)}")
print(f"IDs: {sorted(unique_ids.tolist())}")

# Check which ones are mapped
print("\nMapped tiles:")
for tid in sorted(unique_ids):
    canonical = mapper.map_tile(tid)
    print(f"  {tid}: {canonical}")
