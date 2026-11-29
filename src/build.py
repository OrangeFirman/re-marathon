"""Build the tracker.

  python build.py                      -> ../index.html (standalone page you can double-click)
  python build.py <publish page path>  -> also writes the skeleton-less page used for the online artifact
"""
import base64, json, sys
from pathlib import Path

here = Path(__file__).parent
data = json.loads((here / "data.json").read_text(encoding="utf-8"))
meta_file = here / "dates_meta.json"
meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
quiz = json.loads((here / "quiz.json").read_text(encoding="utf-8"))
lore = json.loads((here / "lore.json").read_text(encoding="utf-8"))
# mark which entries have hero art and a logo (from fetch_heroes.py)
for it in data:
    if (here.parent / "images" / "heroes" / f"{it['id']}.jpg").exists(): it["hero"] = 1
    if (here.parent / "images" / "logos" / f"{it['id']}.webp").exists(): it["logo"] = 1

def blob(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

tier_covers = {}
for it in data:
    cover = here.parent / "images" / f"{it['id']}.jpg"
    if cover.exists():
        tier_covers[it["id"]] = base64.b64encode(cover.read_bytes()).decode("ascii")

# Inline the stamp mask so a double-clicked file can render it.
stamp_mask = here.parent / "images" / "tex" / "stamp.png"
stamp_url = "data:image/png;base64," + base64.b64encode(stamp_mask.read_bytes()).decode("ascii")
html = ((here / "template.html").read_text(encoding="utf-8")
        .replace("__DATA__", blob(data))
        .replace("__META__", blob(meta))
        .replace("__QUIZ__", blob(quiz))
        .replace("__LORE__", blob(lore))
        .replace("__TIER_COVERS__", blob(tier_covers))
        .replace("__STAMP_MASK__", stamp_url))

head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
        'body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')
(here.parent / "index.html").write_text(head + html + "</body></html>", encoding="utf-8")
print(len(data), "items ->", here.parent / "index.html")

if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(html, encoding="utf-8")
    print("publish page ->", sys.argv[1], len(html), "bytes")
