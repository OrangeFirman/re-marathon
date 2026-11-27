"""Screenshot the tracker in headless Edge/Chrome with progress seeded into localStorage.

  python shot.py <url> <WxH> '<localStorage json>' out.png ["js to run before the shot"]

Example seed: '{"re-marathon:done":{"re1":"2026-11-27T11:00:00Z"},"re-marathon:rate":{"re1":5}}'
"""
import base64, json, sys, time
from cdp import Browser

url, size, seed, out = sys.argv[1:5]
js = sys.argv[5] if len(sys.argv) > 5 else None
w, h = (int(x) for x in size.split("x"))
b = Browser(w, h)
try:
    b.goto(url.split("#")[0], 2)
    b.eval(f"const s={seed}; for (const k in s) localStorage.setItem(k, JSON.stringify(s[k])); 1")
    b.goto(url, 3.5)
    if js: b.eval(js); time.sleep(1.5)
    shot = b.call("Page.captureScreenshot", {"format": "png"})
    open(out, "wb").write(base64.b64decode(shot["data"]))
    print("saved", out)
finally:
    b.close()
