"""
Route validation - check if the route itself uses hazardous roads
"""

import geopandas as gpd
import osmnx as ox
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points
import warnings

try:
    from .config import HazardConfig
except ImportError:
    from config import HazardConfig


def validate_route(
    route_gdf: gpd.GeoDataFrame,
    config: 'HazardConfig',
    verbose: bool = False
) -> dict:
    """
    Validate if the route itself uses hazardous roads.
    
    Args:
        route_gdf: GeoDataFrame containing the route
        config: HazardConfig instance
        verbose: Enable verbose output
        
    Returns:
        Dictionary with validation results:
        {
            'is_safe': bool,
            'hazards_on_route': GeoDataFrame,
            'warnings': list of warning messages,
            'statistics': dict with counts
        }
    """
    warnings.filterwarnings('ignore')
    
    if verbose:
        print("\n[Validating Route Safety]")
        print("Checking if the route itself uses hazardous roads...")
    
    route_line = route_gdf.geometry.iloc[0]
    
    # Buffer the route by 50m to catch roads the route uses
    route_utm = route_gdf.to_crs("EPSG:32632")  # Use UTM for accurate buffering
    route_buffer = route_utm.buffer(50)  # 50 meter buffer
    route_buffer_wgs84 = route_buffer.to_crs("EPSG:4326")
    
    try:
        # Download roads that the route actually uses
        tags = {"highway": True}
        
        try:
            roads = ox.features_from_polygon(route_buffer_wgs84.iloc[0], tags)
        except AttributeError:
            roads = ox.geometries_from_polygon(route_buffer_wgs84.iloc[0], tags)
        
        # Keep only LineStrings
        roads = roads[roads.geometry.type.isin(["LineString", "MultiLineString"])].copy()
        
        if len(roads) == 0:
            return {
                'is_safe': True,
                'hazards_on_route': gpd.GeoDataFrame(),
                'warnings': [],
                'statistics': {}
            }
        
        # Check each road segment for hazards
        hazard_list = []
        warning_messages = []
        
        for idx, road in roads.iterrows():
            highway_type = road.get('highway', '')
            
            # Check for motorways and trunks (definite hazards)
            if highway_type in ['motorway', 'motorway_link', 'trunk', 'trunk_link']:
                hazard_list.append({
                    'geometry': road.geometry,
                    'highway': highway_type,
                    'name': road.get('name', 'Unnamed'),
                    'hazard_type': 'motorway/trunk',
                    'severity': 'HIGH'
                })
                warning_messages.append(
                    f"⚠️  Route uses {highway_type}: {road.get('name', 'unnamed road')}"
                )
            
            # Check for high-speed roads
            maxspeed = road.get('maxspeed', '')
            if maxspeed:
                import re
                match = re.search(r'(\d+)', str(maxspeed))
                if match:
                    speed = int(match.group(1))
                    if speed >= config['speed_threshold_kmh']:
                        hazard_list.append({
                            'geometry': road.geometry,
                            'highway': highway_type,
                            'name': road.get('name', 'Unnamed'),
                            'maxspeed': maxspeed,
                            'hazard_type': 'high_speed',
                            'severity': 'MEDIUM'
                        })
                        warning_messages.append(
                            f"⚠️  Route uses high-speed road ({speed} km/h): {road.get('name', 'unnamed')}"
                        )
            
            # Check for tunnels
            if road.get('tunnel') == 'yes':
                hazard_list.append({
                    'geometry': road.geometry,
                    'highway': highway_type,
                    'name': road.get('name', 'Unnamed'),
                    'hazard_type': 'tunnel',
                    'severity': 'HIGH'
                })
                warning_messages.append(
                    f"⚠️  Route uses tunnel: {road.get('name', 'unnamed')}"
                )
        
        # Create GeoDataFrame of hazards on route
        if hazard_list:
            hazards_on_route = gpd.GeoDataFrame(hazard_list, crs="EPSG:4326")
        else:
            hazards_on_route = gpd.GeoDataFrame()
        
        # Statistics
        statistics = {
            'total_hazards': len(hazard_list),
            'high_severity': sum(1 for h in hazard_list if h.get('severity') == 'HIGH'),
            'medium_severity': sum(1 for h in hazard_list if h.get('severity') == 'MEDIUM'),
        }
        
        is_safe = len(hazard_list) == 0
        
        if verbose:
            if is_safe:
                print("✓ Route validation passed: No hazards detected on route")
            else:
                print(f"✗ Route validation failed: {len(hazard_list)} hazards found ON THE ROUTE")
                print("\nHazards detected:")
                for msg in warning_messages[:10]:  # Show first 10
                    print(f"  {msg}")
                if len(warning_messages) > 10:
                    print(f"  ... and {len(warning_messages) - 10} more")
        
        return {
            'is_safe': is_safe,
            'hazards_on_route': hazards_on_route,
            'warnings': warning_messages,
            'statistics': statistics
        }
        
    except Exception as e:
        if verbose:
            print(f"⚠️  Could not validate route: {e}")
        return {
            'is_safe': None,
            'hazards_on_route': gpd.GeoDataFrame(),
            'warnings': [f"Route validation failed: {e}"],
            'statistics': {}
        }
