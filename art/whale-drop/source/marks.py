"""Flat artwork, plain Python with Pillow and NumPy. The whale points to the top of every picture. The ring's outer edge is the hit radius, 1024 px = 17.28 m at 8 m."""
import os, math, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); T = np.load(R + '/work/outline.npz')['t']; N = 2048; K = N / 17.28; C = N / 2; OUT = R + '/decals'; os.makedirs(OUT, exist_ok=True)
NAVY, CORAL, CREAM, GOLD = (22, 34, 66), (255, 82, 48), (255, 240, 210), (255, 198, 43)
def shape(p, n):
    m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m)
    for t in p: d.polygon([tuple(q) for q in t], fill=255)
    return m.filter(ImageFilter.MaxFilter(5))
top = shape(np.stack([C - T[..., 0] * K, C + (T[..., 1] - .6) * K], -1), N)
def grow(m, r): return m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: 255 if v > 24 else 0)
def soft(m, r=3): return m.filter(ImageFilter.GaussianBlur(r))
def lay(im, m, c, a=255): im.paste(Image.new('RGBA', im.size, c + (255,)), (0, 0), m) if a == 255 else im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, v) for v in c] + [m.point(lambda v: v * a // 255)]))
def save(im, n): im.resize((1024, 1024), Image.LANCZOS).save(OUT + '/%s.png' % n)
new = lambda: Image.new('RGBA', (N, N), (0, 0, 0, 0))
# shadow
im = new(); lay(im, soft(top, 7), NAVY, 175); save(im, 'whale-shadow')
# ring
im = new(); d = ImageDraw.Draw(im); r1 = 8 * K; r0 = r1 * .885; box = lambda r: (C - r, C - r, C + r, C + r); d.ellipse(box(r1), fill=NAVY + (255,)); n = 20
for i in range(n): d.pieslice(box(r1 - 12), i * 360 / n, (i + 1) * 360 / n, fill=(CORAL if i % 2 else CREAM) + (255,))
hole = Image.new('L', (N, N), 0); q = ImageDraw.Draw(hole); d.ellipse(box(r0 + 12), fill=NAVY + (255,)); q.ellipse(box(r0), fill=255); im.putalpha(ImageChops.subtract(im.getchannel('A'), hole)); f = face('Archivo Black', 132)
for k in range(4):       # LOOK UP! four times, readable from the outside, arrows in between
    a0 = 45 + 90 * k; s = 'LOOK UP!'; w = [f.getlength(c) for c in s]; rt = r0 - 105; ang = a0 - math.degrees(sum(w) / rt) / 2
    for c, v in zip(s, w):
        ang += math.degrees(v / rt) / 2; g = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(g).text((150, 150), c, CREAM, font=f, anchor='mm', stroke_width=14, stroke_fill=NAVY); g = g.rotate(-ang, Image.BICUBIC)
        a = math.radians(ang - 90); im.alpha_composite(g, (int(C + rt * math.cos(a) - 150), int(C + rt * math.sin(a) - 150))); ang += math.degrees(v / rt) / 2
    a = math.radians(90 * k); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); d = ImageDraw.Draw(im)
    for g, c in ((26, NAVY), (0, GOLD)): p = lambda x, y: tuple(np.array([C, C]) + u * x + v * y); d.polygon([p(r0 - 235 - g * 1.6, 0), p(r0 - 40 + g, 120 + g * 1.5), p(r0 - 40 + g, -120 - g * 1.5)], fill=c + (255,))
save(im, 'warning-ring')
# whale-shaped puddle
rng = np.random.default_rng(5); im = new(); wob = Image.fromarray(np.uint8(np.clip(rng.random((40, 40)) * 255, 0, 255))).resize((N, N), Image.BICUBIC)
def blob(r, k): return soft(ImageChops.add(grow(top, r).filter(ImageFilter.GaussianBlur(26)), wob.point(lambda v: int((v - 128) * k)), 1, 0).point(lambda v: 255 if v > 132 else 0), 2)
bl = blob(26, .5); drops = Image.new('L', (N, N), 0); q = ImageDraw.Draw(drops)
for _ in range(60): a = rng.uniform(0, 2 * math.pi); r = rng.uniform(5.4, 8) * K; s = rng.uniform(8, 44); q.ellipse((C + r * math.cos(a) - s, C + r * math.sin(a) - s, C + r * math.cos(a) + s, C + r * math.sin(a) + s), fill=255)
lay(im, grow(ImageChops.lighter(bl, drops), 9), (240, 252, 255)); lay(im, ImageChops.lighter(bl, drops), (103, 200, 246)); lay(im, soft(top, 5), (40, 150, 226)); save(im, 'whale-puddle')
# side view of the whale for the lamp glass
n = 512; k = n / 17.5; side = shape(np.stack([n / 2 + (T[..., 1] - 1.1) * k, n * .62 - (T[..., 2] - 2.6) * k], -1), n); im = Image.new('RGBA', (n, n), NAVY + (0,)); im.putalpha(soft(side, 1)); im.save(H + '/maps/whale_side.png')
# light beam: fades with distance, with soft rays
y, x = np.mgrid[0:512, 0:256]; v = y / 511; a = (v ** 1.5) * (.62 + .22 * np.sin(x / 256 * 2 * np.pi * 7) + .1 * np.sin(x / 256 * 2 * np.pi * 17 + 1)); b = np.zeros((512, 256, 4), np.uint8); b[..., :3] = (255, 232, 150); b[..., 3] = np.clip(a * 190, 0, 255); Image.fromarray(b).save(H + '/maps/beam.png')
