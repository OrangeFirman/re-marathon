RESIDENT EVIL MARATHON - local copy

Open it
  Double-click index.html. It opens in your default browser and works offline,
  except for the fonts and the live mod dates.

Where progress is saved
  In the browser you open it with. Chrome and Edge each keep their own copy.
  Use Backup & restore in Files to download or copy a backup. Load it in
  another updated copy of the tracker to transfer clears, ratings, play logs,
  quiz progress and the marathon route. Older REM1 save codes still load.
  Restoring a backup keeps the previous local save available for rollback.

Mod dates
  The page checks Nexus Mods and GitHub for fresh "Updated" dates each time it
  loads (cached for 6 hours). ModDB dates come from the last build.
  To refresh everything, including ModDB:
      cd src
      python update_dates.py
      python build.py

Files
  index.html          the tracker
  images/             cover art
  src/data.json       every game and film, PC notes and mods
  src/template.html   the page design and code
  src/build.py        rebuilds index.html from the two files above
  src/update_dates.py refreshes mod and fan-port dates
  src/make_quiz.py    the Larp Test questions; edit, run it, then run build.py
  src/fetch_heroes.py downloads the hero banners and logos from SteamGridDB into
                      images/heroes and images/logos; src/art.json says which image
                      each entry uses (rerun build.py afterwards)
  images/tex/         the paper, card and ink textures
  src/lore.json       the Timeline tab: story events, in story order. "src" lists
                      the entries that reveal each one (for spoiler-free mode)
