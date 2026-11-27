"""Generate the seamless material textures in images/tex/ (needs numpy and Pillow).

  python make_textures.py <repo root>

dark-paper.jpg  page background       dark-card.jpg  panels
paper.jpg       typed memos           ink.png        worn-ink mask for printed titles
stamp.png       rubber-stamp ink mask
Noise is filtered in the frequency domain, so every tile wraps without seams.
Keep fibres short and multidirectional; long one-way streaks read as brushed metal.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

out = Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "images" / "tex"
out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)
N = 512

def field(sx, sy):
    F = np.fft.fft2(rng.standard_normal((N, N)))
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
    F *= np.exp(-2 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
    f = np.real(np.fft.ifft2(F)); return (f - f.min()) / (f.max() - f.min())

mottle, cloud, grain, tooth = field(48, 48), field(10, 10), field(.8, .8), field(2.2, 2.2)
fib = np.zeros((N, N))
for k in range(3):
    f = field(.7, 4) if k % 2 == 0 else field(4, .7)
    fib = np.maximum(fib, np.clip((f - .62) * 6, 0, 1))
specks = (field(.9, .9) < .06).astype(float)

def paper(base, m, c, g, t, fb, sp):
    v = (mottle - .5) * m + (cloud - .5) * c + (grain - .5) * g + (tooth - .5) * t + fib * fb - specks * sp
    return Image.fromarray(np.clip(np.array(base)[None, None, :] * (1 + v[..., None]), 0, 255).astype("uint8"))

paper((20, 16, 15), .50, .30, .30, .18, .10, .25).save(out / "dark-paper.jpg", quality=88, optimize=True, progressive=True)
paper((31, 25, 23), .40, .26, .26, .16, .08, .20).save(out / "dark-card.jpg", quality=88, optimize=True, progressive=True)
paper((222, 211, 190), .10, .06, .07, .05, .035, .15).save(out / "paper.jpg", quality=86, optimize=True, progressive=True)

def mask(alpha, size=N):
    a = (np.clip(alpha, 0, 1) * 255).astype("uint8")
    return Image.fromarray(np.dstack([np.zeros((N, N, 3), "uint8"), a]), "RGBA").resize((size, size))

fine = field(.7, .7)
ink = np.clip((.55 * cloud + .45 * fine - .18) * 4.2, 0, 1) * .22 + .78
ink[(fine < .19) & (cloud < .5)] = .05
mask(ink).save(out / "ink.png", optimize=True)
mask((.55 * field(1.4, 1.4) + .45 * cloud - .18) * 3.4, 256).save(out / "stamp.png", optimize=True)
print("textures ->", out)
