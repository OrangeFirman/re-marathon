"""Scroll benchmark in headless Edge/Chrome: frame times while scrolling 90 px per frame.

  python bench.py <url> <WxH> '[["label", "extra css", "tab id or null"], ...]'

Each variant can inject CSS (to switch an effect off and bisect a slowdown) and open a tab
(files, timeline, tiers, records, larp). Target: avg under 10 ms, no repeated long frames.
"""
import json, sys
from cdp import Browser

url, size = sys.argv[1], sys.argv[2]
variants = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [["files", "", None]]
w, h = (int(x) for x in size.split("x"))
JS = r"""(async () => {
  const out = {};
  for (const [label, css, view] of %s) {
    let st = document.getElementById('bst'); if (!st) { st = document.createElement('style'); st.id = 'bst'; document.head.appendChild(st); }
    st.textContent = css || '';
    if (view && document.getElementById('tab-' + view)) document.getElementById('tab-' + view).click();
    scrollTo(0, 0); await new Promise(r => setTimeout(r, 600));
    const d = []; let last = performance.now();
    await new Promise(res => { function k(t) { d.push(t - last); last = t; scrollBy(0, 90); if (d.length > 120) res(); else requestAnimationFrame(k); } requestAnimationFrame(k); });
    d.shift(); d.sort((a, b) => a - b);
    out[label] = { avg: +(d.reduce((a, b) => a + b, 0) / d.length).toFixed(1), p90: +d[Math.floor(d.length * .9)].toFixed(1), max: +d[d.length - 1].toFixed(0) };
  }
  return JSON.stringify(out);
})()"""
b = Browser(w, h)
try:
    b.goto(url, 4)
    print(json.dumps(json.loads(b.eval(JS % json.dumps(variants))), indent=1))
finally:
    b.close()
