#!/usr/bin/env python3
"""Adds scenic live video cameras outside California to streams.js.

    python3 tools/make_world_streams.py GEOJSON

GEOJSON is streams.geojson from github.com/william-ricchiuti/Live-Environment-Streams
(public road-authority streams with a licence review per source). This keeps:
  - Norway, Statens vegvesen (NLOD open licence): mountain passes, fjords, bridges,
    ferry quays and the Arctic north, not city motorways;
  - Delaware, DelDOT: the beach and inlet cameras.
Each stream is checked live (playlist answers, CORS open). Run make_streams.py first,
since this appends to the streams.js it writes. Entries:
[title, place, stream_url, latitude, longitude, time_zone, credit].
"""
import json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

NO_SKIP_COUNTY = {"Akershus", "Oslo", "Vestfold", "Østfold"}
NO_SKIP = re.compile(r"sentrum|sandvika|forus|kiellandsmyra|harestad|vaulekrossen|finnestad|sømmevågen|fjøsangerveien|"
                     r"lagunen|vågsbotn|indre arna|kjørbekk|lierskogen|skaret|ebru|kolomoen|stabekken|vien mot|tempevegen|"
                     r"breivika|tverrforbindelsen|førde v|fidjane|midtskog|vingnes|meådal|vadsø|knappskog", re.I)
DE_KEEP = re.compile(r"beach|inlet", re.I)

def live(url):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dashboard-stream-list",
                                   "Origin": "https://example.org"}), timeout=10)
        body = r.read(4000).decode("utf-8", "ignore")
        return r.status == 200 and "#EXTM3U" in body and r.headers.get("Access-Control-Allow-Origin") == "*"
    except Exception:
        return False

feats = json.load(open(sys.argv[1]))["features"]
cand = []
for f in feats:
    p = f["properties"]; lon, lat = f["geometry"]["coordinates"][:2]; name = p.get("name") or ""
    if p.get("url_type") != "hls" or not p["url"].startswith("https://"):
        continue
    if p["source_family"] == "vegvesen_video":
        m = re.match(r"NO - (.+?) - (.+?)(?: mot (.+?))? \((\w+)\)$", name)
        if not m or m.group(1) in NO_SKIP_COUNTY or NO_SKIP.search(name):
            continue
        title = m.group(2) + (" → " + m.group(3) if m.group(3) else "") + " (" + m.group(4) + ")"
        cand.append([title, m.group(1) + ", Norway", p["url"], round(lat, 3), round(lon, 3), "Europe/Oslo", "Statens vegvesen"])
    elif p["source_family"] == "deldot" and DE_KEEP.search(name):
        cand.append([name.replace("Delaware ", "").title(), "Delaware coast", p["url"], round(lat, 3), round(lon, 3),
                     "America/New_York", "DelDOT"])
with ThreadPoolExecutor(12) as ex:
    ok = [c for c, good in zip(cand, ex.map(lambda c: live(c[2]), cand)) if good]
print(len(ok), "of", len(cand), "candidates are live")

dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "streams.js")
src = open(dst).read()
base = json.loads(src[src.index("["):src.rindex("]") + 1])
base = [s[:5] + ["America/Los_Angeles", "Caltrans"] for s in base if len(s) == 5 or s[6] == "Caltrans"]
allx = base + ok
with open(dst, "w") as f:
    f.write("/* Live video cameras, public HLS: Caltrans (tools/make_streams.py), Statens vegvesen and DelDOT\n"
            "   (tools/make_world_streams.py). [title, place, url, lat, lon, time zone, credit] */\nvar STREAMS = %s;\n"
            % json.dumps(allx, ensure_ascii=False, separators=(",", ":")))
print(len(allx), "streams ->", dst)
for s in ok: print("  ", s[1], "-", s[0])
