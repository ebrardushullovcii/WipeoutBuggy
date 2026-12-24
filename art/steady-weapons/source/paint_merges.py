"""The picture for the two merges: that of the three weapons with signs and six frames of film painted over it. python paint_merges.py writes maps/Merge_*.png"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from regions import M as R
P, O = (Image.open(HERE + '/maps/Steady_%s.png' % n).convert('RGB') for n in ('Paint', 'ORM')); K = 3
FONT = lambda px: ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', int(px * K))
CREAM, NAVY, RED, CORAL, YELLOW, TEAL, GOLD, SAND = '#fff4d8', '#0f2038', '#d3252a', '#f4573f', '#ffc928', '#17b8a6', '#f0b03c', '#f7d596'


def canvas(name, bg): x, y, w, h = R[name]; i = Image.new('RGB', (w * K, h * K), bg); return i, ImageDraw.Draw(i), w, h
def paste(name, im, rough=.45): x, y, w, h = R[name]; P.paste(im.resize((w, h), Image.LANCZOS), (x, y)); O.paste((255, int(rough * 255), 0), (x, y, x + w, y + h))
def text(d, at, s, px, fill, edge=None, wide=0): d.text((at[0] * K, at[1] * K), s, font=FONT(px), fill=fill, anchor='mm', stroke_width=wide * K, stroke_fill=edge)
def oval(d, x, y, a, b, fill, edge=None, wide=0): d.ellipse(((x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K), fill=fill, outline=edge, width=int(wide * K))


# the countdown of an old film: a circle, a cross and a hand that sweeps around
for n, (s, turn) in enumerate((('3', 60), ('2', 170), ('1', 290)), 1):
    i, d, w, h = canvas('film%d' % n, '#e9ddc0'); d.pieslice(((w / 2 - 400) * K, (h / 2 - 400) * K, (w / 2 + 400) * K, (h / 2 + 400) * K), -90, -90 + turn, fill='#cdbf9d')
    d.line((0, h / 2 * K, w * K, h / 2 * K), fill=NAVY, width=3 * K); d.line((w / 2 * K, 0, w / 2 * K, h * K), fill=NAVY, width=3 * K)
    for r in (112, 98): oval(d, w / 2, h / 2, r, r, None, NAVY, 5)
    text(d, (w / 2, h / 2 - 6), s, 150, NAVY); paste('film%d' % n, i)


def scene(name, far, near, size, tilt):
    """Sunburn III. Somebody very red runs away from a flip-flop."""
    i, d, w, h = canvas(name, '#ffb347')
    for k in range(9): d.rectangle((0, k * 18 * K, w * K, (k + 1) * 18 * K), fill=tuple(int(a + (b - a) * k / 8) for a, b in zip((255, 122, 60), (255, 214, 110))))
    oval(d, w * .5, 120, 62, 62, '#fff0b0'); d.rectangle((0, 150 * K, w * K, 182 * K), fill=TEAL); d.rectangle((0, 182 * K, w * K, h * K), fill=SAND)
    # the runner
    x, y = far, 172; red, dark = '#ea3b2e', '#8f1c1c'
    for a, b, c in (((-6, 24), (-26, 44), (-46, 34)), ((6, 24), (22, 42), (14, 66))): d.line([((x + p) * K, (y + q) * K) for p, q in (a, b, c)], fill=red, width=12 * K, joint='curve')
    for s in (-1, 1): d.line([((x + p) * K, (y + q) * K) for p, q in ((s * 12, -14), (s * 34, -30), (s * 28, -54))], fill=red, width=10 * K, joint='curve')
    oval(d, x, y + 2, 21, 28, red); d.rectangle(((x - 20) * K, (y + 12) * K, (x + 20) * K, (y + 28) * K), fill=TEAL); oval(d, x, y - 44, 23, 24, red); oval(d, x, y - 60, 24, 13, YELLOW)
    for s in (-1, 1): oval(d, x + s * 9, y - 44, 7, 8, 'white'); oval(d, x + s * 9 - 2, y - 44, 3, 4, NAVY)
    oval(d, x, y - 29, 7, 5, dark)
    # and what runs after him
    q = Image.new('RGBA', (300 * K, 400 * K), (0, 0, 0, 0)); e = ImageDraw.Draw(q); oval(e, 150, 120, 92, 108, NAVY); oval(e, 150, 280, 78, 104, NAVY); e.rectangle((78 * K, 130 * K, 222 * K, 270 * K), fill=NAVY); oval(e, 150, 120, 82, 98, CORAL); oval(e, 150, 280, 68, 94, CORAL); e.rectangle((88 * K, 130 * K, 212 * K, 270 * K), fill=CORAL)
    for s in (-1, 1): oval(e, 150 + s * 34, 104, 29, 34, 'white', NAVY, 5); oval(e, 150 + s * 34 + 10, 110, 12, 15, NAVY); e.line([((150 + s * 66) * K, 52 * K if s > 0 else 66 * K), ((150 + s * 12) * K, 74 * K)], fill=NAVY, width=12 * K)
    e.pieslice((104 * K, 128 * K, 196 * K, 216 * K), 0, 180, fill='#6d1230'); e.line([(74 * K, 262 * K), (150 * K, 226 * K), (226 * K, 262 * K)], fill=YELLOW, width=20 * K, joint='curve')
    q = q.resize((int(300 * K * size), int(400 * K * size)), Image.LANCZOS).rotate(tilt, expand=True, resample=Image.BICUBIC); i.paste(q, (int(near * K - q.width / 2), int(140 * K - q.height / 2)), q); paste(name, i)


scene('film4', 390, 130, .58, -16); scene('film5', 420, 190, .80, -30)
i, d, w, h = canvas('film6', NAVY); text(d, (w / 2, h / 2 - 30), 'THE END', 88, CREAM); text(d, (w / 2, h / 2 + 62), 'NOW RUN', 34, YELLOW); paste('film6', i)
i, d, w, h = canvas('drivein', RED); d.rounded_rectangle((12 * K, 12 * K, (w - 12) * K, (h - 12) * K), 30 * K, outline=YELLOW, width=12 * K); text(d, (w / 2, 96), 'DRIVE-IN', 78, CREAM, NAVY, 7); text(d, (w / 2, 184), 'TWO SNACKS, NO EXIT', 31, YELLOW, NAVY, 4); paste('drivein', i)
i, d, w, h = canvas('brigade', CREAM); d.rounded_rectangle((10 * K, 10 * K, (w - 10) * K, (h - 10) * K), 24 * K, outline=RED, width=10 * K); text(d, (w / 2, 66), 'FIRE BRIGADE', 32, RED); text(d, (w / 2, 134), 'WE START', 41, NAVY); text(d, (w / 2, 192), 'EARLY', 41, NAVY); paste('brigade', i)
P.save(HERE + '/maps/Merge_Paint.png', optimize=True); O.save(HERE + '/maps/Merge_ORM.png', optimize=True)
# flames that flow along u, and repeat on both sides
n = 256; y, x = np.mgrid[:n, :n] / n; t = 2 * np.pi; f = .5 + .5 * np.sin(t * (y * 3 + .30 * np.sin(t * x) + .12 * np.sin(t * 2 * x + 1))); g = .5 + .5 * np.sin(t * (y * 4 - .25 * np.sin(t * x + 2)) + 1)
a, b = (f ** 1.4)[..., None], (g ** 5)[..., None]; col = np.array((228, 44, 12)) * (1 - a) + np.array((255, 138, 14)) * a; Image.fromarray(np.clip(col * (1 - b) + np.array((255, 226, 92)) * b, 0, 255).astype(np.uint8)).save(HERE + '/maps/Merge_Fire.png', optimize=True); print('painted')
