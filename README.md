# Toothpick 🚴‍♂️⚠️

Use OSRM routing to flag dangerous roads along cycling routes based on OSM mapping data.

## Overview

Toothpick analyzes cycling routes to identify potential hazards for cyclists by:

1. **Building optimized cycling routes** from GPS waypoints using OSRM
2. **Creating a corridor** around the route (default 100 km width)
3. **Extracting road data** from OpenStreetMap within that corridor
4. **Identifying hazards** including:
   - Roads without dedicated cycling infrastructure
   - Tunnels
   - High-speed roads (≥100 km/h)
5. **Exporting results** as GPX and styled GeoJSON files for visualization

## Installation

### Prerequisites

- Python 3.8 or higher
- pip

### Install from source

```bash
git clone https://github.com/yourusername/toothpick.git
cd toothpick
pip install -e .
```

Or install dependencies directly:

```bash
pip install -r requirements.txt
```

## Usage

### ⚠️ Important: OSRM Routing Limitations

The public OSRM server may route you on highways/motorways even for bike routes. **Toothpick now validates your route** and warns you if this happens.

**Solution:** Add intermediate waypoints along safer roads to force the route away from highways. See `QUICK_FIX.md` for details.

### Basic Usage

Provide GPS waypoints as longitude,latitude pairs:

```bash
# With multiple waypoints to avoid highways (RECOMMENDED)
python -m toothpick.cli "9.376,47.424 9.15,47.48 8.95,47.55 8.636,47.697" -v

# Simple 2-point route (may use highways!)
python -m y```

### Using a JSON File

Create a JSON file with your waypoints:

```json
[
  [13.388860, 52.517037],
  [13.397634, 52.529407],
  [13.428555, 52.523219],
  [13.441068, 52.522290],
  [13.469830, 52.503870]
]
```

Then run:

```bash
toothpick examples/berlin_waypoints.json
```

### Advanced Options

```bash
toothpick waypoints.json \
  --output-dir my_route \
  --corridor-width 50 \
  --speed-threshold 90 \
  --route-name "Berlin Tour" \
  --verbose
```

### Command-Line Options

- `--output-dir, -o`: Output directory (default: `output/`)
- `--corridor-width, -w`: Corridor width in kilometers (default: 100)
- `--osrm-server, -s`: OSRM server URL (default: https://router.project-osrm.org)
- `--profile, -p`: Routing profile: bike, cycling, or bicycle (default: bike)
- `--speed-threshold`: Minimum speed (km/h) to flag as hazard (default: 100)
- `--route-name`: Name for the route files (default: cycling_route)
- `--verbose, -v`: Enable verbose output
- `--help`: Show help message

## Output Files

Toothpick generates the following files:

### GPX Files (for GPS devices and apps)

- `{route_name}.gpx` - Your planned cycling route
- `{route_name}_hazards.gpx` - Hazardous road segments (if any found)

### GeoJSON Files (for web mapping and analysis)

- `{route_name}.geojson` - Your route with blue styling
- `{route_name}_hazards.geojson` - Hazards with color-coded styling:
  - 🔴 **Red**: Tunnels
  - 🟠 **Orange-red**: High-speed roads (≥100 km/h)
  - 🟡 **Orange**: Roads without cycling infrastructure
- `{route_name}_corridor.geojson` - The search corridor (for reference)

## Visualization

### Using gpx.studio (Recommended)

1. Open [gpx.studio](https://gpx.studio)
2. Import your `{route_name}.gpx` file
3. Import `{route_name}_hazards.geojson` as a second layer
4. The hazards will appear color-coded on the map
5. Adjust colors in the sidebar if needed

### Using Other Tools

The generated files work with:

- **QGIS**: Professional GIS analysis
- **Google Earth**: Import GPX files
- **Garmin Connect**: Upload GPX routes
- **Komoot**: Import GPX for route planning
- **RideWithGPS**: Route analysis
- Any tool supporting GPX or GeoJSON

## Examples

### Example 1: Berlin City Route

```bash
toothpick "13.388860,52.517037 13.397634,52.529407 13.428555,52.523219" \
  --route-name "Berlin City Tour" \
  --corridor-width 25 \
  --verbose
```

### Example 2: Long-Distance Tour with Custom Settings

```bash
toothpick tour_waypoints.json \
  --output-dir "Tours/Summer2024" \
  --corridor-width 150 \
  --speed-threshold 80 \
  --route-name "EuroVelo15" \
  --verbose
```

### Example 3: Using Custom OSRM Server

```bash
toothpick waypoints.json \
  --osrm-server "http://localhost:5000" \
  --profile bike
```

## How It Works

### 1. Route Building (OSRM)

Toothpick uses the OSRM (Open Source Routing Machine) API to calculate an optimized cycling route through your waypoints. The default public server is used, but you can specify your own.

### 2. Corridor Creation

A buffer zone is created around your route using appropriate UTM projection for accurate distance calculations. The default 100 km width ensures comprehensive coverage while remaining practical for data processing.

### 3. Hazard Detection

Roads within the corridor are downloaded from OpenStreetMap and filtered for:

- **Missing Cycling Infrastructure**: Roads without cycleways, bike lanes, or bicycle designation
- **Tunnels**: Often dark, dangerous, and prohibited for cyclists
- **High-Speed Roads**: Highways with speed limits ≥100 km/h (customizable)

### 4. Export & Styling

Results are exported in standard formats with embedded styling:
- GPX for compatibility with GPS devices
- GeoJSON with color properties for immediate visualization

## Troubleshooting

### "Route uses hazardous roads" Warning

**Problem:** OSRM routed you on highways/motorways even though you want to avoid them.

**Why:** The public OSRM server's bike profile isn't strict enough and will use highways if they're faster.

**Solution:** Add intermediate waypoints along safer roads. See `QUICK_FIX.md` and `ROUTING_ISSUE.md` for detailed solutions.

```powershell
# Instead of 2 waypoints:
python -m toothpick.cli "9.376,47.424 8.636,47.697" -v

# Use 5+ waypoints along secondary roads:
python -m toothpick.cli "9.376,47.424 9.15,47.48 8.95,47.55 8.75,47.62 8.636,47.697" -v
```

### "Failed to connect to OSRM server"

- Check your internet connection
- Try using a different OSRM server
- If behind a firewall, consider running a local OSRM instance

### "No hazards found"

- Your route might be on well-designed cycling infrastructure (good news!)
- Try reducing `--corridor-width` if the area is too large
- Use `--verbose` to see processing details

### "Query timeout" or "Too much data"

- Large corridors (>100 km) may timeout on OpenStreetMap queries
- Reduce `--corridor-width` to 50 or less
- Split your route into segments and process separately

### Memory issues with large corridors

- OSMnx downloads can be large for 100+ km corridors
- Reduce corridor width
- Ensure you have at least 4GB RAM available

## Development

### Running from source

```bash
python -m toothpick.cli "13.388860,52.517037 13.397634,52.529407"
```

### Project Structure

```
toothpick/
├── toothpick/
│   ├── __init__.py      # Package initialization
│   ├── cli.py           # Command-line interface
│   ├── route.py         # OSRM route building
│   ├── corridor.py      # Buffer creation
│   ├── hazards.py       # OSM data extraction and filtering
│   └── export.py        # GPX and GeoJSON export
├── examples/
│   └── berlin_waypoints.json
├── pyproject.toml       # Package configuration
├── requirements.txt     # Dependencies
└── README.md
```

## Dependencies

- **click**: CLI framework
- **requests**: HTTP requests to OSRM
- **geopandas**: Geospatial data processing
- **shapely**: Geometry operations
- **osmnx**: OpenStreetMap data download
- **gpxpy**: GPX file creation
- **pyproj**: Coordinate transformations
- **geopy**: Geographic calculations

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - see LICENSE file for details

## Acknowledgments

- **OSRM** for routing engine
- **OpenStreetMap** contributors for map data
- **OSMnx** for simplified OSM data access

## Roadmap

Future enhancements planned:

- [ ] Support for Overpass API as alternative to OSMnx
- [ ] Custom hazard definitions via config file
- [ ] Route comparison (compare multiple routes)
- [ ] Interactive HTML map output
- [ ] Elevation profile integration
- [ ] Weather hazard integration
- [ ] Traffic data integration
- [ ] Mobile-friendly output formats

## Citation

If you use Toothpick in research, please cite:

```
Toothpick: Cycling Route Hazard Analysis Tool
URL: https://github.com/yourusername/toothpick
```

---

**Happy and safe cycling!** 🚴‍♀️🚴‍♂️ 
