"""
BRouter routing engine - designed by cyclists for cyclists.

BRouter provides excellent cycling routes that:
- Avoid motorways and busy roads
- Prefer cycleways and quiet roads
- Consider surface quality
- Respect elevation preferences
- Are optimized for touring, racing, or mountain biking

Public server: https://brouter.de/brouter
No API key required!
"""

import requests
import geopandas as gpd
from shapely.geometry import LineString
from typing import List, Tuple


# BRouter profile descriptions
BROUTER_PROFILES = {
    "safety": "Maximum safety - prefers bike paths, avoids all busy roads",
    "trekking": "Balanced touring - quiet roads, some hills OK (RECOMMENDED)",
    "trekking-ignore-cr": "Touring but ignores cycle routes",
    "trekking-steep": "Touring with steep hills allowed",
    "trekking-noferries": "Touring avoiding ferries",
    "fastbike": "Fast road cycling - paved roads, minimal stops",
    "fastbike-lowtraffic": "Fast cycling preferring quiet roads",
    "shortest": "Shortest distance (may use busy roads)",
    "moped": "For mopeds/e-bikes (allows more road types)",
}


def build_route_brouter(
    waypoints: List[Tuple[float, float]], 
    brouter_server: str = "https://brouter.de/brouter",
    profile: str = "trekking",
    verbose: bool = False
) -> gpd.GeoDataFrame:
    """
    Build a cycling route from waypoints using BRouter.
    
    BRouter is specifically designed for cycling and provides much better
    routes than OSRM, especially for avoiding highways and busy roads.
    
    Args:
        waypoints: List of (lon, lat) tuples
        brouter_server: BRouter server URL (default: public server)
        profile: Routing profile (see BROUTER_PROFILES for options)
        verbose: Enable verbose output
        
    Returns:
        GeoDataFrame containing the route geometry
        
    Raises:
        RuntimeError: If routing fails
        ValueError: If profile is invalid
    """
    # Validate profile
    if profile not in BROUTER_PROFILES:
        valid_profiles = ", ".join(BROUTER_PROFILES.keys())
        raise ValueError(
            f"Invalid BRouter profile: {profile}. "
            f"Valid options: {valid_profiles}"
        )
    
    # Format waypoints as pipe-separated lon,lat pairs
    lonlats = "|".join([f"{lon},{lat}" for lon, lat in waypoints])
    
    params = {
        "lonlats": lonlats,
        "profile": profile,
        "alternativeidx": 0,  # Use primary route (0), not alternative
        "format": "geojson"
    }
    
    if verbose:
        print(f"Requesting route from BRouter: {brouter_server}")
        print(f"Profile: {profile} - {BROUTER_PROFILES[profile]}")
        print(f"Waypoints: {len(waypoints)}")
    
    try:
        response = requests.get(brouter_server, params=params, timeout=60)
        response.raise_for_status()
        data = response.json()
        
        # Check if we got a valid response
        if "features" not in data or len(data["features"]) == 0:
            raise ValueError("BRouter returned no routes")
        
        feature = data["features"][0]
        
        # BRouter returns GeoJSON with detailed properties
        geometry = feature["geometry"]
        props = feature.get("properties", {})
        
        # Extract route information
        # BRouter returns track-length in meters, total-time in seconds
        distance_m = float(props.get("track-length", 0))
        duration_s = float(props.get("total-time", 0))
        
        # Also available: total-energy (kcal), filtered ascend/descend
        ascend_m = float(props.get("filtered ascend", 0))
        descend_m = float(props.get("filtered descend", 0))
        
        # Convert geometry to Shapely LineString
        coords = geometry["coordinates"]
        linestring = LineString(coords)
        
        # Create GeoDataFrame
        gdf = gpd.GeoDataFrame(
            {
                "distance_m": [distance_m],
                "duration_s": [duration_s],
                "ascend_m": [ascend_m],
                "descend_m": [descend_m],
                "routing_engine": ["brouter"],
                "routing_profile": [profile],
            },
            geometry=[linestring],
            crs="EPSG:4326"
        )
        
        if verbose:
            print(f"Route distance: {distance_m/1000:.2f} km")
            print(f"Route duration: {duration_s/3600:.2f} hours")
            print(f"Elevation: ↗ {ascend_m:.0f}m ↘ {descend_m:.0f}m")
            if ascend_m > 0:
                avg_speed = (distance_m / 1000) / (duration_s / 3600)
                print(f"Average speed: {avg_speed:.1f} km/h")
        
        return gdf
        
    except requests.RequestException as e:
        raise RuntimeError(
            f"Failed to connect to BRouter server: {e}\n"
            f"The public BRouter server may be temporarily unavailable. "
            f"Try again in a moment, or consider running a local instance."
        )
    except (KeyError, ValueError) as e:
        raise RuntimeError(f"Invalid BRouter response: {e}")


def list_brouter_profiles() -> dict:
    """
    Get dictionary of available BRouter profiles with descriptions.
    
    Returns:
        Dictionary mapping profile names to descriptions
    """
    return BROUTER_PROFILES.copy()


def get_profile_recommendation(distance_km: float, terrain: str = "mixed") -> str:
    """
    Get recommended BRouter profile based on route characteristics.
    
    Args:
        distance_km: Route distance in kilometers
        terrain: Terrain type - "flat", "hilly", "mixed"
        
    Returns:
        Recommended profile name
    """
    if distance_km < 20:
        return "safety"  # Short routes - prioritize safety
    elif distance_km > 100:
        if terrain == "hilly":
            return "trekking-steep"  # Long hilly routes
        else:
            return "trekking"  # Long touring routes
    elif terrain == "flat":
        return "fastbike-lowtraffic"  # Medium flat routes
    else:
        return "trekking"  # Default: balanced touring
