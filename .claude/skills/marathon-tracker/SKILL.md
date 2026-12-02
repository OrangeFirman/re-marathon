---
name: marathon-tracker
description: Build, extend, restyle or verify the Resident Evil Marathon tracker in this repo (a single-page checklist of every game and film in a franchise with ratings, tier lists, records, a story timeline and a trivia quiz), or start a tracker for another franchise from it. Use for any change to src/template.html, src/data.json, src/lore.json, the hero art pipeline, textures, or when checking how the page looks or performs.
---

# Marathon tracker

A static page: `src/build.py` injects `src/data.json`, `src/quiz.json`, `src/lore.json` and `src/dates_meta.json` into `src/template.html` and writes `index.html`. There is no framework and no bundler. Everything (CSS, markup, JS) lives in `template.html`, and the page works offline from `file://`. Always edit `src/`, then run `python build.py` from `src/`. Never hand-edit `index.html`.

## Map of the code

| Area | Where |
|---|---|
| Design tokens, texture rule, shape rule | top of the `<style>` block in `template.html` (the comment explains the direction) |
| Hero (next entry's 16:9 art + logo) | `renderHeader()`, `#heroArt`, `#heroNext` |
| Status band (vitals ECG, floor-plan map, next-up cards) | `renderHeader()`, the ECG IIFE near the end |
| Files view (rows, compact mode, search and filters, paper sheets, notes) | `rowHTML()`, `renderFiles()`, `filesOf()`, `visible()` |
| Tier lists (tap or drag and drop) | `renderTiers()`, the `drag` object and pointer handlers below it |
| Records (a Steam-style achievements list) | `RECS`, `renderRecords()` |
| Timeline (the strand, scrubber, spoiler gating) | `LORE`, `ERAS`, `STRAND_FS` (WebGL tissue and venom goo), `strandX()` (must match the shader's `sx()`), `paintNodes()`, `renderScrub()`, `lorePanel()`, `sealedRecord()` |
| Larp Test quiz | `startQuiz()` onward; questions come from `make_quiz.py` → `quiz.json` |
| Saving | `persist()` (localStorage, plus the artifact `db` capability when present), the save code `REM1:` (old codes must keep loading) |

## Data

`data.json` holds one object per entry: `id`, `cat` (`game` / `anim` / `live`), `tier` (`core` / `side` / `hate`; `hate` is optional and not counted unless the user turns it on), `title`, `date` (release, used for order), `plat`, `hrs` or `mins`, `note`, `tag`, `pc` (`[kind, label]`), `how`, `mods`, `tips`, `trivia`. `build.py` adds `hero: 1` and `logo: 1` when the files exist.

`lore.json` holds story events: `id`, `k` (sort key, in-story date), `when` (display), `era` (a key of `ERAS` in the template), `t`, `d` (2 or 3 sentences), `src` (the entry ids that reveal it). An event is "known" once any `src` entry is cleared, and spoiler-free mode hides events that aren't known. Write lore from solid knowledge only. Hedge or leave out what you can't confirm, and flag uncertain entries to the user.

Covers live in `images/<id>.jpg` (`fetch_covers.py`, from Wikipedia). Hero banners and logos live in `images/heroes/<id>.jpg` and `images/logos/<id>.webp`.

## Hero art pipeline (SteamGridDB)

1. Find each game's SteamGridDB page and collect a few hero and logo file names. The site's internal API is off-limits to scripts, so browse it in a browser (built-in browser or Claude in Chrome) and read the `cdn2.steamgriddb.com/hero/...` links and `logo_thumb` image sources from the DOM.
2. Download thumbnails (`hero_thumb`, `logo_thumb`) and build contact sheets with `scripts/contact_sheet.py`. Pick by eye: textless heroes, the subject off-center, not too bright. Bad picks look cheap at 21:9: pixel art, collages, busy key art.
3. Put the choices in `src/art.json` (`{"<id>": {"sgdb": gameId, "hero": file, "logo": file|null}}`) and run `src/fetch_heroes.py`. It resizes heroes to 2560 px JPEG and logos to WebP.
4. Films and games with no good art get no hero file. The page then falls back to a blurred, graded cover. Entries can borrow a parent game's hero and set their own title in type (`logo: null`).
5. Ask before downloading. Keep the footer credit to the SteamGridDB community.

## Design rules (the user has signed off on these; keep them)

- **Direction:** a cinematic case file. A quiet, modern interface against Resident Evil grit. The hero is the one big image. Only the vitals screen and the timeline strand glow.
- **Shapes:** everything is a sharp rectangle (`border-radius: 0` globally). Circles appear only as 6 px status dots and as timeline nodes. Don't mix in pills or rings.
- **Texture:** grit comes from real images in `images/tex/` (made with `scripts/make_textures.py`). That means dark paper for the page and panels (`.panel`), light paper for typed memos (`.pcbody`), worn ink masked onto printed titles (`.inked`, and the `<span>` inside `.sec-h h2`), and rubber-stamp ink on CLEARED. **Never** lay grain or noise over content, and never use scanlines or scratch lines on panels (both were rejected as hurting readability).
- **Colour:** blood red for titles and the single primary action, map blue for cleared or known, brass for numerals and small labels, warm neutrals for the rest.
- **Type:** IM Fell English SC for display, Archivo for the interface (its condensed width, `font-stretch: 62%`, for red section heads), Courier Prime only on the typed paper.
- **Secondary controls stay quiet.** The paper-sheet toggles (PC setup, Tips, Trivia, Note) are plain text buttons with a chevron. Gold corner frames on them were rejected because they pulled attention.
- **Copy:** sentence case, no trailing periods on labels, no middle-dot meta strings (lay meta out as separate spans), no exclamation marks.
- **Layout on wide screens:** the hero darkening is anchored to the content column (`calc(50% ± …)`), so text stays legible at 21:9. Always check 3440×1440.

## Performance rules

Things that made the page crawl before: `backdrop-filter`, `background-attachment: fixed`, SVG `feTurbulence` used as a background, SVG filters over a tall area, canvas `shadowBlur`, and redrawing large SVG on every interaction. Instead:
- Textures are static image files.
- The vignette is a fixed pseudo-element.
- The timeline strand is a WebGL fragment shader rendered below device resolution, paused offscreen and when the tab is hidden, and `tuneGL()` lowers its resolution if frames slip past ~29 ms. Add `?strandfixed` to the URL to turn the tuner off for screenshots. The 2D ribbons are the no-WebGL fallback.
- Rows use `content-visibility: auto`.
- The ECG draws its grid once to an offscreen canvas and fakes its glow with a wide translucent stroke.

## Verify every change

The app's preview pane throttles animation frames when not fronted, and it's narrow, so don't trust it for timing or desktop layout. Instead:
1. Serve: `.claude/launch.json` (one folder up) runs `python -m http.server 8765 --directory re-marathon`.
2. Screenshots with progress seeded: `python scripts/shot.py <url> 1440x900 '<localStorage json>' out.png [js-to-run]`. Do 1440×900, 3440×1440 and 390×844.
3. Scroll benchmark: `python scripts/bench.py <url> 1440x900 '[["files","",null],["timeline","","timeline"]]'`. The target is an average under 10 ms a frame with no repeated long frames. Pass extra CSS per variant to bisect a slowdown.
4. Check the console for errors across all five tabs. 403s from the live mod-date APIs (Nexus, GitHub) are rate limits, not page bugs.

## Starting a tracker for another franchise

Copy the repo, then replace `data.json` (same schema), `lore.json`, `quiz.json` (through `make_quiz.py`), `RECS`, `RATES` names, `ERAS`, the hero copy and the map floors (`CATS`). Run `fetch_covers.py`, then the hero pipeline. Rethink the design direction for the new world, and don't reuse the RE case-file look as-is: keep the shape, texture and performance rules, and pick new materials, palette and display type.
