"""Two animals to look at on the moon. The cow jumps over it, again and again, and keeps count. The mice live in holes, because everybody told them what the moon is made of.
Metres, Z up, the front is -Y. The cow's origin is her middle, a mouse's is the ground in the middle of its hole."""
import sys
from math import *
from pathlib import Path
import numpy as np
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pieces/source'))
import rig, atlas
import pieces as P
from pieces import Shape, ball, box, disc, lathe, mix, move, rod, smooth, text, through, tube, turn
from paint import INK, RED, WHITE
NIGHT, PINK, GOLD, HOOF, GREY = '2a3352', 'ff9fb4', 'ffc93a', '4a3a36', '9aa3b8'


def sign(words, wide, high, letters, face, ink):
    t = text(words, letters, (0, -.06, -letters / 2), ink, .03); x = t.v[:, 0]; x -= (x.max() + x.min()) / 2; x *= min(1, (wide - .2) / np.ptp(x)); return Shape().add(box((0, 0, 0), (wide, .08, high), face, .02), t)


# ------------------------------------------------------------------ the cow
COW = dict(Root=((0, 0, 0), None), Body=((0, 0, 0), 'Root'), Head=((0, -2.6, .9), 'Body'), Tail=((0, 2.75, .9), 'Body'), FL=((.85, -1.7, -.9), 'Body'), FR=((-.85, -1.7, -.9), 'Body'), BL=((.85, 1.8, -.9), 'Body'), BR=((-.85, 1.8, -.9), 'Body'))


def cow(lod=0):
    k = (3, 2, 1)[lod]; n = (12, 8, 5)[lod]; b = Shape(); b.add(ball((0, 0, 0), (1.55, 2.95, 1.5), k + (lod == 0)).paint(WHITE))
    # patches lie in the colour of the points: whoever is near one of these places is black
    v = b.v; 
    for c, r in (((1.5, -.9, .6), 1.15), ((-1.4, .9, .7), 1.35), ((1.3, 1.7, -.1), .95), ((-1.3, -1.6, .1), .8), ((.2, 2.4, 1.1), .9)): b.c[np.linalg.norm(v - np.array(c), axis=1) < r] = mix(INK, INK, 0)
    b.add(ball((0, 1.5, -1.35), (.75, .8, .5), max(1, k - 1)).paint(PINK))
    if lod < 2: b.add(*[rod((x, y, -1.6), (x, y, -2.05), .11, 'ff7f9c', 6) for x in (-.3, .3) for y in (1.25, 1.75)])
    parts = [('Body', b)]
    if lod < 2:
        for q in (-1, 1): parts.append(('Body', turn(move(sign('LAP 4,012', 2.5, 1.15, .52, 'fff6df', RED), 0, -1.6, .15), 'Z', q * 90)))       # her number, on both sides
    h = Shape(); h.add(ball((0, -3.25, 1.35), (.8, .95, .85), k).paint(WHITE), ball((0, -4.05, 1.0), (.68, .55, .52), k).paint(PINK))
    for q in (-1, 1):
        h.add(ball((q * .34, -3.92, 1.72), (.27, .24, .34), max(1, k - 1)).paint(WHITE), ball((q * .32, -4.12, 1.7), (.13, .08, .18), 1).paint(INK), ball((q * .3, -4.52, 1.1), (.12, .08, .14), 1).paint('c4607c'))
        h.add(turn(ball((q * 1.1, -3.05, 1.75), (.55, .14, .27), max(1, k - 1)).paint(INK if q > 0 else WHITE), 'Y', q * 15, (q * .8, -3.05, 1.75)), tube(smooth([(q * .45, -3.05, 2.0), (q * .75, -3.0, 2.4), (q * .6, -3.05, 2.8)], 3 if lod == 0 else 1), .13, 5).paint('f0e0b8'))
    if lod < 2: h.add(tube(smooth([(-.35, -4.5, .82), (-.1, -4.62, .7), (.15, -4.6, .72), (.4, -4.45, .92)], 3), .05, 5).paint(INK))
    # a jam jar would be small for her, so she has the milk bucket
    h.add(move(turn(lathe([(.98, 0, GREY), (1.02, .08, 'dfe6f2'), (.78, 1.15, 'c6d0e2'), (.0, 1.17, 'c6d0e2')], n + 4), 'X', 12), 0, -3.0, 2.0))
    if lod < 2: h.add(tube(smooth([(-1.0, -3.0, 2.1), (-.75, -3.5, .75), (0, -3.55, .25), (.75, -3.5, .75), (1.0, -3.0, 2.1)], 3), .05, 5).paint(INK), ball((0, -3.45, -.05), (.3, .24, .32), 2).paint(GOLD))      # the handle is the chin strap, and her bell
    parts.append(('Head', h))
    parts.append(('Tail', Shape().add(tube(smooth([(0, 2.8, .9), (0, 3.6, 1.5), (0, 4.2, 1.0), (0, 4.7, 1.3)], 3 if lod == 0 else 1), .1, 5).paint(WHITE), ball((0, 4.85, 1.4), (.24, .42, .24), max(1, k - 1)).paint(INK))))
    for name in ('FL', 'FR', 'BL', 'BR'):
        x, y, z = COW[name][0]; parts.append((name, Shape().add(rod((x, y, z + .3), (x, y, z - 1.35), .42, WHITE, n, .3), rod((x, y, z - 1.35), (x, y, z - 1.85), .33, HOOF, n, .38))))
    return parts


def paddle(t):
    """She runs, although there is nothing to run on. Loops"""
    a = tau * t; s = lambda p, k=1: k * sin(a + p); return dict(Body=((0, 0, .12 * s(0)), (4 * s(1.2), 0, 2 * s(.5))), Head=((0, 0, 0), (9 * s(2.2), 0, 7 * s(0))), Tail=((0, 0, 0), (18 * s(1), 0, 30 * s(0))), FL=((0, 0, 0), (42 * s(0), 0, 0)), FR=((0, 0, 0), (42 * s(2.4), 0, 0)), BL=((0, 0, 0), (38 * s(3.4), 0, 0)), BR=((0, 0, 0), (38 * s(5.5), 0, 0)))


# ------------------------------------------------------------------ a mouse in its hole
MOUSE = dict(Root=((0, 0, 0), None), Mouse=((0, 0, 0), 'Root'), Head=((0, 0, 1.15), 'Mouse'), ArmL=((.42, -.12, .95), 'Mouse'), ArmR=((-.42, -.12, .95), 'Mouse'), Flag=((1.25, .55, .1), 'Root'))
FUR, BELLY = '8f98ad', 'dfe4ee'


def mouse(lod=0):
    k = (2, 2, 1)[lod]; n = (18, 12, 7)[lod]; hole = Shape().add(lathe([(1.75, -.12, 'c7a24a'), (1.55, .2, 'ffd34d'), (1.2, .34, 'ffe07a'), (.98, .2, 'd9a02c'), (.93, -.05, '3a2413'), (0, -.02, '24160c')], n))
    if lod == 0: r = np.random.default_rng(2); hole.add(*[ball((1.42 * cos(a), 1.42 * sin(a), .27), (.13, .13, .05), 1).paint('d9a02c') for a in np.linspace(.4, 5.9, 6)], *[ball((r.uniform(1.8, 2.3) * cos(a), r.uniform(1.8, 2.3) * sin(a), .06), r.uniform(.08, .16), 1).paint('ffd34d') for a in r.uniform(0, tau, 5)])
    parts = [('Root', hole)]
    m = Shape().add(ball((0, 0, .6), (.52, .46, .82), k).paint(FUR), ball((0, -.16, .6), (.38, .36, .62), k).paint(BELLY)); parts.append(('Mouse', m))
    h = Shape().add(ball((0, -.05, 1.5), (.52, .5, .46), k).paint(FUR), ball((0, -.5, 1.4), (.24, .32, .2), max(1, k - 1)).paint(BELLY), ball((0, -.83, 1.46), .1, 1).paint('ff6f91'))
    for q in (-1, 1):
        h.add(ball((q * .55, .06, 1.98), (.36, .09, .38), k).paint(FUR), ball((q * .55, -.02, 1.98), (.26, .06, .28), max(1, k - 1)).paint(PINK), ball((q * .2, -.42, 1.66), (.16, .12, .2), max(1, k - 1)).paint(WHITE), ball((q * .19, -.53, 1.66), (.08, .05, .11), 1).paint(INK))
    if lod == 0: h.add(box((0, -.62, 1.21), (.15, .05, .16), WHITE, .02), *[rod((q * .12, -.68, 1.42), (q * .62, -.62, 1.42 + d), .015, INK, 3) for q in (-1, 1) for d in (-.08, .08)])
    # a sieve on the head keeps out the meteors, almost
    h.add(lathe([(.44, 1.82, 'aab6cc'), (.5, 1.86, 'e4ebf6'), (.42, 2.12, 'c6d0e2'), (.2, 2.28, 'c6d0e2'), (0, 2.31, 'c6d0e2')], n - 4), rod((0, .42, 1.88), (0, 1.15, 1.98), .06, RED, 5)); parts.append(('Head', h))
    for name, q in (('ArmL', 1), ('ArmR', -1)): parts.append((name, Shape().add(tube([V((q * .42, -.12, .95)), V((q * .5, -.45, .82)), V((q * .22, -.72, 1.0))], .1, 5).paint(FUR), ball((q * .2, -.75, 1.02), .12, 1).paint(PINK))))
    crumb = through(Shape([(-.3, -.72, .98), (.3, -.72, .98), (0, -1.15, .98), (-.3, -.72, 1.2), (.3, -.72, 1.2), (0, -1.15, 1.2)], [(0, 2, 1), (3, 4, 5), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]), ('BEVEL', dict(width=.02, segments=1))) if lod == 0 else box((0, -.88, 1.09), (.4, .35, .2), 'ffd34d', 0); parts.append(('ArmR', crumb.paint('ffd34d')))
    parts.append(('Flag', Shape().add(rod((1.25, .55, 0), (1.25, .55, 2.0), .045, 'c98a4a', 5), *([move(sign('MINE', 1.05, .6, .34, WHITE, RED), 1.8, .52, 1.66)] if lod < 2 else [box((1.8, .55, 1.66), (1.05, .06, .6), WHITE, 0)]))))
    return parts


DOWN = 2.75
def nibble(t):
    """Eats, looks left, eats, looks right. Loops"""
    a = tau * t; chew = sin(12 * a) * (sin(a) > -.2); look = 38 * np.clip(3 * sin(a) ** 3, -1, 1) * (abs(sin(a)) > .5); return dict(Mouse=((0, 0, .03 * sin(2 * a)), (0, 0, .3 * look)), Head=((0, 0, 0), (4 * chew, 0, .7 * look)), ArmL=((0, 0, 0), (5 * chew, 0, 0)), ArmR=((0, 0, 0), (5 * chew, 0, 0)), Flag=((0, 0, 0), (0, 5 * sin(2 * a), 0)))
def duck(t):
    """A short fright, then gone. Ends under the ground"""
    up = .35 * sin(pi * min(1, t / .35)); e = np.clip((t - .3) / .6, 0, 1); return dict(Mouse=((0, 0, up - DOWN * e * e), (0, 0, 0)), Head=((0, 0, 0), (-14 * min(1, t / .2), 0, 0)), ArmL=((0, 0, 0), (-120 * min(1, t / .25), 0, 0)), ArmR=((0, 0, 0), (-120 * min(1, t / .25), 0, 0)), Flag=((0, 0, 0), (0, 16 * sin(5 * tau * t) * (1 - t), 0)))
def peek(t):
    """First the eyes, a look round, then all of it"""
    z = np.interp(t, [0, .2, .62, .85, 1], [-DOWN, -1.15, -1.15, .12, 0]); look = np.interp(t, [0, .22, .34, .5, .62, 1], [0, 0, 55, -55, 0, 0]); return dict(Mouse=((0, 0, z), (0, 0, look)), Head=((0, 0, 0), (0, 0, .3 * look)))
