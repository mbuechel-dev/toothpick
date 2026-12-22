"""
OSRM routing engine.
"""

import requests
import geopandas as gpd
from shapely.geometry import LineString
from typing import List, Tuple


def build_route_osrm(
    waypoints: List[Tuple[float, float]], 
    osrm_server: str = "https://router.project-osrm.org",
    profile: str = "bike",
    verbose: bool = False
) -> gpd.GeoDataFrame:
    """
    Build a cycling route from waypoints using OSRM.
    
    Args:
        waypoints: List of (lon, lat) tuples
        osrm_server: OSRM server URL
        profile: Routing profile (bike, cycling, bicycle)
        verbose: Enable verbose output
        
    Returns:
        GeoDataFrame containing the route geometry
    """
    # Build OSRM request URL
    coords_str = ";".join([f"{lon},{lat}" for lon, lat in waypoints])
    url = f"{osrm_server}/route/v1/{profile}/{coords_str}"
    
    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
        "annotations": "false"
    }
    
    if verbose:
        print(f"Requesting route from OSRM: {url}")
    
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") != "Ok":
            raise ValueError(f"OSRM error: {data.get('message', 'Unknown error')}")
        
        # Extract route geometry
        route_geom = data["routes"][0]["geometry"]
        
        # Convert to LineString
        coords = route_geom["coordinates"]
        linestring = LineString(coords)
        
        # Create GeoDataFrame
        gdf = gpd.GeoDataFrame(
            {
                "distance_m": [data["routes"][0]["distance"]],
                "duration_s": [data["routes"][0]["duration"]],
                "routing_engine": ["osrm"],
            },
            geometry=[linestring],
            crs="EPSG:4326"
        )
        
        if verbose:
            print(f"Route distance: {gdf['distance_m'].iloc[0]/1000:.2f} km")
            print(f"Route duration: {gdf['duration_s'].iloc[0]/3600:.2f} hours")
        
        return gdf
        
    except requests.RequestException as e:
        raise RuntimeError(f"Failed to connect to OSRM server: {e}")
    except (KeyError, IndexError) as e:
        raise RuntimeError(f"Invalid OSRM response format: {e}")
