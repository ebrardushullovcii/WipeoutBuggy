"""Flat artwork for faces, eyes and clothes, drawn from scratch. Needs Pillow and NumPy. python paint.py
Faces wrap once around the head: x 0.5 is the nose, y runs from the crown (0) to the chin (1). The rest of the skin stays clear."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import numpy as np, os, random
from math import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps'); os.makedirs(OUT, exist_ok=True); SS = 3
VIOLET, YELLOW, INK, TEAL, RED, CREAM = '#7b2fd0', '#ffc21c', '#2a1238', '#0fb8b0', '#ff4f2e', '#fff6e2'


class Art:
    def __init__(s, name, w, h, bg=None): s.n, s.w, s.h = name, w, h; s.im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, q): return [(x * s.w * SS, y * s.h * SS) for x, y in q]
    def poly(s, q, c): s.d.polygon(s.p(q), c)
    def oval(s, x, y, a, b, c): s.d.ellipse(s.p([(x - a, y - b), (x + a, y + b)])[0] + s.p([(x - a, y - b), (x + a, y + b)])[1], c)
    def line(s, q, c, w): q = s.p(q); s.d.line(q, c, int(w * SS), joint='curve'); [s.d.ellipse((x - w * SS / 2, y - w * SS / 2, x + w * SS / 2, y + w * SS / 2), c) for x, y in (q[0], q[-1])]
    def rect(s, x0, y0, x1, y1, c): a, b = s.p([(x0, y0), (x1, y1)]); s.d.rectangle((*a, *b), c)
    def soft(s, x, y, a, b, c, k):
        L = Image.new('L', s.im.size, 0); q = s.p([(x - a, y - b), (x + a, y + b)]); ImageDraw.Draw(L).ellipse((*q[0], *q[1]), fill=int(255 * k)); L = L.filter(ImageFilter.GaussianBlur(a * s.w * SS * .35)); F = Image.new('RGBA', s.im.size, c); F.putalpha(L); s.im = Image.alpha_composite(s.im, F); s.d = ImageDraw.Draw(s.im)
    def save(s):
        a = np.asarray(s.im).astype(np.float32); al = a[..., 3:] / 255; a = np.concatenate([a[..., :3] * al, a[..., 3:]], 2); H, W = s.h, s.w; a = a.reshape(H, SS, W, SS, 4).mean((1, 3)); al = np.maximum(a[..., 3:] / 255, 1e-4); c = np.where(a[..., 3:] > 0, a[..., :3] / al, 0)
        Image.fromarray(np.uint8(np.clip(np.concatenate([c, a[..., 3:]], 2), 0, 255))).save(os.path.join(OUT, s.n + '.png'))


def bez(p, n=30): return [tuple(sum(comb(len(p) - 1, j) * t ** j * (1 - t) ** (len(p) - 1 - j) * q[i] for j, q in enumerate(p)) for i in (0, 1)) for t in np.linspace(0, 1, n)]


# ---------------------------------------------------------------- faces
def face(name, mouth, freckles=0, blush=.3):
    a = Art('face-' + name, 1024, 512); random.seed(name)
    for s in (-1, 1): a.soft(.5 + s * .135, .665, .042, .07, '#f2412c', blush)
    for s in (-1, 1):
        for _ in range(freckles): r = random.uniform(.0014, .003); a.oval(.5 + s * random.uniform(.105, .165), random.uniform(.61, .68), r, r * 2, '#a8532b')
    mouth(a); a.save()


def open_mouth(a, L, R, top, bottom, teeth=.4, tongue=1, gap=None, low=0):
    """L, R are the corners (x, y). top and bottom are control heights between them."""
    up = bez([L, (lerp(L[0], R[0], .3), top), (lerp(L[0], R[0], .7), top), R]); dn = bez([L, (L[0] + .012, bottom), (R[0] - .012, bottom), R]); line = 5
    a.poly([(x, y + .012) for x, y in up] + [(x, y + .018) for x, y in dn[::-1]], '#a03a2c'); a.poly(up + dn[::-1], '#451225')
    if tongue:       # an oval, kept inside the mouth by a mask
        K = Image.new('L', a.im.size, 0); ImageDraw.Draw(K).polygon(a.p([(x, y + .006) for x, y in up] + [(x, y - .008) for x, y in dn[::-1]]), fill=255); F = Image.new('L', a.im.size, 0); cx, w = lerp(L[0], R[0], .47), (R[0] - L[0]) * .27; q = a.p([(cx - w, lerp(top, bottom, .5)), (cx + w, bottom + .04)]); ImageDraw.Draw(F).ellipse((*q[0], *q[1]), fill=255); a.im.paste(Image.new('RGBA', a.im.size, '#ff6873'), (0, 0), ImageChops.multiply(K, F)); a.d = ImageDraw.Draw(a.im)
    i0, i1 = 2, len(up) - 2; a.poly([(x, y + .008) for x, y in up[i0:i1]] + [(x, y + .008 + (y2 - y) * teeth) for (x, y), (_, y2) in zip(up, dn)][i0:i1][::-1], CREAM)
    if gap: x = lerp(L[0], R[0], gap); y = up[int(gap * 29)][1]; a.rect(x - .006, y + .008, x + .006, y + .012 + (bottom - top) * .3, '#451225')
def lerp(a, b, t): return a + (b - a) * t


face('grin', lambda a: open_mouth(a, (.4, .755), (.6, .74), .795, .995, .36, gap=.44), 7)
def ooh(a): a.oval(.503, .815, .031, .075, '#a03a2c'); a.oval(.503, .81, .028, .068, '#451225'); a.oval(.503, .85, .018, .026, '#ff6873')
face('ooh', ooh, 5)
def clench(a, L, R, top, bottom, n=6):
    up = bez([L, (L[0] + .04, top), (R[0] - .04, top), R]); dn = bez([L, (L[0] + .02, bottom), (R[0] - .02, bottom), R]); a.poly([(x, y - .012) for x, y in up] + [(x, y + .02) for x, y in dn[::-1]], '#451225'); q = [(u, d) for u, d in zip(up, dn)][2:-2]; a.poly([(u[0], u[1] + .004) for u, d in q] + [(d[0], d[1] - .004) for u, d in q][::-1], CREAM); m = [((u[0] + d[0]) / 2, (u[1] + d[1]) / 2) for u, d in q]; a.line(m, '#8d5a55', 2.4)
    for i in range(1, n): k = int(i * len(q) / n); u, d = q[k]; a.line([(u[0], u[1] + .006), (d[0], d[1] - .006)], '#8d5a55', 2.4)
face('teeth', lambda a: clench(a, (.405, .735), (.595, .72), .76, .91), 6)
face('shh', lambda a: (a.line(bez([(.45, .79), (.49, .84), (.54, .8), (.562, .765)]), '#451225', 6), a.line([(.558, .75), (.57, .772)], '#451225', 5)), 5)
face('smug', lambda a: (a.line(bez([(.42, .85), (.48, .9), (.56, .87), (.6, .79)]), '#451225', 8), a.line([(.594, .775), (.608, .8)], '#451225', 6)), 6)
face('teeth-angry', lambda a: clench(a, (.405, .8), (.6, .765), .73, .93, 7), 6)
face('strain', lambda a: clench(a, (.395, .755), (.605, .745), .79, .95, 7), 0, .3)


# ---------------------------------------------------------------- eyes, flat from the front
def eye(name, gx=0, gy=0, iris=.6, c0='#062a30', c1='#22d8c4', lid=0, red=0):
    a = Art(name, 256, 256, '#fff8e9'); random.seed(1); x, y = .5 + gx, .5 + gy; r = iris / 2
    if red:
        for i in range(9): t = i * 2.4; a.line([(.5 + .5 * cos(t), .5 + .5 * sin(t)), (.5 + .42 * cos(t + .12), .5 + .42 * sin(t + .12)), (.5 + .36 * cos(t - .05), .5 + .36 * sin(t - .05))], '#f07a68', 2.2)
    a.oval(x, y, r * 1.1, r * 1.1, INK); q = np.array([int(c0[i:i + 2], 16) for i in (1, 3, 5)]), np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)])
    for i in range(160): k = i / 159; yy = y - r + 2 * r * k; h = sqrt(max(0, r * r - (yy - y) ** 2)); a.rect(x - h, yy - r / 150, x + h, yy + r / 150, '#%02x%02x%02x' % tuple(int(v) for v in q[0] * (1 - k) + q[1] * k))
    for i in range(26): t = i * tau / 26; a.line([(x + r * .6 * cos(t), y + r * .6 * sin(t)), (x + r * .92 * cos(t), y + r * .92 * sin(t))], c0, 1.3)
    a.oval(x, y, r * .62, r * .62, '#10081a'); a.oval(x - r * .34, y - r * .4, r * .27, r * .27, '#ffffff'); a.oval(x + r * .36, y + r * .36, r * .11, r * .11, '#d9fbff')
    a.poly([(0, 0), (1, 0)] + bez([(1, .42), (.92, .1 + lid), (.5, -.02 + lid), (.08, .1 + lid), (0, .42)]), INK); a.save()
eye('eye', 0, .03); eye('eye-left', .11, .04); eye('eye-worried', 0, -.01, .44, red=1); eye('eye-angry', -.0, .06, .56, lid=.1); eye('eye-goose', -.0, .03, .4, '#5a1400', '#ffa01c', lid=.06, red=1)
a = Art('dizzy', 256, 256, '#fff8e9'); a.line([(.5 + .046 * t / 2.2 * cos(t), .5 + .046 * t / 2.2 * sin(t)) for t in np.linspace(0, 6.6 * pi, 200)], INK, 13); a.save()
a = Art('lens', 128, 128, '#160c2a'); a.poly([(.1, .62), (.5, .12), (.68, .12), (.2, .8)], '#6d4fc4'); a.poly([(.34, .86), (.76, .2), (.82, .24), (.42, .9)], '#4b3596'); a.save()


# ---------------------------------------------------------------- cloth, boards, props
def bloom(a, x, y, r, c, f, k=1, t0=0):
    for i in range(5):
        t = t0 + i * tau / 5; q = bez([(0, 0), (-.72, .55), (-.55, 1.08), (0, .9), (.55, 1.08), (.72, .55), (0, 0)]); a.poly([(x + r * (u * cos(t) - v * sin(t)), y + r * k * (u * sin(t) + v * cos(t))) for u, v in q], c)
    a.oval(x, y, r * .22, r * .22 * k, f)
def tiled(a, x, y, r, *k, **kw):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): bloom(a, x + dx, y + dy, r, *k, **kw)
a = Art('shorts-small', 512, 256, VIOLET); random.seed(4)
for i in range(8): tiled(a, i / 8 + .03, (.52, .78)[i % 2], .055, ('#a45cf0', '#ffc21c')[i % 2], CREAM, k=2, t0=i)
a.rect(0, .9, 1, 1, YELLOW); a.rect(0, 0, 1, .1, YELLOW); a.save()
a = Art('floaty', 128, 64, '#ff8a1c'); [a.rect(i / 4, 0, i / 4 + .125, 1, CREAM) for i in range(4)]; a.save()
a = Art('coat-cloth', 1024, 1024, VIOLET); random.seed(9); S = []
for _ in range(4000):
    x, y, r = random.random(), random.random(), random.uniform(.075, .125)
    if len(S) < 15 and all(hypot(min(abs(x - u), 1 - abs(x - u)), min(abs(y - v), 1 - abs(y - v))) > r + q + .02 for u, v, q in S): S.append((x, y, r))
for i, (x, y, r) in enumerate(S): tiled(a, x, y, r, ('#9350e6', '#6720b8', '#a066ee')[i % 3], ('#ffc21c', '#b98af5', '#ffc21c')[i % 3], t0=x * 9)
for i in range(40): x, y = random.random(), random.random(); [a.oval(x + dx, y + dy, .008, .008, '#b98af5') for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
a.save()
def board(name, base, rays, stripe, edge):
    """Left half is the bottom, right half the deck; the nose is at the top."""
    a = Art(name, 512, 512, base)
    for h in (0, .5):
        for i in range(-5, 6, 2): a.poly([(h + .25, .98), (h + .25 + i * .05 - .02, 0), (h + .25 + i * .05 + .025, 0)], rays)
        a.rect(h + .225, 0, h + .275, 1, stripe); a.poly([(h, .66), (h + .5, .56), (h + .5, .66), (h, .76)], edge); a.poly([(h, .79), (h + .5, .69), (h + .5, .72), (h, .82)], edge)
        x, y = h + .25, .36; a.oval(x, y, .12, .12, edge); a.oval(x, y, .1, .1, CREAM)
        for s in (-1, 1): a.oval(x + s * .035, y - .02, .014, .024, INK)
        a.poly(bez([(x - .06, y + .02), (x, y + .11), (x + .06, y + .02)]), INK); a.poly([(x + .0, y + .024), (x + .024, y + .024), (x + .022, y + .05), (x + .002, y + .05)], CREAM)
    a.save()
board('board-small', YELLOW, '#ff9d1c', VIOLET, VIOLET); board('board-kite', '#35207a', '#5531b8', '#f0148c', YELLOW)
a = Art('wasp', 256, 512, YELLOW); [a.rect(0, y, 1, y + .11, '#1d2440') for y in (.1, .32, .54, .76)]; a.save()
a = Art('bucket', 1024, 256)       # a crab crest for the beach knight, front and back
for x in (.5, .0, 1.0):
    a.oval(x, .52, .05, .19, RED)
    for s in (-1, 1):
        for i in range(3): a.line([(x + s * .04, .6 + i * .05), (x + s * .066, .62 + i * .08), (x + s * .07, .7 + i * .08)], RED, 7)
        a.line([(x + s * .04, .45), (x + s * .07, .36), (x + s * .064, .24)], RED, 10); a.d.pieslice([v for q in a.p([(x + s * .062 - .024, .06), (x + s * .062 + .024, .27)]) for v in q], -60, 240, fill=RED); a.oval(x + s * .017, .4, .012, .05, CREAM); a.oval(x + s * .017, .415, .006, .025, INK)
    a.line(bez([(x - .02, .58), (x, .53), (x + .02, .58)]), INK, 5)
a.save()
a = Art('noodle', 64, 512, '#18c9c0'); [a.poly([(0, y), (1, y - .06), (1, y - .02), (0, y + .04)], '#0f9c9c') for y in np.arange(0, 1.2, .125)]; a.save()
a = Art('undies', 256, 512, CREAM); random.seed(2)
def heart(a, x, y, r, c): a.poly([(x + r * 16 * sin(t) ** 3 / 16, y - r * .5 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 40)], c)
for i in range(7):
    for j in range(4): heart(a, (j + .5 * (i % 2)) / 4 + .12, (i + .5) / 7, .075, '#f0148c')
a.save()
a = Art('shorts-kite', 512, 256, '#b8e000'); [tiled(a, i / 6 + .05, (.4, .66)[i % 2], .06, ('#7fb800', '#f0148c')[i % 2], CREAM, k=2, t0=i) for i in range(6)]; a.rect(0, .9, 1, 1, '#f0148c'); a.save()

# manta: top half of the picture is the back, bottom half the belly. x across the wings, y from nose (-1.2) to tail (1.2)
a = Art('manta-top', 2048, 1024, '#f0148c'); q = lambda x, y, h: (.5 + x / 5.6, h + .5 * (y + 1.2) / 2.4)
def both(pts, c, h): [a.poly([q(s * x, y, h) for x, y in pts], c) for s in (-1, 1)]
random.seed(5)
for h in (0, .5): both([(1.7, -.6), (2.9, .1), (2.9, 1.2), (2.35, 1.2), (2.0, .3)], '#c40a78', h)
for y, w, c in ((-.62, .2, CREAM), (-.12, .2, CREAM)): both([(0, y), (.95, y + .62), (.95, y + .62 + w), (0, y + w)], c, 0)
both([(0, .45), (.6, .84), (.6, 1.0), (0, .62)], YELLOW, 0)
for s in (-1, 1):
    for x, y, r in ((1.3, -.15, .13), (1.62, .1, .09), (1.4, .28, .06), (1.95, .22, .07)): c = q(s * x, y, 0); a.oval(*c, r / 5.6, r * .5 / 2.4, '#ff6fb8')
a.poly([q(x, y, .5) for x, y in bez([(0, -1.2), (-1.5, -1.1), (-1.15, .9), (0, 1.1)]) + bez([(0, 1.1), (1.15, .9), (1.5, -1.1), (0, -1.2)])], '#ffd3e6')
for s in (-1, 1):
    c = q(s * .3, -.62, .5); a.oval(*c, .11 / 5.6, .15 * .5 / 2.4, INK); c = q(s * .3 - .03, -.68, .5); a.oval(*c, .04 / 5.6, .05 * .5 / 2.4, '#ffffff'); c = q(s * .52, -.36, .5); a.oval(*c, .12 / 5.6, .09 * .5 / 2.4, '#ff7db4')
    for i in range(3): a.line([q(s * (.34 + .1 * i), .2 + .12 * i, .5), q(s * (.62 - .05 * i), .1 + .13 * i, .5)], '#e24a94', 7)
up, dn = bez([(-.42, -.42), (-.2, -.3), (.2, -.3), (.42, -.42)]), bez([(-.42, -.42), (-.3, .18), (.3, .18), (.42, -.42)]); a.poly([q(x, y, .5) for x, y in up + dn[::-1]], '#451225'); a.poly([q(x, y, .5) for x, y in bez([(-.2, -.06), (-.08, -.17), (.08, -.17), (.2, -.06)]) + bez([(.2, -.06), (.1, .06), (-.1, .06), (-.2, -.06)])], '#ff6873'); a.poly([q(x, y, .5) for x, y in ((-.13, -.345), (.0, -.335), (-.01, -.22), (-.12, -.23))], CREAM); a.poly([q(x, y, .5) for x, y in ((.02, -.335), (.14, -.345), (.13, -.24), (.03, -.22))], CREAM)
a.save()
