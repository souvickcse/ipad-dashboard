#!/usr/bin/env python3
"""Builds cams.js: the foto-webcam.eu cameras used by the live-view card.

    python3 tools/make_cams.py            # fetches the public camera list
    python3 tools/make_cams.py list.json  # or uses a saved copy

Keeps cameras that are online and sent a picture in the last 6 hours.
Each entry: [id, name, country, latitude, longitude, elevation_m].
Then run make_manifest.py and commit.
"""
import json, os, sys, time, urllib.request

SRC = "https://www.foto-webcam.eu/webcam/include/metadata.php"
COUNTRIES = {"at": "Austria", "de": "Germany", "it": "Italy", "ch": "Switzerland", "si": "Slovenia", "fr": "France", "li": "Liechtenstein"}

if len(sys.argv) > 1:
    data = json.load(open(sys.argv[1]))
else:
    data = json.load(urllib.request.urlopen(urllib.request.Request(SRC, headers={"User-Agent": "dashboard-cam-list"}), timeout=30))
cams = []
for c in data["cams"]:
    if c.get("offline") or c.get("hidden") or time.time() - c.get("modtime", 0) > 6 * 3600 or c.get("latitude") is None:
        continue
    cams.append([c["id"], c.get("name") or c["id"], COUNTRIES.get(c.get("country"), (c.get("country") or "").upper()),
                 round(c["latitude"], 3), round(c["longitude"], 3), int(c.get("elevation") or 0)])
cams.sort(key=lambda x: x[0])
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cams.js")
with open(out, "w") as f:
    f.write("/* foto-webcam.eu cameras (built by tools/make_cams.py on %s). */\nvar CAMS = %s;\n"
            % (time.strftime("%Y-%m-%d"), json.dumps(cams, ensure_ascii=False, separators=(",", ":"))))
print(len(cams), "cameras ->", out, os.path.getsize(out), "bytes")
