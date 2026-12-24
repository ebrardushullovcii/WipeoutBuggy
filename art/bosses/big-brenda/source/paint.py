"""Flat art for Big Brenda. python paint.py   (Pillow and NumPy)"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
NAVY, GOLD, CREAM, RED, TEAL, ORANGE, PINK = '#12294a', '#ffb52a', '#fff4e0', '#e0302a', '#12a5a8', '#ff8a1f', '#ff3d8b'
S = 2


def new(w, h): im = Image.new('RGBA', (w * S, h * S)); return im, ImageDraw.Draw(im)


def save(im, name):
    """Shrinks the picture and bleeds its colour outwards, so soft edges stay clean."""
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS); a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255
    rgb = Image.fromarray(np.uint8(np.clip(a[..., :3] * al, 0, 255))).filter(ImageFilter.GaussianBlur(5)); w = np.asarray(Image.fromarray(np.uint8(al[..., 0] * 255)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)[..., None] / 255
    far = np.asarray(rgb) / np.maximum(w, .02); out = np.where(al > .6, a[..., :3], far); Image.fromarray(np.uint8(np.clip(np.concatenate([out, a[..., 3:]], 2), 0, 255))).save(os.path.join(OUT, name + '.png'))


def text(d, x, y, t, size, fill, layers=(), spread=0):
    f = ImageFont.truetype(FONT, size * S); w = [f.getlength(c) + spread * S for c in t]; q = x * S - sum(w) / 2
    for grow, dx, dy, col in list(layers) + [(0, 0, 0, fill)]:
        p = q
        for c, k in zip(t, w): d.text((p + k / 2 + dx * S, y * S + dy * S), c, col, f, 'mm', stroke_width=round(grow * S), stroke_fill=col); p += k


def flower(d, x, y, r, c, mid, rot=0):
    for i in range(6): a = math.tau * i / 6 + rot; px, py = x + math.cos(a) * r * .62, y + math.sin(a) * r * .62; d.ellipse([(px - r * .4) * S, (py - r * .4) * S, (px + r * .4) * S, (py + r * .4) * S], c)
    d.ellipse([(x - r * .33) * S, (y - r * .33) * S, (x + r * .33) * S, (y + r * .33) * S], mid)


def heart(cx, cy, r, n=80):
    out = []
    for i in range(n): t = math.tau * i / n; out.append(((cx + r * math.sin(t) ** 3) * S, (cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) * S))
    return out


im, d = new(1536, 340); text(d, 768, 166, '1ST PLACE', 214, GOLD, [(16, 0, 7, '#0d1f45'), (5, 0, 5, '#b9700f')], 10); save(im, 'sash')
# the bare behind: a heart with a soft edge and a shine on both cheeks
y, x = np.mgrid[0:2048, 0:2048]; m = Image.new('L', (2048, 2048)); ImageDraw.Draw(m).polygon(heart(512, 480, 440), 255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
col = np.zeros((2048, 2048, 4), np.float32); col[..., :3] = (255, 61, 139); col[..., 3] = m
for cx in (330, 694): k = np.exp(-((x / S - cx) / 85) ** 2 - ((y / S - 300) / 52) ** 2)[..., None] * .75; col[..., :3] += (np.array((255, 176, 206)) - col[..., :3]) * k
save(Image.fromarray(np.uint8(col)), 'behind')
for name, big, small in (('rosette', '1ST', 'PRIZE'),):
    im, d = new(512, 512); d.ellipse([8 * S, 8 * S, 504 * S, 504 * S], CREAM); d.ellipse([26 * S, 26 * S, 486 * S, 486 * S], outline=RED, width=12 * S)
    text(d, 256, 226, big, 158, RED, [(9, 0, 5, NAVY)], 2); text(d, 256, 366, small, 62, NAVY); save(im, name)
# what the feathers were hiding all these years
im, d = new(700, 640); d.polygon(heart(350, 300, 270), '#c9242c'); d.line([(80 * S, 430 * S), (620 * S, 170 * S)], '#2a3f6e', 20 * S)
d.polygon([(620 * S, 170 * S), (572 * S, 150 * S), (596 * S, 214 * S)], '#2a3f6e'); d.polygon([(60 * S, 355 * S), (640 * S, 355 * S), (610 * S, 420 * S), (640 * S, 485 * S), (60 * S, 485 * S), (90 * S, 420 * S)], CREAM, '#2a3f6e', 10 * S); text(d, 350, 418, 'KEITH', 96, '#2a3f6e', (), 6); save(im, 'tattoo')
# egg flowers, wraps around once
im, d = new(1024, 512); rnd = np.random.default_rng(5); pts = []
for j, (y, n) in enumerate(((92, 5), (200, 6), (318, 6), (428, 5))):
    for i in range(n): pts.append(((i + .5 * (j % 2)) * 1024 / n + rnd.uniform(-14, 14), y + rnd.uniform(-14, 14), rnd.uniform(48, 68), (i + j) % 2))
for x, y, r, k in pts:
    for ox in (-1024, 0, 1024): flower(d, x + ox, y, r, (TEAL, ORANGE)[k], (GOLD, CREAM)[k], x)
save(im, 'eggflowers')
im, d = new(420, 420); [d.rounded_rectangle([(210 - a) * S, (210 - b) * S, (210 + a) * S, (210 + b) * S], 50 * S, '#f2b98a') for a, b in ((195, 72), (72, 195))]; d.rounded_rectangle([142 * S, 142 * S, 278 * S, 278 * S], 20 * S, '#ffd9b0')
[d.ellipse([(x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S], '#c98a5c') for x in (40, 75, 110, 310, 345, 380) for y in (180, 210, 240)]; save(im, 'plaster')
im = Image.new('RGB', (512, 512), '#0c7f86'); st = Image.new('RGBA', (150, 150)); ImageDraw.Draw(st).ellipse([48, 8, 102, 142], '#1bb3b6'); ImageDraw.Draw(st).ellipse([60, 18, 84, 100], '#3fcaca')      # chunky knit, tiles
for y in range(-128, 640, 64):
    for x in range(-128, 640, 128):
        for dx, r in ((32, 24), (96, -24)): q = st.rotate(r, Image.BICUBIC); im.paste(q, (x + dx - 75, y - 75), q)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, 'vest.png'))
im, d = new(1024, 512); rnd = np.random.default_rng(3); y0 = 250      # cracks, same layout as the flowers
def crack(x, y, dx, dy, n, w):
    p = [(x, y)]
    for i in range(n): x += dx + rnd.uniform(-9, 9); y += dy + (15 if i % 2 else -15) * (abs(dx) > abs(dy)); x += (15 if i % 2 else -15) * (abs(dy) >= abs(dx)); p.append((x, y))
    d.line([(a * S, b * S) for a, b in p], '#5b3a2a', round(w * S), 'curve'); return p
ring = [(i * 32, y0 + (24 if i % 2 else -24) + rnd.uniform(-8, 8)) for i in range(33)]; ring[-1] = (1024, ring[0][1]); d.line([(a * S, b * S) for a, b in ring], '#5b3a2a', 11 * S, 'curve')
for i in range(2, 32, 4): x, y = ring[i]; q = crack(x, y, rnd.uniform(-7, 7), rnd.choice([-24, 24]), 5, 7); crack(*q[2], rnd.choice([-20, 20]), 5, 3, 5)
save(im, 'eggcracks')
im, d = new(512, 640); d.rounded_rectangle([6 * S, 6 * S, 506 * S, 634 * S], 14 * S, '#fff8ea'); text(d, 256, 96, 'JUDGE', 104, RED)
for i, t in enumerate(('EGGS', 'HAIR', 'BOOTS')): text(d, 176, 230 + i * 90, t, 58, NAVY); d.line([(356 * S, (230 + i * 90) * S), (386 * S, (258 + i * 90) * S), (440 * S, (196 + i * 90) * S)], '#16a3a6', 16 * S, 'curve') if i < 1 else [d.line([((370 + a) * S, (204 + i * 90) * S), ((426 - a) * S, (256 + i * 90) * S)], RED, 16 * S) for a in (0, 56)]
d.line([(60 * S, 520 * S), (450 * S, 520 * S)], NAVY, 6 * S); text(d, 256, 572, 'FIRED!', 70, RED); save(im, 'clipboard')
im, d = new(576, 1024)      # under her boots, toes up
for i in range(5): y = 215 + i * 78; d.line([(70 * S, (y + 46) * S), (288 * S, y * S), (506 * S, (y + 46) * S)], '#4d76a8', 30 * S, 'curve')
for x in (108, 288, 468): d.rounded_rectangle([(x - 58) * S, 66 * S, (x + 58) * S, 150 * S], 34 * S, '#4d76a8')
for y in (700, 960): d.rounded_rectangle([118 * S, (y - 14) * S, 458 * S, (y + 14) * S], 14 * S, '#4d76a8')
d.ellipse([108 * S, 728 * S, 468 * S, 932 * S], GOLD); d.ellipse([122 * S, 742 * S, 454 * S, 918 * S], NAVY); text(d, 288, 788, 'SIZE', 50, CREAM); text(d, 288, 860, '94', 92, GOLD); save(im, 'sole')
print('painted')
