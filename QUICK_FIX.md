# Quick Fix: Getting Safe Cycling Routes

## Problem
OSRM routes you on highways even with `--speed-threshold 80`.

## Why
- OSRM routing happens FIRST
- Hazard detection happens AFTER
- `--speed-threshold` only affects what we FLAG, not what OSRM uses for routing
- Public OSRM server's bike profile isn't strict enough

## Immediate Solution: Add Waypoints

### Bad (2 waypoints - routes on highway):
```powershell
python -m toothpick.cli "9.376,47.424 8.636,47.697" -v
```

### Good (5 waypoints - forces route on secondary roads):
```powershell
python -m toothpick.cli "9.376,47.424 9.15,47.48 8.95,47.55 8.75,47.62 8.636,47.697" -v
```

## How to Find Good Waypoints

1. Open https://www.openstreetmap.org
2. Find your start and end points
3. Look for secondary roads (white/yellow) that connect them
4. Avoid motorways (red/orange thick lines)
5. Place waypoints every 10-20 km along safe roads
6. Get coordinates by right-clicking on map

## Using JSON File

Create `my_route.json`:
```json
[
  [9.376, 47.424],
  [9.15, 47.48],
  [8.95, 47.55],
  [8.75, 47.62],
  [8.636, 47.697]
]
```

Run:
```powershell
python -m toothpick.cli my_route.json -v
```

## Check If Route Is Safe

Toothpick now validates routes automatically and shows:

```
✓ Route validation passed: Route avoids hazardous roads
```

OR

```
⚠️  WARNING: ROUTE USES HAZARDOUS ROADS!
HIGH SEVERITY: 756 motorways/trunks/tunnels on route
```

If you see the warning, add more intermediate waypoints!

## Alternative: Manual Route Planning

1. Plan route in gpx.studio avoiding highways
2. Export as GPX
3. Extract waypoints from GPX
4. Use those waypoints with Toothpick

## What's Fixed

✅ Route validation warns you about hazardous routes  
✅ Shows exactly what hazards are on the route  
✅ Provides solutions  
✅ Lets you abort if route is bad  

## What's NOT Fixed

❌ Cannot make OSRM avoid highways automatically  
❌ Still need to add waypoints manually  
❌ Public OSRM server limitations

---

**TL;DR: Add 3-5 intermediate waypoints along secondary roads to avoid highways!**
