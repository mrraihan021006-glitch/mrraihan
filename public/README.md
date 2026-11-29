# Adobe Tracker — update (v2, 2026-11-29)

Built from Raihan's ORIGINAL `index.html` — the Live Search UI is untouched
(header, Support button, dark/light toggle, Developer Profile drawer, hero,
search card, results, footer). Only additions were made, nothing redesigned.

## What changed (minimal additions only)
- **Trending is the default view.** A small Trending / Live Search switch sits
  above the search card. Trending shows 60 ready-made lists (6,000 entries)
  from `data/trending.json`, with search, category filter, per-list view and
  CSV/JSON download. No API key needed for Trending.
- **API Settings is a gear icon in the header**, next to Developer Profile.
  Clicking it opens a popup where the user pastes their own Apify token
  (saved only in their browser, masked, Save / Verify / Clear).
- **Live Search uses the user's key first**, then the demo keys in the code.
  Only if ALL keys fail does the popup appear saying "Set your API key first",
  and the search retries after saving.
- **Trending works even when the HTML is opened directly in a browser:**
  `data/trending-data.js` is loaded with a script tag (fetch is blocked on
  file://), with `data/trending.json` as the fetch fallback on a web server.

## Install
Unzip into the root of repo `mrraihan` (so `public/adobe-tracker/index.html`
is replaced) and push to `main`. Cloudflare redeploys on push.

## Auto-update (Trending only)
`.github/workflows/update-trending.yml` runs daily at 02:00 UTC, fetches the
public Nextools Trending lists and rebuilds `data/trending.json`,
`data/trending.csv` and `data/trending-data.js`, committing only if changed.
Explore cannot be auto-updated (it needs a Nextools login) and is not included.
