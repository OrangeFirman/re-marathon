"""Fetch lead images (box art / posters) from Wikipedia for each item and save resized JPEGs."""
import io, json, urllib.error, sys, time, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image

data_path = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "re-checklist-builder/1.0 (personal, non-commercial)"}

def get(url):
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("Retry-After") or 0) or 30 * (attempt + 1)
                print("429, waiting", wait); time.sleep(wait); continue
            raise
    raise RuntimeError("gave up " + url)

items = json.loads(data_path.read_text(encoding="utf-8"))
cache = {}
missing = []
for it in items:
    dest = out_dir / f"{it['id']}.jpg"
    if dest.exists():
        continue
    title = it["wiki"]
    if title not in cache:
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "redirects": 1, "prop": "pageimages",
            "piprop": "thumbnail", "pithumbsize": 220, "pilicense": "any", "titles": title})
        js = json.loads(get("https://en.wikipedia.org/w/api.php?" + q))
        pages = js.get("query", {}).get("pages", {})
        src = None
        for p in pages.values():
            src = p.get("thumbnail", {}).get("source")
        cache[title] = src
        time.sleep(8)
    src = cache[title]
    if not src:
        missing.append((it["id"], title)); continue
    try:
        raw = get(src)
    except Exception as e:
        missing.append((it["id"], str(e)[:60])); continue
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    w = 320
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(dest, "JPEG", quality=84, optimize=True, progressive=True)
    print("ok", it["id"], im.size, src.rsplit("/", 1)[-1][:60])
    time.sleep(8)
print("MISSING:", missing)
