import pandas as pd
import numpy as np
from sklearn.neighbors import BallTree
from rental_data import optional_csv, key, fix_address
from convert_geo import data, read_geo

coords = ["latitude", "longitude"]

def sg_coords(df):
    for col in coords:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[df["latitude"].between(1, 1.6)]
    df = df[df["longitude"].between(103, 105)]
    return df.copy()

def park_pct(blocks, file):
    from pyproj import Transformer
    from shapely.geometry import Point, shape
    from shapely.ops import transform, unary_union

    convert = Transformer.from_crs(4326, 3414, always_xy=True)
    areas = []
    for item in read_geo(file)["features"]:
        g = item["geometry"]
        if g and g["type"] in ["Polygon", "MultiPolygon"]:
            areas.append(transform(convert.transform, shape(g)))

    if len(areas) == 0:
        return None

    green = unary_union(areas)  # overlapping parks
    coverage = []
    for lat, lon in blocks[coords].values:
        x, y = convert.transform(lon, lat)
        circle = Point(x, y).buffer(1000)
        area = circle.intersection(green).area
        coverage.append(round(100 * area / circle.area, 2))
    return coverage

def load_blocks(notes):
    blocks = optional_csv("block_coords", notes)
    if blocks is None:
        notes.append("Add data/block_coords.csv for block-level filters.")
        return None
    for col in key + coords:
        if col not in blocks:
            notes.append("block_coords.csv needs block, street_name, latitude and longitude.")
            return None

    fix_address(blocks)
    blocks = sg_coords(blocks).dropna(subset=key)
    blocks = blocks.drop_duplicates(key + coords)
    conflicts = blocks.duplicated(key, keep=False)
    if conflicts.any():
        notes.append("Excluded addresses with conflicting block coordinates.")
        blocks = blocks[~conflicts].copy()
    if blocks.empty:
        notes.append("No usable block coordinates in Singapore.")
        return None

    return blocks

def add_parks(blocks, cols, notes):
    file = data / "parks.geojson"
    if not file.exists():
        return
    try:
        from shapely.errors import ShapelyError
    except ImportError:
        notes.append("Install shapely to calculate park coverage.")
        return

    try:
        pct = park_pct(blocks, file)
    except (ImportError, OSError, ValueError, TypeError, KeyError,
            AttributeError, IndexError, ShapelyError) as error:
        notes.append(f"Skipped parks.geojson ({error})")
        return
    if pct is None:
        notes.append("Use park boundaries instead of park markers.")
        return
    blocks["park_pct"] = pct
    cols.append("park_pct")

def nearby(rent, notes=None):
    if notes is None:
        notes = []
    blocks = load_blocks(notes)
    if blocks is None:
        return rent, []

    cols = []
    missing = []
    b = np.radians(blocks[coords].values)
    for name in ["bus_stops","sports","hawkers","schools","supermarkets","mrt"]:
        df = optional_csv(name,notes)
        if df is None and name=="sports":
            df = optional_csv("SportFacilities",notes)
        if df is None and name=="schools":
            df = optional_csv("Generalinformationofschools",notes)
        if df is None:
            missing.append(name)
            continue

        if "latitude" not in df or "longitude" not in df:
            notes.append(name+" needs latitude and longitude")
            continue

        df = sg_coords(df).drop_duplicates(coords)
        if df.empty:
            missing.append(name)
            continue

        # bus stops 500m, everything else 1km
        dist = 1000
        if name=="bus_stops":
            dist = 500

        a = np.radians(df[coords].values)
        tree = BallTree(a,metric="haversine")
        col = name+"_"+str(dist)+"m"
        blocks[col] = tree.query_radius(b,r=dist/6371000,count_only=True)
        cols.append(col)

    if missing:
        notes.append("Unavailable filters — " + ", ".join(missing))
    add_parks(blocks, cols, notes)
    if not cols:
        return rent, []

    # no coords != zero stops
    rent = rent.merge(blocks[key + cols], on=key, how="left", validate="m:1")
    return rent, cols
