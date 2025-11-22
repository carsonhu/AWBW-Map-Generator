"""Test script to download a single map and verify the scraper works."""

import sys
sys.path.append('src')

from scraper import AWBWMapScraper

# Test with the example map
scraper = AWBWMapScraper(output_dir='data/raw')

# Download the example map (ID: 56354)
print("Testing single map download...")
filepath = scraper.download_map_terrain('56354', 'Brush With Death')

if filepath:
    print(f"✓ Successfully downloaded map to: {filepath}")
    
    # Read and display first few lines
    with open(filepath, 'r') as f:
        lines = f.readlines()
        print(f"\nMap dimensions: {len(lines)} rows")
        print(f"First row length: {len(lines[0].split(','))} columns")
        print("\nFirst 3 rows:")
        for i, line in enumerate(lines[:3]):
            print(f"Row {i+1}: {line.strip()}")
else:
    print("✗ Failed to download map")
