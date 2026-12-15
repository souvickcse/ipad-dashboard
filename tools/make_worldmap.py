#!/usr/bin/env python3
"""Builds worldmap.js: a dot-grid land mask for the ISS tracker.

    python3 tools/make_worldmap.py ne_110m_land.geojson

Input: Natural Earth 110m land (public domain), from
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson
Grid: 3° cells, longitude -180..180 (120 columns), latitude 81..-60 (47 rows).
"""
import json, os, sys

STEP, TOP, ROWS, COLS = 3, 81, 47, 120

def inside(x, y, ring):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]; xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c

polys = []
for f in json.load(open(sys.argv[1]))["features"]:
    g = f["geometry"]
    for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
        polys.append(p)

rows = []
for r in range(ROWS):
    lat = TOP - STEP / 2 - r * STEP
    bits = ""
    for c in range(COLS):
        lon = -180 + STEP / 2 + c * STEP
        land = any(inside(lon, lat, p[0]) and not any(inside(lon, lat, h) for h in p[1:]) for p in polys)
        bits += "1" if land else "0"
    rows.append("%030x" % int(bits, 2))
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "worldmap.js")
open(out, "w").write("/* Land mask, 3° grid (lon -180..180, lat 81..-60), from Natural Earth (public domain). */\n"
                     "var WORLD_MAP = { step: %d, top: %d, cols: %d, rows: %s };\n" % (STEP, TOP, COLS, json.dumps(rows)))
print("\n".join(bin(int(r, 16))[2:].zfill(COLS).replace("0", " ").replace("1", "#") for r in rows))
