# iPad Dashboard (standalone)

A single-page dashboard for an old iPad (iOS 12 Safari, ES5 only). No server and no Mac needed:

- Clock, weather (Open-Meteo, no API key), random street views (Panoramax), live views (Himawari / GOES satellites, foto-webcam.eu cams) or pixel-art scenes, focus timer,
  to-do list, time-zone strip and 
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

The live-view webcams come from `cams.js`; refresh that list now and then with
`python3 tools/make_cams.py`, then `python3 make_manifest.py`, commit and push.

Live video comes from scenic public road cameras listed in `streams.js` (HLS streams, which iOS
Safari plays natively): Caltrans in California, Statens vegvesen in Norway (NLOD open licence) and
DelDOT on the Delaware coast. The page picks cameras where the sun is currently up. Refresh with
`python3 tools/make_streams.py`, then `python3 tools/make_world_streams.py streams.geojson`
(streams.geojson from github.com/william-ricchiuti/Live-Environment-Streams).

Live TV: the scene setting also offers free news channels streamed openly by the broadcasters
(Al Jazeera English, DW News, France 24 English, NDTV 24x7, NDTV India). They play muted; tap the
card for sound, swipe it to change channel. The list is `TV` in index.html.

Radio: a small card plays stations from Radio Browser (radio-browser.info), a free open directory.
Tap to play / pause, swipe for the next station; pick the list (India, worldwide, genres) in ⚙.
Only https MP3/AAC streams are used, since those are what iOS Safari can play on an https page.
