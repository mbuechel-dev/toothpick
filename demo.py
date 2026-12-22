#!/usr/bin/env python3
"""
Demo script showing how to use toothpick programmatically (not via CLI)
"""

from pathlib import Path
from toothpick.route import build_route
from toothpick.corridor import create_corridor
from toothpick.hazards import extract_hazards
from toothpick.export import export_gpx, export_geojson


def main():
    print("Toothpick Programmatic Demo")
    print("=" * 60)
    
    # Define waypoints (Berlin example)
    waypoints = [
        (13.388860, 52.517037),  # Brandenburg Gate
        (13.397634, 52.529407),  # Berlin Hauptbahnhof
        (13.428555, 52.523219),  # Alexanderplatz
    ]
    
    print(f"\nWaypoints: {len(waypoints)}")
    for i, (lon, lat) in enumerate(waypoints, 1):
        print(f"  {i}. ({lon}, {lat})")
    
    # Step 1: Build route
    print("\n[1/5] Building route with OSRM...")
    route_gdf = build_route(waypoints, verbose=True)
    
    # Step 2: Create corridor
    corridor_width_km = 10
    print(f"\n[2/5] Creating {corridor_width_km} km corridor...")
    corridor_gdf = create_corridor(route_gdf, corridor_width_km * 1000, verbose=True)
    
    # Step 3: Extract hazards
    print("\n[3/5] Extracting hazards from OSM...")
    hazards_gdf = extract_hazards(corridor_gdf, speed_threshold=100, verbose=True)
    
    # Step 4: Export files
    output_dir = Path("output_demo")
    output_dir.mkdir(exist_ok=True)
    
    print("\n[4/5] Exporting GPX files...")
    export_gpx(route_gdf, output_dir / "demo_route.gpx", name="Demo Route", verbose=True)
    if len(hazards_gdf) > 0:
        export_gpx(hazards_gdf, output_dir / "demo_hazards.gpx", 
                  name="Demo Hazards", is_hazards=True, verbose=True)
    
    print("\n[5/5] Exporting GeoJSON files...")
    export_geojson(route_gdf, output_dir / "demo_route.geojson", verbose=True)
    if len(hazards_gdf) > 0:
        export_geojson(hazards_gdf, output_dir / "demo_hazards.geojson", 
                      is_hazards=True, verbose=True)
    export_geojson(corridor_gdf, output_dir / "demo_corridor.geojson", verbose=True)
    
    # Summary
    print("\n" + "=" * 60)
    print("✓ Demo complete!")
    print("=" * 60)
    print(f"Route length: {route_gdf['distance_m'].iloc[0]/1000:.2f} km")
    print(f"Hazards found: {len(hazards_gdf)}")
    print(f"Files saved to: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
