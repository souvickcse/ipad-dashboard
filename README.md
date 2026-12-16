# iPad Dashboard (standalone)

A single-page dashboard for an old iPad (iOS 12 Safari, ES5 only). No server and no Mac needed:

- Clock, weather (Open-Meteo, no API key), an Earth card (NASA films from the space station, or NASA EPIC photos played as a spinning globe), a top-right card
  (Hacker News top stories, road-camera video, or Earth over Asia from the Himawari-9 satellite),
  focus timer, a Light button (the whole screen as a lamp, with colours and brightness), radio, to-do list and a time-zone strip.
- A Wi-Fi button above ⚙ turns all internet use off (the cards keep their last picture).
- Settings (⚙ bottom-right) are saved on the iPad.
- Works offline: the page uses an AppCache manifest (`offline.appcache`), the offline cache
  iOS 12 supports. Weather shows the last forecast until there's internet again.

## Install on the iPad
Open the site in Safari → Share → Add to Home Screen, then open it from the new icon once
while online so it saves its offline copy.

## Changing it
Edit the files, run `python3 make_manifest.py` (updates the version in `offline.appcache`),
then commit and push. The iPad picks up the new version the next time it's online.

Live video comes from scenic public road cameras listed in `streams.js` (HLS streams, which iOS
Safari plays natively): Caltrans in California, Statens vegvesen in Norway (NLOD open licence) and
DelDOT on the Delaware coast. The page picks cameras where the sun is currently up. Refresh with
`python3 tools/make_streams.py`, then `python3 tools/make_world_streams.py streams.geojson`
(streams.geojson from github.com/william-ricchiuti/Live-Environment-Streams).

Hacker News: the front page from HN's public search API (hn.algolia.com, free, no key, allowed
from any website), refreshed every 15 minutes. Stories move up one every 10 s; swipe to move faster,
tap to open the story in Safari.

Radio: a card beside the Earth video plays stations from Radio Browser (radio-browser.info), a free open directory.
Previous / play / next / shuffle and mute buttons, swipe for the next station; pick the list (India, worldwide, genres) in ⚙.
Only https MP3/AAC streams are used, since those are what iOS Safari can play on an https page.
