"""
Create corridor (buffer) around cycling routes
"""

import geopandas as gpd
from pyproj import CRS
from geopy.distance import geodesic


def estimate_utm_crs(gdf: gpd.GeoDataFrame) -> str:
    """
    Estimate the appropriate UTM CRS for a geometry based on its centroid.
    
    Args:
        gdf: GeoDataFrame in WGS84
        
    Returns:
        EPSG code as string (e.g., "EPSG:32633")
    """
    # Get centroid of the geometry
    centroid = gdf.geometry.unary_union.centroid
    lon, lat = centroid.x, centroid.y
    
    # Calculate UTM zone
    utm_zone = int((lon + 180) / 6) + 1
    
    # Determine hemisphere (north or south)
    if lat >= 0:
        epsg_code = 32600 + utm_zone  # Northern hemisphere
    else:
        epsg_code = 32700 + utm_zone  # Southern hemisphere
    
    return f"EPSG:{epsg_code}"


def create_corridor(
    route_gdf: gpd.GeoDataFrame,
    buffer_distance_m: float,
    verbose: bool = False
) -> gpd.GeoDataFrame:
    """
    Create a corridor (buffer) around a route.
    
    Args:
        route_gdf: GeoDataFrame containing the route (in WGS84)
        buffer_distance_m: Buffer distance in meters
        verbose: Enable verbose output
        
    Returns:
        GeoDataFrame containing the buffered corridor (in WGS84)
    """
    if verbose:
        print(f"Creating buffer of {buffer_distance_m/1000:.1f} km...")
    
    # Estimate appropriate UTM CRS for the route
    utm_crs = estimate_utm_crs(route_gdf)
    
    if verbose:
        print(f"Using projection: {utm_crs}")
    
    # Reproject to UTM for accurate buffering
    route_utm = route_gdf.to_crs(utm_crs)
    
    # Create buffer
    corridor_utm = route_utm.copy()
    corridor_utm['geometry'] = route_utm.geometry.buffer(buffer_distance_m)
    
    # Reproject back to WGS84
    corridor_wgs84 = corridor_utm.to_crs("EPSG:4326")
    
    # Simplify to reduce complexity (tolerance in degrees, ~100m)
    corridor_wgs84['geometry'] = corridor_wgs84.geometry.simplify(
        tolerance=0.001, 
        preserve_topology=True
    )
    
    if verbose:
        area_km2 = corridor_utm.geometry.area.sum() / 1_000_000
        print(f"Corridor area: {area_km2:.2f} km²")
    
    return corridor_wgs84
