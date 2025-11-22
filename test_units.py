"""Test script to download units from a map and verify the parser works."""

import sys
sys.path.append('src')

from scraper import AWBWMapScraper
import json

# Test with the example map
scraper = AWBWMapScraper(output_dir='data/raw')

# Download units from the example map (ID: 56354)
print("Testing unit download...")
filepath = scraper.download_map_units('56354', 'Brush With Death')

if filepath:
    print(f"✓ Successfully downloaded units to: {filepath}")
    
    # Read and display units
    with open(filepath, 'r') as f:
        units = json.load(f)
        
    print(f"\nFound {len(units)} pre-deployed units:")
    for i, unit in enumerate(units[:10]):  # Show first 10
        print(f"  {i+1}. {unit['army'].upper()} {unit['unit']} at ({unit['x']}, {unit['y']})")
    
    if len(units) > 10:
        print(f"  ... and {len(units) - 10} more")
else:
    print("✗ Failed to download units")
