"""Download hero banners and logos from SteamGridDB for the hero at the top of the page.

  python fetch_heroes.py          -> images/heroes/<id>.jpg and images/logos/<id>.webp

Which image each entry uses is listed in art.json ("hero" and "logo" are SteamGridDB file
names; "sgdb" is the game's page: https://www.steamgriddb.com/game/<sgdb>). To change one,
pick another on that page, put its file name in art.json, delete the old file and rerun.
Films and anything without an entry fall back to a graded crop of the cover art.
Heroes are resized to 2560 px wide, which still looks sharp on a 21:9 screen.
"""
import io, json, sys, urllib.request
from pathlib import Path
from PIL import Image

here = Path(__file__).parent
root = here.parent
art = json.loads((here / "art.json").read_text(encoding="utf-8"))
(root / "images" / "heroes").mkdir(parents=True, exist_ok=True)
(root / "images" / "logos").mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "re-marathon-tracker/1.0 (personal, non-commercial)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()

for id, a in art.items():
    dest = root / "images" / "heroes" / f"{id}.jpg"
    if a.get("hero") and not dest.exists():
        im = Image.open(io.BytesIO(get("https://cdn2.steamgriddb.com/hero/" + a["hero"]))).convert("RGB")
        if im.width > 2560:
            im = im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS)
        im.save(dest, "JPEG", quality=80, optimize=True, progressive=True)
        print("hero", id, im.size, dest.stat().st_size // 1024, "KB")
    dest = root / "images" / "logos" / f"{id}.webp"
    if a.get("logo") and not dest.exists():
        im = Image.open(io.BytesIO(get("https://cdn2.steamgriddb.com/logo/" + a["logo"]))).convert("RGBA")
        im = im.crop(im.getbbox() or (0, 0, im.width, im.height))
        im.thumbnail((960, 360), Image.LANCZOS)
        im.save(dest, "WEBP", quality=90, method=6)
        print("logo", id, im.size, dest.stat().st_size // 1024, "KB")
