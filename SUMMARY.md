# Toothpick - Installation & Usage Summary

## 📦 What's Been Created

A complete Python package with CLI for cycling route hazard analysis:

```
toothpick/
├── toothpick/              # Main package
│   ├── __init__.py         # Package exports
│   ├── cli.py              # Command-line interface (Click)
│   ├── route.py            # OSRM route building
│   ├── corridor.py         # Buffer/corridor creation
│   ├── hazards.py          # OSM hazard detection
│   └── export.py           # GPX & GeoJSON export
├── examples/
│   └── berlin_waypoints.json  # Sample waypoints
├── pyproject.toml          # Package configuration
├── requirements.txt        # Dependencies
├── README.md               # Full documentation
├── QUICKSTART.md           # Quick start guide
├── test_install.py         # Installation test script
└── demo.py                 # Programmatic usage demo
```

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
cd c:\GitHub\toothpick
pip install -r requirements.txt
```

Or install as package:
```powershell
pip install -e .
```

### 2. Test Installation

```powershell
python test_install.py
```

### 3. Run Your First Analysis

Using inline coordinates:
```powershell
python -m toothpick.cli "13.388860,52.517037 13.397634,52.529407 13.428555,52.523219" --corridor-width 10 --verbose
```

Using the example file:
```powershell
python -m toothpick.cli examples/berlin_waypoints.json --corridor-width 10 --verbose
```

### 4. Check Output

Output files will be in `output/`:
- `cycling_route.gpx` - Your route
- `cycling_route_hazards.gpx` - Hazard segments
- `cycling_route.geojson` - Route (blue)
- `cycling_route_hazards.geojson` - Hazards (red/orange)
- `cycling_route_corridor.geojson` - Search area

### 5. Visualize

Open https://gpx.studio and drag-drop the GPX and GeoJSON files!

## 📋 Command Reference

### Basic Usage
```powershell
toothpick COORDINATES [OPTIONS]
```

### Coordinate Formats

Inline:
```powershell
toothpick "lon1,lat1 lon2,lat2 lon3,lat3"
toothpick "lon1,lat1;lon2,lat2;lon3,lat3"  # semicolon works too
```

JSON file:
```json
[[lon1, lat1], [lon2, lat2], [lon3, lat3]]
```

### Common Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--output-dir` | `-o` | `output/` | Output directory |
| `--corridor-width` | `-w` | `100` | Corridor width (km) |
| `--speed-threshold` | | `100` | Min speed for hazard (km/h) |
| `--route-name` | | `cycling_route` | Output filename prefix |
| `--verbose` | `-v` | | Show detailed progress |
| `--osrm-server` | `-s` | Public OSRM | Custom OSRM server URL |
| `--profile` | `-p` | `bike` | Routing profile |

## 🎯 Key Features Implemented

✅ **OSRM Route Building**
- Connects to public or custom OSRM servers
- Uses bike profile for cycling-optimized routes
- Returns full geometry with distance and duration

✅ **Smart Corridor Creation**
- Auto-detects appropriate UTM zone
- Accurate metric buffering (default 100 km)
- Simplifies geometry for performance

✅ **OSM Hazard Detection**
Three types of hazards:
1. **No Cycling Path** - Roads without dedicated bike infrastructure
2. **Tunnels** - Dangerous tunnel segments
3. **High Speed** - Roads ≥100 km/h (customizable)

✅ **Multi-Format Export**
- GPX for GPS devices
- GeoJSON with embedded styling
- Color-coded by hazard type:
  - 🔴 Red: Tunnels
  - 🟠 Orange-red: High-speed roads
  - 🟡 Orange: No bike infrastructure

✅ **CLI Interface**
- Intuitive command-line tool
- Progress indicators
- Verbose mode for debugging
- Helpful error messages

## 🔧 Programmatic Usage

You can also use toothpick as a library:

```python
from toothpick.route import build_route
from toothpick.corridor import create_corridor
from toothpick.hazards import extract_hazards
from toothpick.export import export_gpx, export_geojson

# Your code here...
```

See `demo.py` for a complete example.

## 📊 Example Workflow

```powershell
# 1. Create waypoints file
echo '[
  [13.388860, 52.517037],
  [13.397634, 52.529407],
  [13.428555, 52.523219]
]' > my_route.json

# 2. Run analysis
toothpick my_route.json -w 25 --route-name "MyRoute" -v

# 3. View results
ls output/
# MyRoute.gpx
# MyRoute_hazards.gpx
# MyRoute.geojson
# MyRoute_hazards.geojson
# MyRoute_corridor.geojson
```

## 🐛 Troubleshooting

### Import Errors
```powershell
pip install --upgrade -r requirements.txt
```

### OSRM Connection Issues
- Check internet connection
- Try a different OSRM server
- Consider running local OSRM instance

### OSM Download Timeouts
- Reduce `--corridor-width` (try 10-25 km for testing)
- Check internet connection
- OSM servers can be slow during peak hours

### Memory Issues
- Large corridors need more RAM
- Reduce corridor width
- Process route in segments

## 🎨 Visualization Tools

The output works with:

- **gpx.studio** - Best for web-based viewing
- **QGIS** - Professional GIS analysis
- **Google Earth** - Import GPX files
- **Garmin Connect** - Upload to GPS device
- **Komoot** - Route planning
- **RideWithGPS** - Cycling-specific tools

## 🌟 Real-World Usage Tips

1. **Start Small**: Use 10-25 km corridor for testing
2. **Be Specific**: More waypoints = better route
3. **Custom Thresholds**: Adjust `--speed-threshold` for your region
4. **Local OSRM**: For heavy use, run your own OSRM server
5. **Combine Results**: Overlay multiple routes for comparison

## 📦 Dependencies

Core:
- **click** - CLI framework
- **requests** - HTTP client
- **geopandas** - Geospatial operations
- **shapely** - Geometry handling
- **osmnx** - OSM data access
- **gpxpy** - GPX file generation
- **pyproj** - Coordinate transformations
- **geopy** - Geographic utilities

Plus their dependencies (pandas, numpy, etc.)

## 🚦 What Happens Under the Hood

1. **Parse Input** → Validate waypoints
2. **OSRM Query** → Build optimal cycling route
3. **Buffer Creation** → Project to UTM, buffer, reproject
4. **OSM Download** → Pull all highways in corridor
5. **Hazard Filtering** → Apply rules for each hazard type
6. **Export** → Generate GPX and styled GeoJSON

## 💡 Next Steps

Now you can:

1. ✅ Analyze your own cycling routes
2. ✅ Identify potential hazards before you ride
3. ✅ Export data for GPS devices
4. ✅ Share visualizations with others
5. ✅ Integrate into your own projects

## 📞 Need Help?

Check the documentation:
- `README.md` - Full documentation
- `QUICKSTART.md` - Quick reference
- `python -m toothpick.cli --help` - CLI help

---

**Happy and safe cycling!** 🚴‍♀️🚴‍♂️
