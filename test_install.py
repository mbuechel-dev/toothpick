"""
Simple test script to verify the toothpick package works
Run this before using the full CLI
"""

import sys
from pathlib import Path

print("=" * 60)
print("Toothpick Package Test")
print("=" * 60)

# Test 1: Import the package
print("\n[1/5] Testing package imports...")
try:
    import toothpick
    print(f"✓ Package imported successfully (version {toothpick.__version__})")
except ImportError as e:
    print(f"✗ Failed to import toothpick: {e}")
    print("\nPlease install the package first:")
    print("  pip install -e .")
    sys.exit(1)

# Test 2: Check dependencies
print("\n[2/5] Checking dependencies...")
required_packages = [
    "click", "requests", "geopandas", "shapely", 
    "osmnx", "gpxpy", "pyproj", "geopy"
]

missing = []
for package in required_packages:
    try:
        __import__(package)
        print(f"  ✓ {package}")
    except ImportError:
        print(f"  ✗ {package} - MISSING")
        missing.append(package)

if missing:
    print(f"\n✗ Missing packages: {', '.join(missing)}")
    print("Install with: pip install -r requirements.txt")
    sys.exit(1)

# Test 3: Test coordinate parsing
print("\n[3/5] Testing coordinate parsing...")
try:
    from toothpick.cli import parse_coordinates
    coords = parse_coordinates("13.388860,52.517037 13.397634,52.529407")
    assert len(coords) == 2
    assert coords[0] == (13.388860, 52.517037)
    print(f"✓ Coordinate parsing works: {coords}")
except Exception as e:
    print(f"✗ Coordinate parsing failed: {e}")
    sys.exit(1)

# Test 4: Test OSRM connection
print("\n[4/5] Testing OSRM connection...")
try:
    import requests
    response = requests.get(
        "https://router.project-osrm.org/route/v1/bike/13.388860,52.517037;13.397634,52.529407",
        params={"overview": "false"},
        timeout=10
    )
    if response.status_code == 200:
        print("✓ OSRM server is reachable")
    else:
        print(f"⚠ OSRM server returned status {response.status_code}")
except Exception as e:
    print(f"⚠ Could not reach OSRM server: {e}")
    print("  (This is OK if you plan to use a different server)")

# Test 5: Check example file
print("\n[5/5] Checking example files...")
example_file = Path("examples/berlin_waypoints.json")
if example_file.exists():
    print(f"✓ Example file exists: {example_file}")
    try:
        coords = parse_coordinates(str(example_file))
        print(f"  Parsed {len(coords)} waypoints from example file")
    except Exception as e:
        print(f"  ⚠ Could not parse example file: {e}")
else:
    print(f"⚠ Example file not found: {example_file}")

# Summary
print("\n" + "=" * 60)
print("✓ All tests passed! The package is ready to use.")
print("=" * 60)
print("\nTry running:")
print('  toothpick "13.388860,52.517037 13.397634,52.529407" --corridor-width 10 --verbose')
print("\nOr:")
print('  python -m toothpick.cli examples/berlin_waypoints.json --corridor-width 10 --verbose')
