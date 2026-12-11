# Resident Evil Marathon

[Open the tracker](https://orangefirman.github.io/re-marathon/)

A browser-first marathon tracker for the Resident Evil series, from the original games and remakes through films, animated features, side stories, and oddities. Pick a route, mark entries complete, and keep the whole run in one place.

![Resident Evil Marathon tracker](images/heroes/re2r.jpg)

## What it tracks

- Completion, ratings, play logs, and personal notes for every entry
- Core and full-release routes, with optional side stories and films
- A progress map, next-up picks, tier boards, and a spoiler-aware timeline
- Fan ports, recompilations, mods, and PC setup notes where they exist
- A quiz, route pins, skips, and backup and restore for saved progress

Progress is stored in the browser. Use **Files** in the tracker to download a backup before moving to another browser or device. The public site works offline after its local assets load, with live mod dates refreshed when a connection is available.

## Run it locally

Open `index.html` directly for the simplest offline copy. A local server is better when testing network-backed date refreshes:

```powershell
python -m http.server 8000
```

Then open <http://localhost:8000>.

## Update the catalog

The published page is built from the editable files in `src/`:

- `src/data.json` holds the catalog, route tags, notes, mods, and trivia.
- `src/lore.json` holds the spoiler-aware timeline.
- `src/quiz.json` holds the quiz questions.
- `src/template.html` holds the page layout and application code.

To refresh external mod dates and rebuild the page:

```powershell
cd src
python update_dates.py
python build.py
```

The build writes the deployable page to `index.html`.

## Fan projects and setup notes

The tracker links to unofficial community projects such as SHRP, the public Sweet Home Recompilation Project release. These projects require your own legally obtained game files. Their authors, licences, and system requirements belong to their own release pages.

## Credits

Resident Evil and its characters belong to Capcom and the respective rights holders. Game, film, and community-project artwork remains credited to its original sources in the tracker. This repository is an unofficial fan-made reference and tracking tool.
