# Name That Bird

A bird memory game for Australian regions. Look at a bird's photos (or listen to its call) and name it, with up to three clues.

- `site/` is the whole game: `index.html`, `birds.json`, photos in `img/` and calls in `snd/`. Netlify publishes this folder.
- `scripts/` holds the data pipeline (eBird species lists, iNaturalist photos, xeno-canto calls). API keys are not stored here; replace `YOUR_EBIRD_KEY` and `YOUR_XENOCANTO_KEY` when running.

## Credits
Species lists from eBird. Photos from iNaturalist contributors and calls from xeno-canto recordists, under the Creative Commons licences credited in the game. Descriptions from Wikipedia (CC BY-SA). For personal, non-commercial use.
