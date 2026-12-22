# Toothpick Hazard Configuration Guide

## Overview

Toothpick supports three preset configurations and custom configurations to tailor hazard detection to your cycling preferences.

## Presets

### Default (Balanced)
Suitable for most cyclists who want to avoid genuinely dangerous roads.

```bash
python -m toothpick.cli waypoints.json --hazard-preset default
```

**Settings:**
- Speed threshold: 100 km/h
- Safe road types: residential, service, cycleway, path, track, etc.
- Requires infra: motorway, trunk, primary roads
- Flags: tunnels, high-speed roads, roads without cycling infrastructure

### Relaxed (Experienced Cyclists)
For experienced cyclists comfortable on most roads except highways.

```bash
python -m toothpick.cli waypoints.json --hazard-preset relaxed
```

**Settings:**
- Speed threshold: 120 km/h
- Safe road types: includes secondary and tertiary roads
- Requires infra: only motorways and trunk roads
- Flags: mainly motorways, tunnels, and very high-speed roads

### Strict (Families/Cautious)
For families with children or cyclists who prefer maximum safety.

```bash
python -m toothpick.cli waypoints.json --hazard-preset strict
```

**Settings:**
- Speed threshold: 70 km/h
- Safe road types: only cycleways, paths, and residential streets
- Requires infra: secondary roads and above
- Flags: most roads unless they have dedicated cycling infrastructure

## Custom Configuration

Create a JSON file with your own settings:

```json
{
  "speed_threshold_kmh": 90,
  "always_flag_tunnels": true,
  "safe_road_types": [
    "cycleway",
    "residential",
    "living_street"
  ],
  "requires_cycling_infra": [
    "motorway",
    "trunk",
    "primary"
  ]
}
```

Use it:
```bash
python -m toothpick.cli waypoints.json --hazard-config my_config.json
```

## Configuration Options

### speed_threshold_kmh
Minimum speed limit (km/h) to flag a road as hazardous.
- **Default**: 100
- **Relaxed**: 120
- **Strict**: 70

### always_flag_tunnels
Whether to always flag tunnels as hazardous.
- **Default**: true

### safe_road_types
List of OSM highway types considered inherently safe for cycling:

Common types:
- `cycleway` - Dedicated cycle paths
- `path` - Shared paths
- `track` - Agricultural/forest tracks
- `residential` - Residential streets
- `living_street` - Traffic-calmed residential
- `service` - Service roads
- `unclassified` - Minor rural roads
- `tertiary` - Local connecting roads
- `secondary` - Medium-importance roads
- `primary` - Important roads

### requires_cycling_infra
List of road types that require cycling infrastructure to be safe:

Common types:
- `motorway` / `motorway_link`
- `trunk` / `trunk_link`
- `primary` / `primary_link`
- `secondary` / `secondary_link`

### acceptable_infra
Types of cycling infrastructure that make a road safe:

Options:
- `cycleway` - Separate cycle track
- `lane` - Marked bike lane
- `track` - Protected cycle track
- `shared_lane` - Shared with cars but marked
- `shoulder` - Paved shoulder
- `no` - Accept roads without explicit infrastructure (relaxed mode)

### safety_tags
OSM tags indicating cycling safety:

```json
{
  "bicycle": ["designated", "yes"],
  "bicycle_road": ["yes"],
  "cyclestreet": ["yes"]
}
```

### danger_tags
OSM tags indicating explicit dangers:

```json
{
  "bicycle": ["no", "dismount"],
  "motor_vehicle": ["designated"],
  "access": ["no", "private"]
}
```

## Examples

### Swiss Alpine Routes (Relaxed)
```bash
python -m toothpick.cli "9.376,47.424 8.636,47.697" --hazard-preset relaxed -w 10 -v
```

### Family Route in City (Strict)
```bash
python -m toothpick.cli city_waypoints.json --hazard-preset strict -w 5 --route-name family_tour -v
```

### Custom Speed Threshold
```bash
python -m toothpick.cli waypoints.json --hazard-preset relaxed --speed-threshold 100 -v
```

### Fully Custom Configuration
```bash
python -m toothpick.cli waypoints.json --hazard-config examples/config_relaxed.json -v
```

## Tips

1. **Start with presets**: Try all three presets to see which fits your style
2. **Adjust gradually**: Use `--speed-threshold` to fine-tune presets
3. **Know your region**: Some countries have different road classifications
4. **Check the map**: Always review routes on gpx.studio before riding
5. **Local knowledge**: Configuration can't replace knowing local conditions

## Road Type Reference (OSM)

| Type | Description | Typical Speed |
|------|-------------|---------------|
| motorway | Highway/Autobahn | 100-130 km/h |
| trunk | Major highway | 80-120 km/h |
| primary | Important road | 60-100 km/h |
| secondary | Regional road | 50-80 km/h |
| tertiary | Local road | 40-60 km/h |
| unclassified | Minor road | 30-50 km/h |
| residential | Neighborhood | 20-50 km/h |
| living_street | Shared space | 10-30 km/h |
| cycleway | Bike only | - |
| path | Shared path | - |
| track | Unpaved track | - |

---

**Remember**: No tool replaces local knowledge and common sense. Always check your route before riding! 🚴‍♂️
