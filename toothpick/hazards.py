"""
Extract and filter road hazards from OpenStreetMap
"""

import geopandas as gpd
import osmnx as ox
import pandas as pd
from shapely.geometry import LineString, MultiLineString
import warnings

try:
    from .config import HazardConfig
except ImportError:
    from config import HazardConfig


def extract_hazards(
    corridor_gdf: gpd.GeoDataFrame,
    config: 'HazardConfig' = None,
    speed_threshold: int = None,
    verbose: bool = False
) -> gpd.GeoDataFrame:
    """
    Extract hazardous road segments from OSM within the corridor.
    
    Hazards include:
    - Roads without dedicated cycling infrastructure
    - Tunnels
    - High-speed roads (≥ speed_threshold km/h)
    
    Args:
        corridor_gdf: GeoDataFrame containing the corridor polygon
        config: HazardConfig instance (if None, uses default)
        speed_threshold: Minimum speed (km/h) to flag as hazard (overrides config)
        verbose: Enable verbose output
        
    Returns:
        GeoDataFrame containing hazardous road segments with hazard_type column
    """
    # Suppress OSMnx warnings
    warnings.filterwarnings('ignore')
    
    # Create default config if not provided
    if config is None:
        custom_config = {}
        if speed_threshold is not None:
            custom_config['speed_threshold_kmh'] = speed_threshold
        config = HazardConfig(preset='default', custom_config=custom_config)
    
    polygon = corridor_gdf.geometry.iloc[0]
    
    if verbose:
        print("Downloading road data from OpenStreetMap...")
        print("(This may take several minutes for large areas)")
        preset_name = config.get('_preset', 'custom')
        print(f"Using '{preset_name}' hazard detection profile")
        print(f"Speed threshold: {config['speed_threshold_kmh']} km/h")
    
    try:
        # Download all highway data within the polygon
        tags = {"highway": True}
        
        # Try newer OSMnx API first, fall back to older version
        try:
            roads = ox.features_from_polygon(polygon, tags)
        except AttributeError:
            # Fallback for older OSMnx versions
            roads = ox.geometries_from_polygon(polygon, tags)
        
        if verbose:
            print(f"Downloaded {len(roads)} road features")
        
        # Filter to only LineString and MultiLineString (ways, not nodes/areas)
        roads = roads[roads.geometry.type.isin(["LineString", "MultiLineString"])].copy()
        
        if len(roads) == 0:
            if verbose:
                print("No road segments found in corridor")
            return gpd.GeoDataFrame(columns=['geometry', 'hazard_type'], crs="EPSG:4326")
        
        if verbose:
            print(f"Analyzing {len(roads)} road segments...")
        
        # Apply hazard detection based on configuration
        hazard_mask = roads.apply(lambda row: _is_hazard(row, config), axis=1)
        hazards = roads[hazard_mask].copy()
        
        if len(hazards) == 0:
            if verbose:
                print("✓ No hazards found (route looks safe!)")
            return gpd.GeoDataFrame(columns=['geometry', 'hazard_type'], crs="EPSG:4326")
        
        # Add hazard type classification
        hazards['hazard_type'] = hazards.apply(lambda row: _classify_hazard(row, config), axis=1)
        
        # Clip to corridor boundary for accuracy
        hazards = gpd.clip(hazards, corridor_gdf)
        
        # Add descriptive information
        keep_cols = ['geometry', 'hazard_type']
        optional_cols = ['name', 'highway', 'maxspeed', 'ref', 'tunnel', 'bridge']
        for col in optional_cols:
            if col in hazards.columns:
                keep_cols.append(col)
        
        hazards = hazards[keep_cols].copy()
        
        # Add color styling for visualization
        color_map = {
            'tunnel': '#ff0000',              # Red
            'high_speed': '#ff6600',          # Orange-red
            'no_cycling_infrastructure': '#ff9900',  # Orange
            'prohibited': '#cc0000'           # Dark red
        }
        hazards['stroke'] = hazards['hazard_type'].map(color_map).fillna('#ff9900')
        hazards['stroke-width'] = 3
        
        if verbose:
            print(f"✓ Found {len(hazards)} hazardous segments:")
            counts = hazards['hazard_type'].value_counts()
            for htype, count in counts.items():
                print(f"  - {htype}: {count}")
        
        return hazards
        
    except Exception as e:
        raise RuntimeError(f"Failed to extract hazards from OSM: {e}")


def _is_hazard(road: pd.Series, config: HazardConfig) -> bool:
    """Determine if a road segment is a hazard based on configuration."""
    
    highway_type = road.get("highway", "")
    if not highway_type:
        return False
    
    # Skip if inherently safe road type
    if config.is_safe_road_type(highway_type):
        return False
    
    # Check for explicit danger indicators
    if config.has_danger_indicator(road):
        return True
    
    # Check for tunnels
    if config["always_flag_tunnels"] and road.get("tunnel") == "yes":
        return True
    
    # Check for high speed
    maxspeed = road.get("maxspeed", "")
    if maxspeed:
        # Extract numeric speed
        import re
        match = re.search(r'(\d+)', str(maxspeed))
        if match:
            speed = int(match.group(1))
            if speed >= config["speed_threshold_kmh"]:
                return True
    
    # Check if road type requires cycling infrastructure
    if config.requires_infra(highway_type):
        # It's a hazard unless it has acceptable infrastructure or safety indicators
        if not config.has_acceptable_infra(road) and not config.has_safety_indicator(road):
            return True
    
    return False


def _classify_hazard(road: pd.Series, config: HazardConfig) -> str:
    """Classify the type of hazard."""
    
    # Priority order: tunnel > prohibited > high_speed > no_infrastructure
    if config["always_flag_tunnels"] and road.get("tunnel") == "yes":
        return "tunnel"
    
    if config.has_danger_indicator(road):
        return "prohibited"
    
    maxspeed = road.get("maxspeed", "")
    if maxspeed:
        import re
        match = re.search(r'(\d+)', str(maxspeed))
        if match:
            speed = int(match.group(1))
            if speed >= config["speed_threshold_kmh"]:
                return "high_speed"
    
    return "no_cycling_infrastructure"
