# iPad Dashboard (standalone)

A single-page dashboard for an old iPad (iOS 12 Safari, ES5 only). No server and no Mac needed:

- Clock, weather (Open-Meteo, no API key), ISS tracker (wheretheiss.at, map from Natural Earth), live views (Himawari / GOES satellites, foto-webcam.eu cams, random Panoramax street views) or pixel-art scenes, focus timer,
  to-do list, time-zone strip and quote of the day.
- Settings (⚙ bottom-right) are saved on the iPad.
- Works offline: the page uses an AppCache manifest (`offline.appcache`), the offline cache
  iOS 12 supports. Weather shows the last forecast until there's internet again.

## Install on the iPad
Open the site in Safari → Share → Add to Home Screen, then open it from the new icon once
while online so it saves its offline copy.

## Changing it
Edit the files, run `python3 make_manifest.py` (updates the version in `offline.appcache`),
then commit and push. The iPad picks up the new version the next time it's online.

The pixel-art scenes are drawn by `tools/make_gifs.py` (needs Pillow: `pip3 install pillow`);
run it, then `python3 make_manifest.py`, to regenerate them.
