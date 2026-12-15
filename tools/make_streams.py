#!/usr/bin/env python3
"""Builds streams.js: scenic Caltrans live video cameras (public HLS streams).

    python3 tools/make_streams.py            # fetches Caltrans' public camera lists
    python3 tools/make_streams.py DIR        # or uses saved cctvStatusDxx.json files in DIR

Picks in-service cameras with a video stream whose name matches a scenic place
(Lake Tahoe and the Sierra, Bay Bridge, Highway 1 on the coast...).
Each entry: [title, place, stream_url, latitude, longitude].
Then run make_manifest.py and commit.
"""
import glob, json, os, re, sys, urllib.request

DISTRICTS = ["03", "04", "05"]
SCENIC = re.compile(r"tahoe|donner|echo|summit|truckee|kingvale|soda springs|castle peak|blue canyon|whitmore|floriston|"
                    r"olympic valley|alpine meadows|kings beach|brockway|twin bridges|meyers|wrights lake|granlibakken|"
                    r"bay bridge|presidio|half moon bay|sr-1 :|pismo|avila|carmel|monterey|santa cruz|moss landing|"
                    r"aptos|capitola|cayucos|rincon", re.I)
SKIP = re.compile(r"scales|onr|offramp|onramp|_wb_|_eb_|missouri flat|placerville|forni|bedford|canal st", re.I)

def load(d):
    if len(sys.argv) > 1:
        return json.load(open(os.path.join(sys.argv[1], "cc%s.json" % d)))
    url = "https://cwwp2.dot.ca.gov/data/d%d/cctv/cctvStatusD%s.json" % (int(d), d)
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dashboard-stream-list"}), timeout=60))

out = []
for d in DISTRICTS:
    for row in load(d)["data"]:
        c = row["cctv"]; loc = c["location"]; url = (c.get("imageData") or {}).get("streamingVideoURL")
        name = loc.get("locationName", ""); place = loc.get("nearbyPlace", "")
        if not url or str(c.get("inService")).lower() != "true" or not url.startswith("https://"):
            continue
        if not SCENIC.search(name + " / " + place) or SKIP.search(name):
            continue
        title = re.sub(r"^TV\w+ -- ", "", name).replace("Hwy ", "Hwy ").strip()
        out.append([title, place, url, round(float(loc["latitude"]), 3), round(float(loc["longitude"]), 3)])
seen, uniq = set(), []
for s in out:
    if s[2] not in seen:
        seen.add(s[2]); uniq.append(s)
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "streams.js")
with open(dst, "w") as f:
    f.write("/* Caltrans live video cameras, public HLS (built by tools/make_streams.py). */\nvar STREAMS = %s;\n"
            % json.dumps(uniq, ensure_ascii=False, separators=(",", ":")))
print(len(uniq), "streams ->", dst)
for s in uniq: print("  ", s[1], "-", s[0])
