"""
Command-line interface for toothpick
"""

import click
import json
import sys
from pathlib import Path
from typing import List, Tuple

from .route import build_route
from .corridor import create_corridor
from .hazards import extract_hazards
from .export import export_gpx, export_geojson
from .config import HazardConfig
from .validation import validate_route


def parse_coordinates(coords_str: str) -> List[Tuple[float, float]]:
    """Parse coordinate string into list of (lon, lat) tuples.
    
    Supports formats:
    - "lon1,lat1 lon2,lat2 lon3,lat3"
    - "lon1,lat1;lon2,lat2;lon3,lat3"
    - JSON file path
    """
    # Check if it's a file path
    if coords_str.endswith('.json'):
        try:
            with open(coords_str, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [(float(c[0]), float(c[1])) for c in data]
        except Exception as e:
            raise click.BadParameter(f"Failed to parse JSON file: {e}")
    
    # Parse inline coordinates
    # Replace semicolons with spaces for consistency
    coords_str = coords_str.replace(';', ' ')
    
    try:
        coords = []
        for coord_pair in coords_str.split():
            lon, lat = coord_pair.split(',')
            coords.append((float(lon), float(lat)))
        
        if len(coords) < 2:
            raise click.BadParameter("At least 2 waypoints are required")
        
        return coords
    except ValueError as e:
        raise click.BadParameter(
            f"Invalid coordinate format. Use 'lon,lat lon,lat ...' or 'lon,lat;lon,lat;...': {e}"
        )


@click.command()
@click.argument('coordinates', type=str)
@click.option(
    '--output-dir', '-o',
    type=click.Path(),
    default='output',
    help='Output directory for generated files (default: output/)'
)
@click.option(
    '--corridor-width', '-w',
    type=float,
    default=100.0,
    help='Corridor width in kilometers (default: 100)'
)
@click.option(
    '--routing-engine', '-r',
    type=click.Choice(['brouter', 'osrm'], case_sensitive=False),
    default='brouter',
    help='Routing engine: brouter (recommended, avoids motorways) or osrm (default: brouter)'
)
@click.option(
    '--profile', '-p',
    type=str,
    default='trekking',
    help='Routing profile (BRouter: trekking/safety/fastbike; OSRM: bike/cycling)'
)
@click.option(
    '--osrm-server',
    type=str,
    default='https://router.project-osrm.org',
    help='OSRM server URL (default: https://router.project-osrm.org)'
)
@click.option(
    '--brouter-server',
    type=str,
    default='https://brouter.de/brouter',
    help='BRouter server URL (default: https://brouter.de/brouter)'
)
@click.option(
    '--hazard-preset',
    type=click.Choice(['default', 'relaxed', 'strict'], case_sensitive=False),
    default='default',
    help='Hazard detection preset: default (balanced), relaxed (experienced cyclists), strict (families)'
)
@click.option(
    '--hazard-config',
    type=click.Path(exists=True),
    help='Custom hazard configuration JSON file'
)
@click.option(
    '--speed-threshold',
    type=int,
    help='Override speed threshold (km/h)'
)
@click.option(
    '--route-name',
    type=str,
    default='cycling_route',
    help='Name for the route files (default: cycling_route)'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose output'
)
def main(coordinates, output_dir, corridor_width, routing_engine, profile, 
         osrm_server, brouter_server, hazard_preset, hazard_config, 
         speed_threshold, route_name, verbose):
    """
    Toothpick - Analyze cycling route hazards using BRouter/OSRM and OSM data.
    
    COORDINATES: GPS waypoints as 'lon,lat lon,lat ...' or path to JSON file
    
    Examples:
    
        \b
        # Route with BRouter (recommended - avoids motorways)
        toothpick "9.376,47.424 8.636,47.697" -w 10 -v
        
        \b
        # BRouter with safety profile (maximum bike path preference)
        toothpick waypoints.json --profile safety -w 10 -v
        
        \b
        # Compare OSRM vs BRouter
        toothpick waypoints.json --routing-engine osrm -v
        
        \b
        # Relaxed hazard detection for experienced cyclists
        toothpick waypoints.json --hazard-preset relaxed -v
        
        \b
        # Strict detection for family-friendly routes
        toothpick waypoints.json --hazard-preset strict -w 25 -v
    """
    try:
        # Parse coordinates
        if verbose:
            click.echo(f"Parsing coordinates: {coordinates}")
        waypoints = parse_coordinates(coordinates)
        if verbose:
            click.echo(f"✓ Parsed {len(waypoints)} waypoints")
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        if verbose:
            click.echo(f"✓ Output directory: {output_path.absolute()}")
        
        # Load hazard configuration early (needed for validation)
        if hazard_config:
            config = HazardConfig.from_file(Path(hazard_config))
            if verbose:
                click.echo(f"Using custom configuration from {hazard_config}")
        else:
            custom_overrides = {}
            if speed_threshold:
                custom_overrides["speed_threshold_kmh"] = speed_threshold
            config = HazardConfig(preset=hazard_preset, custom_config=custom_overrides)
            config.config["_preset"] = hazard_preset  # Store for display
        
        # Step 1: Build route with selected routing engine
        engine_name = routing_engine.upper()
        click.echo(f"\n[1/5] Building cycling route with {engine_name}...")
        
        if routing_engine.lower() == 'brouter' and verbose:
            from .routers.brouter import BROUTER_PROFILES
            if profile in BROUTER_PROFILES:
                click.echo(f"Profile: {profile} - {BROUTER_PROFILES[profile]}")
        
        route_gdf = build_route(
            waypoints=waypoints,
            routing_engine=routing_engine,
            osrm_server=osrm_server,
            brouter_server=brouter_server,
            profile=profile,
            verbose=verbose
        )
        
        if verbose:
            distance_km = route_gdf['distance_m'].iloc[0] / 1000
            click.echo(f"✓ Route built: {distance_km:.2f} km")
        
        # Step 2: Validate route safety
        click.echo("\n[2/5] Validating route safety...")
        engine_desc = "BRouter" if routing_engine.lower() == 'brouter' else "OSRM"
        click.echo(f"Checking if {engine_desc} routed you on hazardous roads...")
        validation_result = validate_route(route_gdf, config, verbose)
        
        if not validation_result['is_safe'] and validation_result['is_safe'] is not None:
            click.echo(click.style("\n⚠️  WARNING: ROUTE USES HAZARDOUS ROADS!", fg='red', bold=True))
            click.echo(click.style("="*60, fg='red'))
            
            stats = validation_result['statistics']
            if stats.get('high_severity', 0) > 0:
                click.echo(click.style(
                    f"HIGH SEVERITY: {stats['high_severity']} motorways/trunks/tunnels on route",
                    fg='red', bold=True
                ))
            if stats.get('medium_severity', 0) > 0:
                click.echo(click.style(
                    f"MEDIUM SEVERITY: {stats['medium_severity']} high-speed roads on route",
                    fg='yellow'
                ))
            
            # Show first few warnings
            for warning in validation_result['warnings'][:5]:
                click.echo(click.style(f"  {warning}", fg='yellow'))
            
            if len(validation_result['warnings']) > 5:
                click.echo(f"  ... and {len(validation_result['warnings']) - 5} more hazards")
            
            # Provide routing engine specific guidance
            if routing_engine.lower() == 'osrm':
                click.echo(click.style("\nWHY THIS HAPPENS:", fg='cyan', bold=True))
                click.echo("The public OSRM server's bike profile is not strict enough.")
                click.echo("It will route on highways if it thinks it's faster.")
                
                click.echo(click.style("\nSOLUTIONS:", fg='cyan', bold=True))
                click.echo("1. Use BRouter instead: --routing-engine brouter (recommended!)")
                click.echo("2. Add intermediate waypoints to force route away from highways")
                click.echo("3. Use a custom OSRM server with stricter bike profile")
                click.echo("4. Manually adjust route in gpx.studio after export")
            else:
                click.echo(click.style("\nNOTE:", fg='cyan', bold=True))
                click.echo("BRouter typically avoids motorways. These hazards may be:")
                click.echo("- Brief sections where no alternative exists")
                click.echo("- Roads just above your speed threshold")
                click.echo("- Consider using --profile safety for maximum avoidance")
            
            click.echo(click.style("="*60, fg='red'))
            
            # Ask if user wants to continue
            if not click.confirm("\nContinue with hazard analysis?", default=True):
                click.echo("Aborted.")
                sys.exit(0)
        elif validation_result['is_safe']:
            click.echo(click.style("✓ Route validation passed: Route avoids hazardous roads", fg='green'))
        
        # Step 3: Create corridor
        click.echo(f"\n[3/5] Creating {corridor_width} km corridor around route...")
        corridor_gdf = create_corridor(route_gdf, corridor_width * 1000, verbose)
        if verbose:
            area_km2 = corridor_gdf.to_crs("EPSG:32632").geometry.area.sum() / 1_000_000
            click.echo(f"✓ Corridor created: {area_km2:.2f} km²")
        
        # Step 4: Extract hazards from corridor
        click.echo("\n[4/5] Extracting road hazards from corridor...")
        click.echo("    (This may take a while for large corridors...)")
        
        hazards_gdf = extract_hazards(
            corridor_gdf, 
            config=config,
            verbose=verbose
        )
        if verbose:
            click.echo(f"✓ Found {len(hazards_gdf)} hazardous road segments")
            if len(hazards_gdf) > 0:
                hazard_types = hazards_gdf['hazard_type'].value_counts()
                for htype, count in hazard_types.items():
                    click.echo(f"  - {htype}: {count}")
        
        # Step 5: Export files
        click.echo("\n[5/5] Exporting files...")
        
        # Export GPX
        gpx_route_path = output_path / f"{route_name}.gpx"
        gpx_hazards_path = output_path / f"{route_name}_hazards.gpx"
        
        export_gpx(route_gdf, gpx_route_path, name=route_name, verbose=verbose)
        click.echo(f"✓ Route GPX: {gpx_route_path}")
        
        if len(hazards_gdf) > 0:
            export_gpx(hazards_gdf, gpx_hazards_path, name=f"{route_name} Hazards", 
                      is_hazards=True, verbose=verbose)
            click.echo(f"✓ Hazards GPX: {gpx_hazards_path}")
        
        # Export GeoJSON
        geojson_route_path = output_path / f"{route_name}.geojson"
        geojson_hazards_path = output_path / f"{route_name}_hazards.geojson"
        geojson_corridor_path = output_path / f"{route_name}_corridor.geojson"
        
        export_geojson(route_gdf, geojson_route_path, verbose=verbose)
        click.echo(f"✓ Route GeoJSON: {geojson_route_path}")
        
        if len(hazards_gdf) > 0:
            export_geojson(hazards_gdf, geojson_hazards_path, 
                          is_hazards=True, verbose=verbose)
            click.echo(f"✓ Hazards GeoJSON: {geojson_hazards_path}")
        
        # Export corridor for reference
        export_geojson(corridor_gdf, geojson_corridor_path, verbose=verbose)
        click.echo(f"✓ Corridor GeoJSON: {geojson_corridor_path}")
        
        # Summary
        click.echo("\n" + "="*60)
        click.echo("✓ Analysis complete!")
        click.echo("="*60)
        distance_km = route_gdf['distance_m'].iloc[0] / 1000
        click.echo(f"Route length: {distance_km:.2f} km")
        click.echo(f"Corridor width: {corridor_width} km")
        click.echo(f"Hazard preset: {hazard_preset}")
        click.echo(f"Hazards found: {len(hazards_gdf)}")
        
        # Show route validation summary
        if not validation_result['is_safe'] and validation_result['is_safe'] is not None:
            click.echo(click.style(f"\n⚠️  Route safety: FAILED - {validation_result['statistics']['total_hazards']} hazards on route", fg='red'))
        elif validation_result['is_safe']:
            click.echo(click.style("\n✓ Route safety: PASSED", fg='green'))
        
        click.echo(f"\nFiles saved to: {output_path.absolute()}")
        click.echo("\nTo visualize:")
        click.echo("  1. Open gpx.studio (https://gpx.studio)")
        click.echo(f"  2. Import {route_name}.gpx")
        if len(hazards_gdf) > 0:
            click.echo(f"  3. Import {route_name}_hazards.geojson")
            click.echo("  4. Hazards will appear color-coded on the map")
        
    except Exception as e:
        click.echo(f"\n✗ Error: {e}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
