"""
AWBW Map Scraper

Scrapes competitive 1v1 maps from AWBW based on rank filters.
"""

import requests
from bs4 import BeautifulSoup
import time
import os
from pathlib import Path
from typing import List, Dict, Optional
from tqdm import tqdm
import argparse


class AWBWMapScraper:
    """Scraper for AWBW competitive maps."""
    
    BASE_URL = "https://awbw.amarriner.com"
    SEARCH_URL = f"{BASE_URL}/searchmaps.php"
    
    def __init__(self, output_dir: str = "data/raw"):
        """
        Initialize the scraper.
        
        Args:
            output_dir: Directory to save downloaded maps
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AWBW-Map-Generator-Research/1.0'
        })
        
    def search_maps(
        self,
        ranks: List[str] = ['S', 'A', 'B'],
        max_players: int = 2,
        categories: List[str] = ['Standard'],
        page: int = 1
    ) -> List[Dict]:
        """
        Search for maps with given filters.
        
        Args:
            ranks: List of ranks to include (S, A, B, C)
            max_players: Maximum number of players (2 for 1v1)
            categories: Map categories (Standard, etc.)
            page: Page number for pagination
            
        Returns:
            List of map metadata dictionaries
        """
        # Build form data based on the search form
        form_data = {
            'maps_max_players': str(max_players),
            'maps_max_players_comparator': '=',
        }
        
        # Add rank checkboxes
        for rank in ranks:
            form_data[f'maps_{rank.lower()}_rank'] = 'on'
            
        # Add category checkboxes
        for category in categories:
            form_data[f'maps_{category.lower()}'] = 'on'
            
        try:
            response = self.session.post(self.SEARCH_URL, data=form_data)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            maps = self._parse_search_results(soup)
            
            return maps
            
        except requests.RequestException as e:
            print(f"Error searching maps: {e}")
            return []
    
    def _parse_search_results(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Parse search results page to extract map information.
        
        Args:
            soup: BeautifulSoup object of search results page
            
        Returns:
            List of map metadata
        """
        maps = []
        
        # Find all map links in the results
        # This will need to be adjusted based on actual HTML structure
        map_links = soup.find_all('a', href=lambda x: x and 'prevmaps.php?maps_id=' in x)
        
        for link in map_links:
            map_id = link['href'].split('maps_id=')[1].split('&')[0]
            map_name = link.get_text(strip=True)
            
            maps.append({
                'id': map_id,
                'name': map_name,
                'url': f"{self.BASE_URL}/prevmaps.php?maps_id={map_id}"
            })
            
        return maps
    
    def download_map_terrain(self, map_id: str, map_name: str) -> Optional[str]:
        """
        Download terrain data for a specific map.
        
        Args:
            map_id: AWBW map ID
            map_name: Map name for filename
            
        Returns:
            Path to saved file, or None if failed
        """
        # Direct download URL for raw terrain data (found via browser inspection)
        terrain_url = f"{self.BASE_URL}/text_map.php?maps_id={map_id}&download=txt"
        
        try:
            response = self.session.get(terrain_url)
            response.raise_for_status()
            
            # Sanitize filename
            safe_name = "".join(c for c in map_name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{safe_name}_{map_id}.txt"
            filepath = self.output_dir / filename
            
            # Save terrain data
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)
                
            return str(filepath)
            
        except requests.RequestException as e:
            print(f"Error downloading map {map_id}: {e}")
            return None
    
    def download_map_units(self, map_id: str, map_name: str) -> Optional[str]:
        """
        Download unit deployment data for a specific map.
        
        Args:
            map_id: AWBW map ID
            map_name: Map name for filename
            
        Returns:
            Path to saved JSON file with unit positions, or None if failed
        """
        # Map preview page contains unit data in HTML
        map_url = f"{self.BASE_URL}/prevmaps.php?maps_id={map_id}"
        
        try:
            response = self.session.get(map_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            units = self._parse_unit_positions(soup)
            
            # Sanitize filename
            safe_name = "".join(c for c in map_name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{safe_name}_{map_id}_units.json"
            filepath = self.output_dir / filename
            
            # Save unit data as JSON
            import json
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(units, f, indent=2)
                
            return str(filepath)
            
        except requests.RequestException as e:
            print(f"Error downloading units for map {map_id}: {e}")
            return None
    
    def _parse_unit_positions(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Parse unit positions from map preview HTML.
        
        The HTML contains <span> elements with unit images like:
        <span style="left:48; top:32; ..."><img src="terrain/aw2/pcinfantry.gif"></span>
        
        Args:
            soup: BeautifulSoup object of map preview page
            
        Returns:
            List of unit dictionaries with position and type
        """
        units = []
        
        # Find the gamemap div
        gamemap = soup.find('div', id='gamemap')
        if not gamemap:
            return units
        
        # Find all span elements with unit images
        for span in gamemap.find_all('span'):
            img = span.find('img')
            if not img or 'src' not in img.attrs:
                continue
            
            src = img['src']
            
            # Unit images are in format: terrain/aw1/[army][unit].gif or terrain/aw2/[army][unit].gif
            # e.g., pcinfantry.gif (Pink Cosmos Infantry), gsmissile.gif (Grey Sky Missile)
            # Exclude terrain tiles (city, base, hq, port, airport, tower, silo, pipe, etc.)
            if ('/aw1/' in src or '/aw2/' in src) and not any(x in src.lower() for x in ['city', 'base', 'hq', 'port', 'airport', 'tower', 'silo', 'pipe', 'seam']):
                # Extract filename
                filename = src.split('/')[-1].replace('.gif', '')
                
                # Parse position from style attribute
                style = span.get('style', '')
                left = top = None
                
                for part in style.split(';'):
                    if 'left:' in part:
                        left = int(part.split(':')[1].strip())
                    elif 'top:' in part:
                        top = int(part.split(':')[1].strip())
                
                if left is not None and top is not None and len(filename) >= 2:
                    # Extract army code (first 2 letters) and unit type
                    army_code = filename[:2]
                    unit_type = filename[2:]
                    
                    units.append({
                        'army': army_code,
                        'unit': unit_type,
                        'x': left,
                        'y': top,
                        'filename': filename
                    })
        
        return units
    
    def scrape_maps(
        self,
        ranks: List[str] = ['S', 'A', 'B'],
        max_maps: Optional[int] = None,
        delay: float = 1.0
    ) -> int:
        """
        Scrape maps with given filters.
        
        Args:
            ranks: Rank filters
            max_maps: Maximum number of maps to download (None for all)
            delay: Delay between requests in seconds
            
        Returns:
            Number of maps successfully downloaded
        """
        print(f"Searching for maps with ranks: {', '.join(ranks)}")
        maps = self.search_maps(ranks=ranks)
        
        if not maps:
            print("No maps found!")
            return 0
        
        print(f"Found {len(maps)} maps")
        
        if max_maps:
            maps = maps[:max_maps]
            print(f"Limiting to {max_maps} maps")
        
        downloaded = 0
        
        for map_info in tqdm(maps, desc="Downloading maps"):
            # Download terrain
            terrain_path = self.download_map_terrain(map_info['id'], map_info['name'])
            
            # Download units
            units_path = self.download_map_units(map_info['id'], map_info['name'])
            
            if terrain_path and units_path:
                downloaded += 1
                
            # Be respectful to the server
            time.sleep(delay)
        
        print(f"\nSuccessfully downloaded {downloaded}/{len(maps)} maps")
        return downloaded


def main():
    parser = argparse.ArgumentParser(description='Scrape AWBW competitive maps')
    parser.add_argument(
        '--ranks',
        nargs='+',
        default=['S', 'A', 'B'],
        choices=['S', 'A', 'B', 'C'],
        help='Map ranks to include'
    )
    parser.add_argument(
        '--max-maps',
        type=int,
        default=None,
        help='Maximum number of maps to download'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='data/raw',
        help='Output directory for downloaded maps'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between requests (seconds)'
    )
    
    args = parser.parse_args()
    
    scraper = AWBWMapScraper(output_dir=args.output_dir)
    scraper.scrape_maps(
        ranks=args.ranks,
        max_maps=args.max_maps,
        delay=args.delay
    )


if __name__ == '__main__':
    main()
