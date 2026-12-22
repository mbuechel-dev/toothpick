"""
Build cycling routes using various routing engines.
"""

import geopandas as gpd
from typing import List, Tuple

from .routers.osrm import build_route_osrm
from .routers.brouter import build_route_brouter


def build_route(
    waypoints: List[Tuple[float, float]], 
    routing_engine: str = "brouter",
    osrm_server: str = "https://router.project-osrm.org",
    brouter_server: str = "https://brouter.de/brouter",
    profile: str = "trekking",
    verbose: bool = False
) -> gpd.GeoDataFrame:
    """
    Build a cycling route from waypoints using the specified routing engine.
    
    Args:
        waypoints: List of (lon, lat) tuples
        routing_engine: Engine to use - "brouter" (recommended) or "osrm"
        osrm_server: OSRM server URL (used if routing_engine="osrm")
        brouter_server: BRouter server URL (used if routing_engine="brouter")
        profile: Routing profile
            - BRouter: "trekking", "safety", "fastbike", etc.
            - OSRM: "bike", "cycling", "bicycle"
        verbose: Enable verbose output
        
    Returns:
        GeoDataFrame containing the route geometry
        
    Raises:
        ValueError: If routing_engine is invalid
        RuntimeError: If routing fails
    """
    if routing_engine.lower() == "brouter":
        return build_route_brouter(
            waypoints=waypoints,
            brouter_server=brouter_server,
            profile=profile,
            verbose=verbose
        )
    elif routing_engine.lower() == "osrm":
        return build_route_osrm(
            waypoints=waypoints,
            osrm_server=osrm_server,
            profile=profile,
            verbose=verbose
        )
    else:
        raise ValueError(
            f"Unknown routing engine: {routing_engine}. "
            f"Supported engines: 'brouter' (recommended), 'osrm'"
        )
