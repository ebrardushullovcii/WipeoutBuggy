"""Patterns for King Kelvin: brocade, spots and the running water. All three repeat. Needs Pillow and NumPy. python paint.py"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, os, random
from math import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps'); os.makedirs(OUT, exist_ok=True); K = 2


def tile(n, bg, draw, name, soft=0):
    """Draw three by three and keep the middle, so everything repeats."""
    im = Image.new('RGB', (n * K, n * K), bg); big = Image.new('RGB', (n * K * 3, n * K * 3), bg); d = ImageDraw.Draw(big)
    for ox in range(3):
        for oy in range(3): draw(d, ox * n * K, oy * n * K, n * K)
    im = big.crop((n * K, n * K, 2 * n * K, 2 * n * K)).resize((n, n), Image.LANCZOS); im.save(os.path.join(OUT, name + '.png')); print(name)


def fleur(d, x, y, r, c):
    """A royal lily whose petals are little breaking waves."""
    def poly(p):
        for _ in range(3): p = [(a[0] * k + b[0] * (1 - k), a[1] * k + b[1] * (1 - k)) for a, b in zip(p, p[1:] + p[:1]) for k in (.78, .22)]      # rounds the corners
        d.polygon([(x + a * r, y + b * r) for a, b in p], c)
    poly([(0, -1.05), (.2, -.62), (.24, -.2), (.1, .2), (-.1, .2), (-.24, -.2), (-.2, -.62)])
    for s in (-1, 1): poly([(s * a, b) for a, b in ((.1, .2), (.3, -.18), (.62, -.5), (.92, -.36), (.98, -.05), (.8, .1), (.66, -.06), (.74, -.2), (.6, -.24), (.44, -.02), (.3, .22))])
    d.rounded_rectangle((x - .36 * r, y + .2 * r, x + .36 * r, y + .34 * r), .06 * r, c)
    poly([(-.1, .34), (.1, .34), (.16, .72), (0, .92), (-.16, .72)])
    for s in (-1, 1): poly([(s * .12, .34), (s * .3, .34), (s * .46, .62), (s * .3, .74)])


def brocade(d, ox, oy, n):
    for a, b in ((.25, .25), (.75, .75)): fleur(d, ox + a * n, oy + b * n, .15 * n, '#ffb52a')
    for a, b in ((.75, .25), (.25, .75)): q = .045 * n; x, y = ox + a * n, oy + b * n; d.polygon([(x, y - q * 1.5), (x + q, y), (x, y + q * 1.5), (x - q, y)], '#e2344a')
def dots(d, ox, oy, n):
    for a, b, c in ((.25, .25, '#e0203a'), (.75, .75, '#e0203a'), (.75, .25, '#19bfc4'), (.25, .75, '#ffc21c')): d.ellipse((ox + (a - .15) * n, oy + (b - .15) * n, ox + (a + .15) * n, oy + (b + .15) * n), c)
rnd = random.Random(7); LINES = [(rnd.random(), (i + rnd.uniform(-.25, .25)) / 15, rnd.uniform(.12, .3), rnd.uniform(.004, .009), rnd.random() * 6) for i in range(15) for _ in range(2)]
def running(d, ox, oy, n):
    """Streaks that rise with the flow, with a few bright foam licks."""
    for i in range(6):
        w = .07 * (1 + .5 * sin(i * 2.3)); p = [(ox + ((i + .5) / 6 + .03 * sin(tau * v + i * 1.7)) * n, oy + v * n) for v in np.linspace(-.02, 1.02, 40)]; q = [w * n * (.55 + .45 * sin(tau * v * 1 + i)) for v in np.linspace(-.02, 1.02, 40)]
        d.polygon([(x - a / 2, y) for (x, y), a in zip(p, q)] + [(x + a / 2, y) for (x, y), a in reversed(list(zip(p, q)))], ('#3aa6f5', '#1c7fe0')[i % 2])
    for x, y, L, w, ph in LINES:
        up = [(ox + (x + .02 * sin(3 * v * pi + ph)) * n, oy + (y + L * (v - .5)) * n, w * n * sin(pi * v) ** .7) for v in np.linspace(0, 1, 22)]; d.polygon([(a - c, b) for a, b, c in up] + [(a + c, b) for a, b, c in reversed(up)], '#e9fbff' if ph < 3.6 else '#8fdcff')


if __name__ == '__main__': tile(2048, '#b81226', brocade, 'brocade'); tile(512, '#fff6e4', dots, 'dots'); tile(1024, '#2590ee', running, 'king-water')
