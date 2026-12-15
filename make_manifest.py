#!/usr/bin/env python3
"""Regenerate offline.appcache. Run after changing any file, then commit:
the version line (a hash of all files) changing is what makes the iPad
download the new copy."""
import hashlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
files = ["index.html", "weather-icons.js", "cams.js", "streams.js", "apple-touch-icon.png"]
for sub in ("scenes",):
    files += ["%s/%s" % (sub, f) for f in sorted(os.listdir(os.path.join(HERE, sub))) if f.endswith(".gif")]
h = hashlib.sha1()
for f in files:
    h.update(open(os.path.join(HERE, f), "rb").read())
# "./" is the page itself (the address the Home Screen icon opens).
body = "CACHE MANIFEST\n# version %s\n./\n%s\nNETWORK:\n*\n" % (h.hexdigest()[:12], "\n".join(files))
open(os.path.join(HERE, "offline.appcache"), "w").write(body)
print(body)
