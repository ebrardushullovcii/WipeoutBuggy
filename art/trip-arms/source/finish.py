"""Sticker edges for the raw pictures in ../work: python finish.py [name ...]. Writes 512 px to ../icons and 256 px to ../../screens/img/icons, which the game imports.

Merges (the names in merges.py) get the gold seal of every super weapon behind them. Needs Pillow and NumPy."""
import math, pathlib, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parents[1]
K, N = 2, 1024
MERGES = set(re.findall(r"@icon\('([\w-]+)'", (HERE / 'source/merges.py').read_text())) if (HERE / 'source/merges.py').exists() else set()
colour = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def grow(a, r):
    r = int(r * K); m = a > .35; out = np.zeros_like(m)
    for q in (r, r * 2 / 3, r / 3, 0):
        for t in np.linspace(0, math.tau, 48, endpoint=False): out |= np.roll(np.roll(m, round(q * math.sin(t)), 0), round(q * math.cos(t)), 1)
    return np.asarray(Image.fromarray(np.uint8(out * 255)).filter(ImageFilter.GaussianBlur(1.6))) / 255.


def lay(under, rgb, a):
    a = a[..., None]; under[..., :3] = rgb * a + under[..., :3] * (1 - a); under[..., 3:] = np.maximum(under[..., 3:], a)


def seal(r, q, cy, n=16):
    im = Image.new('L', (N, N)); ImageDraw.Draw(im).polygon([((256 + (r if i % 2 == 0 else r * q) * math.sin(i * math.pi / n)) * K, (cy - (r if i % 2 == 0 else r * q) * math.cos(i * math.pi / n)) * K) for i in range(2 * n)], 255)
    return np.asarray(im) / 255.


for raw in sorted((HERE / 'work').glob('*.png')):
    n = raw.stem
    if n.startswith('try') or (len(sys.argv) > 1 and n not in sys.argv[1:]): continue
    im = Image.open(raw).convert('RGBA'); im = im.crop(Image.fromarray(np.uint8((np.asarray(im)[..., 3] > 40) * 255)).getbbox())
    k = (512 - 2 * (34 if n in MERGES else 27)) * K / max(im.size); p = im.convert('RGBa').resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert('RGBA')
    flat = Image.new('RGBA', (N, N)); flat.paste(p, ((N - p.width) // 2, (N - p.height) // 2)); x = np.asarray(flat) / 255.; a, rgb = x[..., 3], x[..., :3]
    grey = rgb.mean(-1, keepdims=True); rgb = np.clip((np.clip(grey + (rgb - grey) * 1.22, 0, 1) - .5) * 1.05 + .515, 0, 1); out = np.zeros((N, N, 4))
    if n in MERGES:
        cy = 258
        for r, q, c in ((253, .86, 'fffcf2'), (245, .855, '0b1b30'), (232, .85, 'ffc21c'), (214, .85, '0b1b30'), (206, .85, '12a99b')): lay(out, colour(c), seal(r, q, cy))
        yy, xx = np.mgrid[0:N, 0:N]; rays = (np.floor(np.arctan2(yy - cy * K, xx - N / 2) / (math.tau / 32)) % 2 == 0) * seal(206, .85, cy); lay(out, colour('5fe0cf'), rays * .55)
    lay(out, colour('fffcf2'), grow(a, 17)); lay(out, colour('0b1b30'), grow(a, 11)); lay(out, rgb, a)
    big = Image.fromarray(np.uint8(out.clip(0, 1) * 255), 'RGBA').resize((512, 512), Image.LANCZOS)
    (HERE / 'icons').mkdir(exist_ok=True); big.save(HERE / f'icons/{n}.png', optimize=True); big.resize((256, 256), Image.LANCZOS).save(HERE.parent / f'screens/img/icons/{n}.png', optimize=True); print(n)
