"""Draws the limo's decals and the carpet's weave. Plain Python with Pillow and the game's own font. The PNGs are committed, so only needed for new art."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True)
FONT = H + '/../../screens/fonts/BowlbyOne-Regular.ttf'
PEARL, CREAM, GOLD, DEEP, RED, WINE, NAVY, INK = '#fbf4ee', '#fff0d2', '#f0b429', '#a86a12', '#d8202f', '#8e1024', '#14233b', '#0b1424'
SS = 2


def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, c, stroke=0, sc=None, keep=False):
    """Text that fills a box. keep: never wider than it was drawn."""
    ft = ImageFont.truetype(FONT, 300); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 4)
    q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 4, stroke_fill=sc)
    x0, y0, x1, y1 = [int(a * SS) for a in box]
    if keep: k = min((x1 - x0) / q.width, (y1 - y0) / q.height); w, h = int(q.width * k), int(q.height * k); x0 += (x1 - x0 - w) // 2; y0 += (y1 - y0 - h) // 2; x1, y1 = x0 + w, y0 + h
    im.alpha_composite(q.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def star(x, y, r, k=.48, turn=0): return [(x + math.sin(turn + math.pi * i / 5) * r * (1 if i % 2 == 0 else k), y - math.cos(turn + math.pi * i / 5) * r * (1 if i % 2 == 0 else k)) for i in range(10)]


def soft(d, x, y, r, c, k=.5):
    """A star with rounded points, like the ones on the car."""
    p = star(x, y, r * .90, k); d.polygon(S(p), c); d.line(S(p + p[:2]), c, int(r * .20 * SS), joint='curve')
    for a, b in p[::2]: q = r * .10; d.ellipse(S([(a - q, b - q), (a + q, b + q)]), c)


def ring_text(im, s, r, c, size, start):
    ft = ImageFont.truetype(FONT, int(size * SS)); a = start; W = im.width / 2
    for ch in s:
        st = ft.getlength(ch) / 2 / (r * SS); a += st; q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm')
        q = q.rotate(-math.degrees(a), Image.BICUBIC); im.alpha_composite(q, (int(W + r * SS * math.sin(a) - q.width / 2), int(W - r * SS * math.cos(a) - q.height / 2))); a += st
def arc_len(s, r, size): return ImageFont.truetype(FONT, int(size * SS)).getlength(s) / (r * SS)


def side():
    im, d = new(2600, 330); fit(im, (20, 24, 2580, 306), 'DO YOU KNOW WHO I AM?', GOLD, 5, NAVY); save(im, 'side')


def plate():
    im, d = new(1200, 380); d.rounded_rectangle(S([(3, 3), (1197, 377)]), 44 * SS, NAVY); d.rounded_rectangle(S([(20, 20), (1180, 360)]), 34 * SS, CREAM); d.rounded_rectangle(S([(34, 34), (1166, 346)]), 26 * SS, None, RED, 7 * SS)
    fit(im, (74, 62, 1126, 186), 'JUST', NAVY, keep=True); fit(im, (74, 196, 1126, 322), 'FAMOUS', RED, 3, NAVY)
    for x in (200, 1000): soft(d, x, 124, 56, GOLD); soft(d, x, 124, 34, RED)
    save(im, 'plate')


def sticker():
    im, d = new(700, 300); d.rounded_rectangle(S([(2, 2), (698, 298)]), 22 * SS, NAVY); d.rounded_rectangle(S([(14, 14), (686, 286)]), 16 * SS, GOLD); fit(im, (40, 34, 660, 136), 'HONK IF YOU', NAVY); fit(im, (40, 156, 660, 266), 'KNOW ME', RED, 2, NAVY); save(im, 'sticker')


def hood():
    # a star on a pavement, with nobody's name in it. Read from in front
    im, d = new(700, 700); soft(d, 350, 372, 330, NAVY); soft(d, 350, 372, 300, GOLD); soft(d, 350, 372, 236, RED); fit(im, (262, 246, 438, 476), '?', CREAM, keep=True); save(im, 'hood')


def film():
    # what the peeling film was hiding: more door
    im, d = new(700, 640); fit(im, (40, 60, 660, 200), 'THERE IS', NAVY); fit(im, (40, 224, 660, 394), 'NO', RED, keep=True); fit(im, (40, 420, 660, 570), 'WINDOW', NAVY); save(im, 'film')


def flag():
    im, d = new(600, 400, RED); d.rectangle(S([(0, 0), (600, 34)]), GOLD); d.rectangle(S([(0, 366), (600, 400)]), GOLD); soft(d, 190, 206, 140, GOLD); fit(im, (312, 120, 560, 290), 'ME', CREAM, 3, NAVY); save(im, 'flag')


def towel():
    im, d = new(500, 700, CREAM)
    for y in (40, 90, 610, 660): d.rectangle(S([(0, y - 12), (500, y + 12)]), RED)
    soft(d, 250, 270, 140, GOLD); fit(im, (60, 430, 440, 560), 'MINE', NAVY); save(im, 'towel')


def tux():
    # the pot is a bodyguard
    im, d = new(600, 500, INK); d.polygon(S([(190, 0), (410, 0), (300, 400)]), PEARL); d.line(S([(190, 0), (300, 400), (410, 0)]), '#2c3a52', 12 * SS, joint='curve')
    d.polygon(S([(300, 70), (208, 18), (208, 128)]), RED); d.polygon(S([(300, 70), (392, 18), (392, 128)]), RED); d.ellipse(S([(278, 48), (322, 96)]), WINE)
    for y in (170, 230): d.ellipse(S([(290, y - 10), (310, y + 10)]), INK)
    d.rounded_rectangle(S([(404, 250), (590, 330)]), 10 * SS, GOLD); fit(im, (414, 262, 580, 318), 'SECURITY', INK); save(im, 'tux')


def emblem():
    im, d = new(512, 512); d.ellipse(S([(4, 4), (508, 508)]), NAVY); d.ellipse(S([(22, 22), (490, 490)]), RED); soft(d, 256, 270, 190, GOLD); save(im, 'emblem')


def sidewall():
    W = 1200; im, d = new(W, W); d.ellipse(S([(66, 66), (W - 66, W - 66)]), CREAM); d.ellipse(S([(186, 186), (W - 186, W - 186)]), (0, 0, 0, 0))
    for k in range(2):
        s = 'VERY IMPORTANT TIRE'; r = 474; L = arc_len(s, r, 72); ring_text(im, s, r, NAVY, 72, k * math.pi - L / 2)
        a = math.pi / 2 + k * math.pi; soft(d, 600 + math.sin(a) * r, 600 - math.cos(a) * r, 44, RED)
    save(im, 'sidewall')


def gauges():
    for i, (lab, a) in enumerate((('FAME', -122), ('KM/H', -50), ('EGO', 124), ('FANS', -130))):
        im, d = new(256, 256); c = 128; d.ellipse(S([(8, 8), (248, 248)]), GOLD); d.ellipse(S([(20, 20), (236, 236)]), NAVY)
        for k in range(11): t = math.radians(-130 + 26 * k); r0 = 78 if k % 2 else 68; d.line(S([(c + math.sin(t) * r0, c - math.cos(t) * r0), (c + math.sin(t) * 98, c - math.cos(t) * 98)]), RED if k > 7 else CREAM, 7 * SS)
        t = math.radians(a); d.line(S([(c, c), (c + math.sin(t) * 82, c - math.cos(t) * 82)]), GOLD, 11 * SS); d.ellipse(S([(c - 15, c - 15), (c + 15, c + 15)]), GOLD); d.text((c * SS, 192 * SS), lab, CREAM, ImageFont.truetype(FONT, 27 * SS), anchor='mm'); save(im, 'gauge%d' % i)


def carpet():
    """3 x 3 m of red carpet that repeats along its length, 1024 pixels. Colour and surface."""
    n = 1024; im, d = new(n, n, '#c81a2a'); u = lambda m: m / 3 * n
    for x0, x1, c in ((0, .17, '#e9ad2c'), (.055, .085, '#8e1024'), (.21, .245, '#e9ad2c')): d.rectangle(S([(u(x0), 0), (u(x1), n)]), c); d.rectangle(S([(n - u(x1), 0), (n - u(x0), n)]), c)
    soft(d, 512, 530, 236, '#8e1024'); soft(d, 512, 530, 216, '#f0b83c'); soft(d, 512, 530, 176, '#a81424'); fit(im, (440, 430, 584, 620), '?', CREAM, keep=True)
    im = im.convert('RGB').resize((n, n), Image.LANCZOS); a = np.asarray(im, np.float32); rnd = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n].astype(np.float32); t = math.tau
    tuft = .5 + .5 * np.sin(x * t * 128 / n + (y // 8 % 2) * math.pi) * np.sin(y * t * 64 / n); g = rnd.random((n, n)).astype(np.float32)
    low = np.asarray(Image.fromarray((np.pad(rnd.random((8, 8)), ((1, 1), (1, 1)), 'wrap') * 255).astype(np.uint8)).resize((n * 10 // 8, n * 10 // 8), Image.BICUBIC), np.float32)[n // 8:n // 8 + n, n // 8:n // 8 + n] / 255
    k = .80 + .17 * tuft + .10 * g + .12 * (low - .5); Image.fromarray(np.clip(a * k[..., None], 0, 255).astype(np.uint8)).save(O + 'carpet.png')
    h = tuft + .5 * g; dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); v = np.stack((-dx * .55, dy * .55, np.ones_like(h)), -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype(np.uint8)).save(O + 'carpet_normal.png')


if __name__ == '__main__':
    side(); plate(); sticker(); hood(); film(); flag(); towel(); tux(); emblem(); sidewall(); gauges(); carpet()
    sh = Image.new('RGB', (1500, 1100), '#7f8fb0'); x = y = h = 0
    for n in ('side', 'plate', 'sticker', 'hood', 'film', 'flag', 'towel', 'tux', 'emblem', 'sidewall', 'gauge0', 'gauge2', 'gauge3', 'carpet', 'carpet_normal'):
        i = Image.open(O + n + '.png').convert('RGBA'); k = min(900 / i.width, 260 / i.height); i = i.resize((int(i.width * k), int(i.height * k)))
        if x + i.width > 1490: x = 0; y += h + 8; h = 0
        sh.paste(i, (x, y), i); x += i.width + 10; h = max(h, i.height)
    os.makedirs(H + '/../work', exist_ok=True); sh.save(H + '/../work/maps.png')
