"""Contact sheets for picking SteamGridDB heroes and logos by eye.

  python contact_sheet.py candidates.json thumbs/ out_prefix

candidates.json: {"<id>": {"g": gameId, "h": [hero files...], "l": [logo files...]}}
Downloads hero_thumb/logo_thumb images into thumbs/ (skips ones already there), then writes
out_prefix0.jpg, out_prefix1.jpg ... with 8 entries per sheet: up to 4 heroes (numbered 0-3)
and 3 logos (L0-L2) on a dark red ground. Write your picks into src/art.json.
"""
import json, os, sys, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw

cand, tdir, prefix = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(tdir, exist_ok=True)
UA = {"User-Agent": "marathon-tracker/1.0 (personal)"}
jobs = []
for k, v in cand.items():
    jobs += [(f"{tdir}/{k}_h{i}.jpg", "https://cdn2.steamgriddb.com/hero_thumb/" + h.rsplit(".", 1)[0] + ".jpg") for i, h in enumerate(v.get("h", []))]
    jobs += [(f"{tdir}/{k}_l{i}.png", "https://cdn2.steamgriddb.com/logo_thumb/" + l) for i, l in enumerate(v.get("l", []))]

def get(job):
    p, u = job
    if not os.path.exists(p):
        try: open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
        except Exception: pass
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(get, jobs))

W, H, keys = 240, 78, list(cand)
for s in range(0, len(keys), 8):
    ks = keys[s:s + 8]
    sheet = Image.new("RGB", (130 + 4 * (W + 6) + 3 * 156, len(ks) * (H + 8)), (30, 30, 34)); dr = ImageDraw.Draw(sheet)
    for r, k in enumerate(ks):
        y = r * (H + 8); dr.text((4, y + 30), k, fill=(255, 255, 255)); x = 130
        for i in range(4):
            p = f"{tdir}/{k}_h{i}.jpg"
            if os.path.exists(p):
                try: im = Image.open(p).convert("RGB"); sheet.paste(im.resize((W, int(W * im.height / im.width))).crop((0, 0, W, H)), (x, y))
                except Exception: pass
            dr.text((x + 2, y + 2), str(i), fill=(255, 255, 0)); x += W + 6
        for i in range(3):
            p = f"{tdir}/{k}_l{i}.png"
            if os.path.exists(p):
                try:
                    im = Image.open(p).convert("RGBA"); im.thumbnail((150, H)); bg = Image.new("RGB", (150, H), (60, 20, 20)); bg.paste(im, (0, 0), im); sheet.paste(bg, (x, y))
                except Exception: pass
            dr.text((x + 2, y + 2), "L" + str(i), fill=(0, 255, 255)); x += 156
    sheet.save(f"{prefix}{s // 8}.jpg", quality=85)
print("sheets ->", prefix + "*.jpg")
