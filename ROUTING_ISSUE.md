# 🚨 OSRM Routing Issue: Why Routes Use Highways

## The Problem You Discovered

You correctly identified that **OSRM routes you on highways even though you set `--speed-threshold 80`**. This is a critical design limitation.

##  Root Cause

**OSRM routing and hazard detection are two separate, independent processes:**

1. **Step 1: OSRM builds the route** (uses its own bike profile)
2. **Step 2: We analyze the route** (flag hazards based on your settings)

The `--speed-threshold` flag only affects **which roads we FLAG as hazards**, not **which roads OSRM uses for routing**.

### Why OSRM Routes on Highways

The public OSRM server (`https://router.project-osrm.org`) uses a **generic bike profile** that:
- Prioritizes speed and directness
- Will use highways if they're the fastest route
- Has minimal restrictions on road types
- Cannot be configured from the client side

**This is a limitation of using the public OSRM server, not a bug in Toothpick.**

## What We've Implemented: Route Validation

As of now, **Toothpick validates your route** and warns you when OSRM has routed you on hazardous roads:

```
⚠️  WARNING: ROUTE USES HAZARDOUS ROADS!
HIGH SEVERITY: 756 motorways/trunks/tunnels on route
MEDIUM SEVERITY: 677 high-speed roads on route
```

This tells you **before** you ride that the route is dangerous!

## Solutions

### 1. ✅ Add Intermediate Waypoints (BEST IMMEDIATE SOLUTION)

Force the route away from highways by adding waypoints along safer roads:

```powershell
# Instead of just start and end:
python -m toothpick.cli "9.376,47.424 8.636,47.697" -v

# Add intermediate waypoints on secondary roads:
python -m toothpick.cli "9.376,47.424 9.2,47.5 8.9,47.6 8.636,47.697" -v
```

**How to find good waypoints:**
1. Open gpx.studio or Google Maps
2. Plan your route manually avoiding highways
3. Place waypoints every 10-20 km along safe roads
4. Export waypoints to JSON

### 2. 🔧 Use Custom OSRM Server

Run your own OSRM server with a stricter bike profile:

**Bike profile modifications** (edit `profiles/bicycle.lua`):
```lua
-- Avoid motorways completely
if highway == "motorway" or highway == "trunk" then
  return {
    forward_mode = mode.inaccessible,
    backward_mode = mode.inaccessible
  }
end

-- Penalize primary roads heavily
if highway == "primary" then
  speed = speed * 0.5  -- Make them less attractive
end
```

**Setup:**
```bash
# Download OSRM
git clone https://github.com/Project-OSRM/osrm-backend

# Edit bicycle profile
nano profiles/bicycle.lua

# Extract and run
osrm-extract -p profiles/bicycle.lua switzerland-latest.osm.pbf
osrm-partition switzerland-latest.osrm
osrm-customize switzerland-latest.osrm
osrm-routed --algorithm mld switzerland-latest.osrm

# Use your server
python -m toothpick.cli "9.376,47.424 8.636,47.697" --osrm-server "http://localhost:5000" -v
```

### 3. 🌐 Use Alternative Routing Services

Consider these alternatives to OSRM:

#### GraphHopper
- Better bike routing out of the box
- Avoids motorways by default
- API: `https://graphhopper.com/api`

#### Valhalla (Mapbox)
- Excellent bicycle routing
- Considers elevation
- Open source

#### Komoot API
- Specialized for cycling
- Considers surface quality
- Paid service

**Note:** Toothpick currently only supports OSRM, but could be extended.

### 4. 📝 Manual Route Adjustment

1. Run Toothpick to get the problematic route
2. Import GPX into gpx.studio
3. Manually drag route away from highways
4. Export corrected GPX
5. Re-analyze with Toothpick if needed

## Workaround: Use More Waypoints

**Example for St. Gallen → Schaffhausen:**

Instead of:
```powershell
python -m toothpick.cli "9.376,47.424 8.636,47.697" -v
```

Use (with intermediate waypoints avoiding A1/A4 motorways):
```powershell
python -m toothpick.cli "9.376,47.424 9.15,47.48 8.95,47.55 8.75,47.62 8.636,47.697" -v
```

Or create `stgallen_safe.json`:
```json
[
  [9.376, 47.424],
  [9.15, 47.48],
  [8.95, 47.55],
  [8.75, 47.62],
  [8.636, 47.697]
]
```

Then:
```powershell
python -m toothpick.cli stgallen_safe.json -v
```

## What's Been Fixed

✅ **Route validation added** - Toothpick now warns you when routes use hazardous roads  
✅ **Clear error messages** - Explains why and how to fix  
✅ **Statistics** - Shows HIGH/MEDIUM severity hazards on route  
✅ **Interactive prompt** - Ask if you want to continue or abort  

## What CANNOT Be Fixed (Without Custom OSRM)

❌ Cannot make public OSRM server avoid highways  
❌ Cannot control OSRM routing preferences from client  
❌ Cannot guarantee safe routes with just 2 waypoints  

## Recommendations

### For Your Swiss Routes

1. **Use intermediate waypoints** - Add 3-5 waypoints along safer roads
2. **Check validation warnings** - Don't ignore the red warnings!
3. **Adjust in gpx.studio** - Fine-tune after generation
4. **Consider custom OSRM** - If you do this often, run your own server

### General Best Practices

- Always use `--verbose` to see warnings
- Start with more waypoints rather than fewer
- Use local knowledge to place waypoints
- Validate routes before riding
- The tool shows you the hazards - it's up to you to route around them

## Technical Details

### Why We Can't Fix This in the Client

OSRM's routing algorithm runs on the server. The client (Toothpick) can only:
- Send waypoints
- Receive the calculated route
- Cannot influence routing preferences
- Cannot tell OSRM "avoid highways"

### What Would Fix This Properly

1. **Custom OSRM server** with modified bike profile
2. **Different routing engine** (GraphHopper, Valhalla, etc.)
3. **Route optimization** - Automatically insert waypoints to avoid hazards
4. **Multi-route comparison** - Generate several routes and pick the safest

## Future Enhancements (Possible)

- [ ] Automatic waypoint insertion to avoid hazards
- [ ] Integration with GraphHopper/Valhalla
- [ ] Route comparison (generate multiple routes)
- [ ] Route quality score (% on safe roads)
- [ ] Interactive route refinement

---

**Bottom Line:** The public OSRM server will route you on highways. Use intermediate waypoints or run your own OSRM server with a stricter bike profile. Toothpick now warns you about this problem - it's up to you to fix the route.

🚴‍♂️ **Safe cycling!**
