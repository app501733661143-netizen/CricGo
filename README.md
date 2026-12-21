# CricGo

Cricket events from [cricgo.pro](https://cricgo.pro/) in the Event_match `matches.json` format.

**App URL:** `https://raw.githubusercontent.com/app501733661143-netizen/CricGo/main/matches.json`

- Fields: `eventTitle`, `matchTime` (UTC+6, ISO), `team1Logo`, `team2Logo`, `team1Title`, `team2Title`, `streamLink`, `isHot` (live).
- `streamLink` holds channel page URLs (no video streams) in multi-link format `Name,,url<Capture>,)Name,,url<Capture>`.
- Updates every 15 minutes. If the site is down, the old file is kept.
