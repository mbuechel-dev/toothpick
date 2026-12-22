# Quick Start Guide

## Installation

1. Install the package:
```bash
cd c:\GitHub\toothpick
pip install -e .
```

Or just install dependencies:
```bash
pip install -r requirements.txt
```

## Test the CLI

### Option 1: Using the installed command (after pip install)
```bash
toothpick --help
```

### Option 2: Running as a module (without installation)
```bash
python -m toothpick.cli --help
```

## Run a Simple Test

### Using inline coordinates (Berlin example)
```bash
toothpick "13.388860,52.517037 13.397634,52.529407 13.428555,52.523219" --corridor-width 10 --verbose
```

### Using the example JSON file
```bash
toothpick examples/berlin_waypoints.json --corridor-width 10 --verbose
```

## Expected Output

The tool will:
1. Build a cycling route using OSRM
2. Create a 10km corridor around it
3. Download OSM road data
4. Identify hazards (tunnels, high-speed roads, roads without bike infrastructure)
5. Generate output files in the `output/` directory:
   - `cycling_route.gpx`
   - `cycling_route_hazards.gpx`
   - `cycling_route.geojson`
   - `cycling_route_hazards.geojson`
   - `cycling_route_corridor.geojson`

## Visualize Results

1. Go to https://gpx.studio
2. Drag and drop `output/cycling_route.gpx` onto the map
3. Drag and drop `output/cycling_route_hazards.geojson` onto the map
4. You'll see your route with hazardous segments highlighted!

## Tips

- Start with small corridor widths (10-25 km) for testing
- Use `--verbose` to see progress and debug issues
- Large corridors (>50 km) can take several minutes to process
- The public OSRM server may have rate limits; consider running your own for heavy use

## Troubleshooting

If you get import errors:
```bash
pip install --upgrade geopandas osmnx gpxpy click requests shapely pyproj geopy
```

If OSMnx fails:
- Make sure you have a stable internet connection
- Reduce the corridor width
- OSM servers can be slow; be patient!
