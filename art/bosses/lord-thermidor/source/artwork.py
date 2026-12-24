"""Flat artwork for Lord Thermidor: the sofa pattern, the card, the ship's crest and a bottle label. Pillow only."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(HERE, 'maps'); os.makedirs(M, exist_ok=True)
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
PEN = (30, 110, 214, 255)
NAVY, CREAM, GOLD, RED, WHITE = (18, 32, 56, 255), (255, 243, 218, 255), (240, 168, 40, 255), (214, 40, 34, 255), (255, 252, 244, 255)
SOFA = 3.6, .92         # metres the picture covers, size of a diamond


def text(d, xy, word, size, col, stroke=0, sc=None):
    d.text(xy, word, font=ImageFont.truetype(FONT, size), fill=col, anchor='mm', stroke_width=stroke, stroke_fill=sc)


def sofa(n=1024):
    """White piping along the creases, a little flower in every cushion."""
    k = 2; im = Image.new('RGBA', (n * k, n * k), (255, 255, 255, 0)); d = ImageDraw.Draw(im); w, p = SOFA; q = n * k / w
    for i in range(-9, 10):
        for s in (-1, 1): d.line([((w / 2 + x) * q, (w / 2 - s * (i * p - x)) * q) for x in (-w, w)], fill=WHITE, width=int(.05 * q))
    for a in range(-6, 7):
        for b in range(-6, 7):
            x, z = (a + b + 1) / 2 * p, (a - b) / 2 * p; cx, cy = (w / 2 + x) * q, (w / 2 - z) * q
            for j in range(5):
                t = 2 * math.pi * j / 5 - math.pi / 2; r = .066 * q; ex, ey = cx + math.cos(t) * r, cy + math.sin(t) * r; d.ellipse([ex - r * .62, ey - r * .62, ex + r * .62, ey + r * .62], fill=WHITE)
            r = .034 * q; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 61, 139, 255))
    im.resize((n, n), Image.LANCZOS).save(os.path.join(M, 'sofa.png'))


def wobble(d, pts, w, col, seed=1):
    """One stroke of a thick pen through the points, with round corners."""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, e = P[i - 1:i + 3]; n = max(8, int(math.dist(b, c) / 3))
        for j in range(n + 1): t = j / n; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    for i, (x, y) in enumerate(out): q = w * (.95 + .1 * math.sin(i / len(out) * 7 + seed)) / 2; d.ellipse([x - q, y - q, x + q, y + q], fill=col)


HAND = {'G': [[(.9, .2), (.6, 0), (.2, .15), (.03, .5), (.2, .9), (.6, 1), (.92, .8), (.92, .52), (.55, .54)]], 'U': [[(.08, 0), (.05, .6), (.25, .97), (.6, .97), (.85, .6), (.9, 0)]],
        'E': [[(.85, .02), (.12, .05), (.1, .95), (.9, .97)], [(.12, .5), (.7, .46)]], 'S': [[(.86, .14), (.5, 0), (.14, .2), (.25, .45), (.7, .55), (.88, .8), (.5, 1), (.06, .86)]], 'T': [[(0, .06), (1, 0)], [(.5, .03), (.46, 1)]]}


def card():
    k = 2; W, H = 1024 * k, 512 * k; im = Image.new('RGBA', (W, H), CREAM); d = ImageDraw.Draw(im)
    d.rectangle([22 * k, 22 * k, W - 22 * k, H - 22 * k], outline=NAVY, width=9 * k); d.rectangle([40 * k, 40 * k, W - 40 * k, H - 40 * k], outline=GOLD, width=5 * k)
    text(d, (W / 2, 122 * k), 'CATCH OF', 104 * k, NAVY); text(d, (W / 2, 226 * k), 'THE DAY', 104 * k, NAVY)
    wobble(d, [(165 * k, 140 * k), (860 * k, 104 * k)], 20 * k, PEN, 1); wobble(d, [(215 * k, 246 * k), (812 * k, 206 * k)], 20 * k, PEN, 2)
    x = 232 * k
    for i, c in enumerate('GUEST'):
        for s in HAND[c]: wobble(d, [(x + u * 92 * k, (314 + (-1) ** i * 5) * k + v * 136 * k) for u, v in s], 25 * k, PEN, i)
        x += 117 * k
    im.resize((1024, 512), Image.LANCZOS).save(os.path.join(M, 'card.png'))


def crest():
    k = 2; W, H = 1024 * k, 512 * k; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    text(d, (W / 2, 330 * k), 'UNSINKABLE 7', 112 * k, NAVY)
    for s in (-1, 1): d.line([(W / 2 + s * 60 * k, 436 * k), (W / 2 + s * 430 * k, 436 * k)], fill=GOLD, width=12 * k)
    d.ellipse([W / 2 - 22 * k, 414 * k, W / 2 + 22 * k, 458 * k], fill=GOLD)
    c = W / 2                                     # a lifebelt over two waves
    d.ellipse([c - 104 * k, 28 * k, c + 104 * k, 236 * k], fill=RED); d.ellipse([c - 48 * k, 84 * k, c + 48 * k, 180 * k], fill=(0, 0, 0, 0))
    for a in range(4):
        t = math.pi / 4 + a * math.pi / 2; d.pieslice([c - 104 * k, 28 * k, c + 104 * k, 236 * k], math.degrees(t) - 14, math.degrees(t) + 14, fill=WHITE)
    d.ellipse([c - 48 * k, 84 * k, c + 48 * k, 180 * k], fill=(0, 0, 0, 0))
    for s in (-1, 1): wobble(d, [(c + s * (150 + 26 * i) * k, (150 + 20 * math.sin(i * 1.25)) * k) for i in range(12)], 16 * k, NAVY, 3)
    im.resize((1024, 512), Image.LANCZOS).save(os.path.join(M, 'crest.png'))


def label():
    im = Image.new('RGBA', (1024, 1024), CREAM); d = ImageDraw.Draw(im); d.rectangle([24, 24, 1000, 1000], outline=GOLD, width=26)
    text(d, (512, 250), 'SEA', 270, NAVY); text(d, (512, 520), 'WATER', 218, NAVY); text(d, (512, 790), '1987', 250, RED); im.resize((512, 512), Image.LANCZOS).save(os.path.join(M, 'label.png'))


if __name__ == '__main__': sofa(); card(); crest(); label()
