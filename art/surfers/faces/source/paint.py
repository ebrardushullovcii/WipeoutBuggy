"""Paints three more faces for the six looks: frozen, screaming, dizzy. Only the part around the mouth and the iris, everything else stays as it is.
Reads ../../crowd/source and never changes it. python paint.py -> ../maps/surfer-faces.png. Needs Pillow and NumPy, and for Kip's clean skin a Mac, because his first painting script uses its fonts."""
import os, random, sys
from math import *
import numpy as np
from PIL import Image, ImageChops, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); CROWD = os.path.join(HERE, '../../crowd/source'); sys.path.insert(0, CROWD); sys.dont_write_bytecode = True
import mouth, paint as C
from paint import Art, bez, lerp, mixc, P
from atlas import LOOKS, PAD
P = dict(P, kip=dict(skin='#f08a45', lip='#a8402a', iris=('#0a3038', '#2ec4b0')))
DARK, TEETH, TONGUE = '#431424', '#fff9e6', '#ff6d72'
CELL, EYE = (320, 256), 128          # one mouth, one iris, in pixels
FACES = ['frozen', 'screaming', 'dizzy']


def skin(n, clean):
    """His or her face without the mouth, with the same grain as on the big picture."""
    if n != 'kip':
        keep = {}; done = Art.done
        def catch(a, *k): keep['a'] = a; return done(a, *k)
        Art.done = catch; C.face(n, lambda a, p: None, *{'finn': (15, .75), 'luna': (5, .5), 'bo': (0, .45), 'june': (0, .7), 'coco': ()}[n]); Art.done = done; return keep['a']
    a = Art('face', '#000000'); a.w, a.h = 1520, 752; a.im = clean.resize((a.w * 2, a.h * 2), Image.Resampling.LANCZOS); a.d = ImageDraw.Draw(a.im); return a


def inside(a, shape, draw):
    """Draws only within a shape."""
    K = Image.new('L', a.im.size, 0); ImageDraw.Draw(K).polygon(a.q(shape), fill=255); was = a.im.copy(); draw(); a.im = Image.composite(a.im, was, K); a.d = ImageDraw.Draw(a.im)


def hole(L, R, top, bottom, side=.012):
    up = bez([L, (lerp(L[0], R[0], .28), top), (lerp(L[0], R[0], .72), top), R]); dn = bez([L, (L[0] - side, bottom), (R[0] + side, bottom), R]); return up, dn


def frozen(a, p, n, k):
    # chattering teeth: a crooked box, blue lips, frost on the cheeks
    random.seed(n + 'cold')
    for s in (-1, 1): a.soft(.5 + s * .118, .635, .034, .072, '#7fd0ff', .85)
    w = dict(kip=.088, coco=.092, finn=.084, luna=.074, bo=.094, june=.08)[n]; y0, y1 = .735, .865; m = 9; jig = [random.uniform(-.011, .011) for _ in range(2 * m)]
    up = [(.5 - w + 2 * w * i / (m - 1), y0 + (.012 if i % 2 else -.006) + jig[i] * .4 + .02 * abs(2 * i / (m - 1) - 1) ** 3) for i in range(m)]; dn = [(x, y1 + (.012 if i % 2 else -.008) + jig[m + i] * .4 - .02 * abs(2 * i / (m - 1) - 1) ** 3) for i, (x, _) in enumerate(up)]
    grow = lambda q, d: [(.5 + (x - .5) * (1 + d * 1.4), y + (d * .16 if y > .8 else -d * .16)) for x, y in q]
    a.poly(grow(up, .125) + grow(dn, .125)[::-1], '#2a4c86'); a.poly(grow(up, .06) + grow(dn, .06)[::-1], DARK); a.poly(up + dn[::-1], TEETH)
    for i in range(1, m - 1): a.line([up[i], dn[i]], DARK, 3.4 * k)
    a.line([(lerp(u[0], d[0], .5), lerp(u[1], d[1], .5) + (.006 if i % 2 else -.006)) for i, (u, d) in enumerate(zip(up, dn))], DARK, 5 * k)
    if n == 'finn': a.poly([up[4], up[5], (up[5][0], .80), (up[4][0], .80)], DARK)
    for i, l in ((1, .045), (2, .095), (3, .035), (6, .06)):      # icicles on the lower lip
        x, y = grow(dn, .125)[i]; a.poly([(x - .009, y - .006), (x + .009, y - .006), (x + .001, y + l)], '#d9f6ff'); a.line([(x - .003, y), (x, y + l * .6)], '#ffffff', 2 * k)
    for s in (-1, 1):                                     # frost flowers
        for t in range(3): c, d = .015 * cos(t * pi / 3 + .3), .030 * sin(t * pi / 3 + .3); x = .5 + s * .118; a.line([(x - c, .635 - d), (x + c, .635 + d)], '#f2fdff', 3.6 * k)


def screaming(a, p, n, k):
    w, top, bot = dict(kip=(.072, .655, .985), coco=(.078, .65, .99), finn=(.070, .66, .975), luna=(.062, .665, .985), bo=(.080, .655, .985), june=(.066, .66, .98))[n]
    L, R = (.5 - w, .775), (.5 + w, .765 if n in ('finn', 'bo') else .775); up, dn = hole(L, R, top, bot + .03, .024); lip = [(.5 + (x - .5) * 1.13, .80 + (y - .80) * 1.11) for x, y in up + dn[::-1]]
    a.poly(lip, p['lip']); a.poly(up + dn[::-1], DARK)
    def more():
        a.oval(.5, bot + .005, w * .80, .085, '#d9444f'); a.oval(.5, bot + .015, w * .66, .075, TONGUE); a.line([(.5, bot - .045), (.5, bot + .02)], '#d9444f', 4 * k)       # tongue
        a.oval(.5, .79, .0085, .030, '#e0535e')                                                                                                                         # and what dangles behind it
        a.poly(up + [(x, y + .040) for x, y in up[::-1]], TEETH)
        if n == 'finn': a.rect(.497, .66, .505, up[20][1] + .040, DARK)
    inside(a, up + dn[::-1], more)


def dizzy(a, p, n, k):
    for s in (-1, 1): a.soft(.5 + s * .115, .65, .036, .075, '#9ccb4a', .62)
    w = dict(kip=.088, coco=.09, finn=.084, luna=.076, bo=.092, june=.086)[n]
    wave = lambda x, h=.024: .775 + h * sin((x - .5 + w) / (2 * w) * 3.0 * tau * .82 + .4) - .10 * (x - .5) * 2
    q = [(x, wave(x)) for x in np.linspace(.5 - w, .5 + w, 50)]
    def tongue(x, l, d=0):
        r = .020; y = wave(x) + d; t = [(u, wave(u) + d) for u in np.linspace(x + r, x - r, 9)] + [(x - r * 1.1, y + l * .7)] + [(x + r * 1.15 * cos(b), y + l * .72 + l * .34 * sin(b)) for b in np.linspace(pi, 0, 14)] 
        a.poly([(x + (u - x) * 1.22, v + (.010 if v > y + .02 else 0)) for u, v in t], DARK); a.poly(t, TONGUE); a.line([(x, y + .02), (x + .002, y + l * .70)], '#d9444f', 4 * k)
    if n in ('luna', 'june'): a.line([(x, y + .014) for x, y in q[4:-4]], mixc(p['skin'], p['lip'], .5), 8 * k); tongue(.5 + w * .5, .125); a.line(q, '#4a1a20', 10 * k); return
    low = [(x, y + .012 + .085 * sin(pi * i / 49) ** .7) for i, (x, y) in enumerate(q)]                                                                                    # the others can't close it any more
    a.poly([(x, y - .010) for x, y in q] + [(x, y + .018) for x, y in low[::-1]], p['lip']); a.poly(q + low[::-1], DARK); inside(a, q + low[::-1], lambda: a.poly(q + [(x, y + .030) for x, y in q[::-1]], TEETH))
    if n == 'finn': x = .5 - w * .1; a.rect(x, wave(x), x + .009, wave(x) + .036, DARK)
    tongue(.5 + w * .42, .135, .032)


def eye(n, f):
    p = P[n]; a = Art('eye', '#fffaf0'); a.w = a.h = EYE * 2 - 16; a.im = Image.new('RGB', (a.w * 2,) * 2, '#fff8ec'); a.d = ImageDraw.Draw(a.im); lo, hi = p['iris']
    if f == 'frozen':
        ice = mixc(hi, '#c9f3ff', .62); a.oval(.5, .5, .6, .6, ice); a.oval(.5, .5, .33, .33, mixc(lo, '#123a66', .6))
        for t in range(3):
            c, s = cos(t * pi / 3 + pi / 6), sin(t * pi / 3 + pi / 6); a.line([(.5 - .25 * c, .5 - .25 * s), (.5 + .25 * c, .5 + .25 * s)], '#ffffff', 9)
            for e in (-1, 1): x, y = .5 + e * .15 * c, .5 + e * .15 * s; [a.line([(x, y), (x + e * .10 * cos(atan2(s, c) + g), y + e * .10 * sin(atan2(s, c) + g))], '#ffffff', 6) for g in (-.9, .9)]
    if f == 'screaming':
        a.oval(.5, .5, .27, .27, mixc(lo, hi, .55)); a.oval(.5, .5, .18, .18, '#0f0a1c'); a.oval(.44, .43, .06, .06, '#ffffff')
    if f == 'dizzy':
        # A dark eye with a light swirl. A dark line on white turned to nothing in the game: a surfer's eye is about ten pixels wide there, and it turns.
        a.oval(.5, .5, .44, .44, mixc(lo, '#0f0a1c', .55)); a.oval(.5, .5, .385, .385, mixc(lo, hi, .3))
        a.line([((.5 + .036 * t * cos(t)), .5 + .036 * t * sin(t)) for t in np.linspace(0, 2.5 * pi, 160)], '#fff8ec', 30)
    return a.done(.2).resize((EYE, EYE), Image.Resampling.LANCZOS)


def main():
    S = Image.new('RGB', (2048, 1024), '#c08a68'); clean = mouth.clean_skin()
    for i, n in enumerate(LOOKS):
        for f, name in enumerate(FACES):
            a = skin(n, clean); k = 1.5 if n == 'kip' else 1; globals()[name](a, P[n], n, k); im = a.done(0 if n == 'kip' else .8); full = Image.fromarray(np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'))
            z = full.width / 1024; box = [round(v * z) for v in (352, 256, 672, 512)]; S.paste(full.crop(box).resize(CELL, Image.Resampling.LANCZOS), (i * CELL[0], f * CELL[1]))
            j = i + 6 * f; S.paste(eye(n, name), (j % 16 * EYE, 768 + j // 16 * EYE))
    out = os.path.join(HERE, '../maps/surfer-faces.png'); S.save(out, optimize=True); print(S.size, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__': main()
