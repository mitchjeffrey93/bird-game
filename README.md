# Name That Bird

A bird memory game for Australian regions. Look at a bird's photos (or listen to its call) and name it, with up to three clues.

The daily game comes first: one go a day at 10 Australian birds, the same for everyone, with a streak and a result to share. Its birds are listed in `site/daily.json`. `python3 scripts/daily_schedule.py` adds more days without changing the ones already there; change `DAYS` first.

Extra rounds are scored too. Practice (calls only, multiple choice, or calls with choices) has no points, isn't logged, and can focus on missed birds. "All Australian birds" is worked out in the page from the 16 regions in `birds.json`.

Edit `scripts/game.js` and the CSS files, then run `python3 scripts/build_page.py` to rebuild `site/index.html`.

- `site/` is the whole game: `index.html`, `birds.json`, photos in `img/` and calls in `snd/`. Netlify publishes this folder.
- `app/` is the iPhone app, built from `site/`. See `app/README.md`.
- `scripts/` holds the data pipeline (eBird species lists, iNaturalist photos, xeno-canto calls). API keys are not stored here; replace `YOUR_EBIRD_KEY` and `YOUR_XENOCANTO_KEY` when running.

## Photo and call rights
`rights-register.csv` lists every photo and call with its creator, licence, source and whether it is cleared for a paid app. `scripts/open_media.py` finds openly licensed media (CC BY and CC0) and rebuilds the site from the reviewed choices in `scripts/media_choices.json`.

Anything marked `nc` or `soundNc` in `site/birds.json` is licensed for non-commercial use only. It is fine on the free website but must be left out of a paid app. The species lists and "Where" text come from the eBird API, which also bans commercial use.

## Credits
Species lists from eBird. Photos from iNaturalist contributors and calls from iNaturalist and xeno-canto recordists, under the Creative Commons licences credited in the game. Descriptions from Wikipedia (CC BY-SA).
