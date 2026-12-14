# The Dynasty

A basketball team-building game. Spin a franchise and a decade, draft real NBA players from 1980 to today, pick a coach and a play style, then simulate an 82-game season with playoffs and awards.

- `index.html` is the whole game (plain HTML, CSS and JavaScript, no build step).
- `data.json` holds every player season since 1979–80, with ratings and skill tags.
- `tools/build_data.py` rebuilds `data.json` from the Basketball-Reference datasets by sumitrodatta (`Player Totals.csv`, `Advanced.csv`, `Player Play By Play.csv`, `Team Abbrev.csv`).

Saves live in the browser on each device. Hosted on Vercel as a static site.
