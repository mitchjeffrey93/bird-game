# iPhone app

The app is the game in `../site`, packed inside a small native shell ([Capacitor](https://capacitorjs.com)). The shell adds the one-off upgrade, Game Center and a safe copy of the player's progress. Needs Node 24 and Xcode 27.

```
npm ci
npm run build                 # copies the game into the app, leaving out media not cleared for sale
open ios/App/App.xcodeproj
```

- `build_www.py` makes the app's copy of the game. It stops if any photo or call isn't CC BY, CC BY-SA or CC0.
- `web/app.js` links the game to the phone. The website doesn't load it, so the website stays fully open.
- `ios/App/App/` holds the native side: `StorePlugin`, `ScoreboardPlugin` and `GameViewController` (saved progress).
- `ios/App/AppUITests` plays the app in a simulator with a pretend App Store. The "iPhone app" check runs it on every pull request and keeps screenshots.

## What App Store Connect needs
These can't be changed once the app is created, so settle them first.

| Thing | Value in the code |
|---|---|
| Bundle ID | `com.namethatbirb.app` |
| In-app purchase | Non-consumable, `com.namethatbirb.app.unlock` |
| Daily scoreboard | Recurring, ID `daily_score`, best score, high to low, 0 to 40, starts 16:00 UTC any day, lasts 1 day, restarts every 1 day |
| Weekly scoreboard | Recurring, ID `weekly_score`, best score, high to low, 0 to 280, starts 16:00 UTC on a Sunday, lasts 7 days, restarts every 7 days |

16:00 UTC is midnight in Perth, the last place in Australia to finish a day. The app checks the board's start time before sending a score, so a different start time means no scores arrive.

## Before it can be sold
The region lists and "Where" text come from the eBird API, which bans commercial use. They need rebuilding from the CC BY eBird dataset on GBIF (doi.org/10.15468/aomfnb).
