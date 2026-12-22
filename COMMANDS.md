# Toothpick - Quick Command Reference

## Basic Commands

```powershell
# Inline coordinates with relaxed preset (recommended)
python -m toothpick.cli "lon1,lat1 lon2,lat2" --hazard-preset relaxed -w 10 -v

# From JSON file
python -m toothpick.cli waypoints.json --hazard-preset relaxed -w 10 -v

# Your St. Gallen → Schaffhausen route
python -m toothpick.cli "9.376,47.424 8.636513,47.697828" --hazard-preset relaxed -w 10 --route-name my_route -v
```

## Preset Comparison

| Preset | Speed Threshold | Safe Roads | Best For |
|--------|----------------|------------|----------|
| `relaxed` | 120 km/h | residential, tertiary, secondary | Experienced cyclists |
| `default` | 100 km/h | residential, service, unclassified | Most cyclists |
| `strict` | 70 km/h | residential, cycleways only | Families |

## Options

```powershell
-w, --corridor-width    # Corridor width in km (default: 100)
--hazard-preset        # default, relaxed, or strict
--hazard-config        # Path to custom JSON config
--speed-threshold      # Override speed threshold (km/h)
--route-name           # Output filename prefix
-v, --verbose          # Show detailed progress
-o, --output-dir       # Output directory
```

## Examples

```powershell
# Minimal (uses all defaults)
python -m toothpick.cli "9.376,47.424 8.636,47.697" -v

# Recommended for experienced cyclists
python -m toothpick.cli "9.376,47.424 8.636,47.697" --hazard-preset relaxed -w 10 -v

# Family-friendly route
python -m toothpick.cli family.json --hazard-preset strict -w 5 --route-name family_tour -v

# Custom speed threshold
python -m toothpick.cli waypoints.json --hazard-preset relaxed --speed-threshold 100 -v

# Custom configuration file
python -m toothpick.cli waypoints.json --hazard-config examples/config_relaxed.json -v
```

## Output Files

All files saved to `output/{route_name}/`:

- `{route_name}.gpx` - Your route for GPS
- `{route_name}_hazards.gpx` - Hazards as GPX
- `{route_name}.geojson` - Route styled blue
- `{route_name}_hazards.geojson` - Hazards color-coded
- `{route_name}_corridor.geojson` - Search area

## Visualize

1. Open https://gpx.studio
2. Drag & drop the GPX and GeoJSON files
3. Hazards appear color-coded automatically!

## Tips

- Start with `-w 10` (10 km corridor) for testing
- Use `--hazard-preset relaxed` for experienced cyclists
- Always use `--verbose` to see what's happening
- Check output on gpx.studio before riding
- Reduce corridor width if you get too many hazards

## Troubleshooting

```powershell
# If OSMnx fails, try smaller corridor
python -m toothpick.cli waypoints.json -w 5 -v

# Test with just 2 waypoints first
python -m toothpick.cli "9.376,47.424 8.636,47.697" -w 10 -v

# Check if venv is activated
.\venv\Scripts\Activate.ps1
```

## Documentation

- `README.md` - Full documentation
- `CONFIGURATION.md` - Hazard config guide
- `QUICKSTART.md` - Quick start guide
- `IMPLEMENTATION_COMPLETE.md` - What's new

---

**Need help?** Run `python -m toothpick.cli --help`
