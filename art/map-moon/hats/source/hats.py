"""Three hats for the water tank, won on the moon. Metres, Z up, the front is -Y. The origin is where a hat touches the rim of the tank, in the middle of its opening, as for the nine in art/tank-hats."""
import sys
from math import *
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pieces/source'))
import rig, atlas
import pieces as P
from pieces import Shape, ball, box, copies, disc, lathe, mix, move, rgb, rod, smooth, text, through, tube, turn
from paint import INK, RED, TEAL, WHITE
GOLD, STEEL, DARK, NIGHT, ORANGE = 'ffc93a', 'cfd9ea', '6f7a98', '2a3352', 'ff7a1f'
Z = V((0, 0, 1))


def hoop(r, z, w, colour, n=32, m=8):
    """A ring without an end."""
    q = P.loft([[((r + w * cos(tau * j / m)) * cos(tau * i / n), (r + w * cos(tau * j / m)) * sin(tau * i / n), z + w * sin(tau * j / m)) for i in range(n)] for j in range(m, -1, -1)], True, False); return q.paint(colour)


def sign(words, wide, high, letters, face, ink):
    """A small plate that looks to the front, with the words made to fit."""
    t = text(words, letters, (0, -.14, -letters / 2), ink, .06); x = t.v[:, 0]; x -= (x.max() + x.min()) / 2; x *= min(1, (wide - .5) / np.ptp(x)); return Shape().add(box((0, 0, 0), (wide, .2, high), face, .05), t)


def grow(s, k, at=(0, 0, 0)): s.v = s.v * k + at; return s


# ------------------------------------------------------------------ the moon boot, sole up
def outline(k=1., grow_=0.):
    """A shoe's sole from above, 14 m long. The toe points to -Y. k: how many points of the 32"""
    out = []
    for i in range(int(32 * k)):
        a = tau * i / int(32 * k); x, y = cos(a), sin(a); w = 3.5 + .55 * -y - .75 * exp(-((y - .15) / .35) ** 2); out.append(((w + grow_) * x, (7.1 + grow_) * y - 1.2))
    return out


def boot(lod=0):
    n = (32, 16, 10)[lod]; s = Shape(); k = n / 32
    # the leg is the opening and points down, the foot lies across it
    s.add(lathe([(0, 2.7, NIGHT), (3.2, 2.3, NIGHT), (4.0, 1.2, NIGHT), (4.3, 0, NIGHT)][::(1, 1, 3)[lod]] + [(4.75, -.05, ORANGE), (4.95, .7, ORANGE), (4.75, 1.4, ORANGE), (4.3, 1.42, WHITE), (4.45, 2.5, WHITE), (4.1, 3.4, 'dfe6f2'), (4.35, 4.4, WHITE), (4.2, 5.4, WHITE)][::(1, 1, 2)[lod]], n))
    foot = [(-.1, 4.2, .72), (.02, 5.0, .93), (.05, 6.0, 1.), (.05, 7.2, 1.), (0, 7.9, .98)]
    shell = P.loft([[(x * f, (y + 1.2) * f - 1.2, z) for x, y in outline(k)] for _, z, f in foot], True, True); shell.c = mix(WHITE, 'dfe6f2', np.clip((5.4 - shell.v[:, 2]) / 1.6, 0, 1)); s.add(shell)
    band = P.loft([[(x, y, z) for x, y in outline(k, g)] for z, g in ((7.75, -.05), (7.7, .32), (8.6, .38), (8.75, .1))], True, True).paint(ORANGE); s.add(band)
    # the profile that everybody knows from the picture, big enough to read while you build
    if lod < 2:
        for i in range(9 if lod == 0 else 5):
            y = -7.1 + i * (1.42 if lod == 0 else 2.7); half = 3.2 * sqrt(max(.05, 1 - ((y + 1.2) / 7.3) ** 2)) * .92 - .1; s.add(box((0, y, 8.88), (2 * half, .8 if lod == 0 else 1.2, .5), NIGHT, .1 if lod == 0 else 0))
    # what he stepped into
    s.add(turn(ball((1.1, -3.3, 9.35), (1.35, 1.15, .42), 2 - min(lod, 1)).paint('ff5fae'), 'Z', 20, (1.1, -3.3, 0)))
    if lod < 2: s.add(tube(smooth([(1.1, -3.3, 9.5), (1.3, -3.2, 10.6), (1.2, -3.4, 11.9), (1.7, -3.7, 12.7)], 4 if lod == 0 else 2), .3 if lod else np.interp(np.linspace(0, 1, 13), [0, .3, 1], [.55, .24, .3]), 8 - 2 * lod).paint('ff5fae'))
    # straps with buckles over the instep, and the loop to pull him on by
    for z, w in ((2.0, 1.), (3.35, 1.)):
        if lod < 2: s.add(hoop(4.55, z, .28, TEAL, n, 6)); s.add(box((0, -4.75, z), (1.5, .4, 1.0), GOLD, .12 if not lod else 0), box((0, -4.98, z), (.8, .2, .42), NIGHT, 0))
    if lod == 0:
        s.add(tube(smooth([(-.8, 4.6, 1.2), (-.8, 5.9, .3), (.8, 5.9, .3), (.8, 4.6, 1.2)], 5), .22, 6).paint(RED))
        for q in (-1, 1): s.add(turn(turn(move(sign('ONE GIANT LEFT', 6.4, 1.3, .8, RED, WHITE), 0, -4.05, 6.55), 'Z', q * 90), 'Z', 0))
    return P.dirt(s, 2.2, '7f8db5', .35)


# ------------------------------------------------------------------ the tinfoil hat
def foil(lod=0):
    n = (34, 18, 10)[lod]; rows = (13, 7, 4)[lod]; r = np.random.default_rng(3); v = []; H = 11.5
    prof = [(6.9, -.1), (6.6, .4), (4.75, .55), (4.5, 1.3)] + [(4.5 * (1 - t) ** .82 + .18, 1.3 + (H - 1.3) * t) for t in np.linspace(0, 1, rows)[1:]]
    if lod: prof = prof[:1] + prof[2:]
    for j, (a, z) in enumerate(prof):
        lean = .16 * max(0, z - 3) ** 1.35 / 2; ring = []
        for i in range(n):
            t = tau * (i + .5 * (j % 2)) / n; jag = (.55 if j == 0 else .3 if j < 3 else .34 * min(1, a / 2)) * r.uniform(-1, 1); q = a * (1 + (.06 if j < 3 else .03) * sin(3 * t + 1)) + jag * .8; ring.append((q * cos(t) + lean, q * sin(t), z + jag * (.45 if j < 3 else .25)))
        v.append(ring)
    s = P.loft(v, True, False); f = np.array(s.f); keep = s.v[f]; flat = Shape(keep.reshape(-1, 3), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(f))]); shade = r.uniform(0, 1, len(f)); nz = np.cross(keep[:, 1] - keep[:, 0], keep[:, 2] - keep[:, 0]); nz = nz / np.maximum(np.linalg.norm(nz, axis=1), 1e-6)[:, None]
    tone = np.clip(.5 + .35 * nz[:, 2] - .3 * nz[:, 1] + .45 * (shade - .5), 0, 1); flat.c = np.repeat(mix('5d6c94', 'f1f6ff', tone ** 1.3), 3, 0)      # every crease has its own light, because the paint isn't metal
    out = Shape().add(flat, P.loft([[(r_ * cos(tau * i / n), r_ * sin(tau * i / n), z) for i in range(n)] for r_, z in ((.02, 3.2), (3.4, 2.6), (4.2, 1.2), (4.7, .45))], True, False).paint('4a5678'))
    # the listening gear
    tip = V((.16 * (H - 3) ** 1.35 / 2, 0, H - .5)); wire = [tip, tip + V((-.2, 0, 1.6)), tip + V((.5, 0, 2.6))]; out.add(tube(smooth(wire, 4 if lod == 0 else 1), .16, 6 - lod).paint(DARK), ball(wire[-1] + V((0, 0, .5)), .72, 2 if lod < 2 else 1).paint(RED))
    if lod < 2:
        for q in (-1, 1):
            a = [(q * 2.6, -.4, 6.1), (q * 4.6, -.6, 7.5), (q * 5.2, -.6, 10.2)]; a = [V(p) + V((.45, 0, 0)) for p in a]; out.add(tube(smooth(a, 4 if lod == 0 else 2), .19, 6 - lod).paint(DARK))
            for d in (-.85, 0, .85): out.add(rod(a[-1] + V((d, 0, -.1)), a[-1] + V((d, 0, 1.9)), .15, STEEL, 6 - lod))      # two forks
            out.add(box(a[-1] + V((0, 0, -.1)), (2.1, .3, .5), STEEL, .08 if not lod else 0))
    if lod == 0:
        R = 5.15; t = text('THEY ARE CHEESE', .95, (0, 0, 0), INK, .05); x = t.v[:, 0]; x -= (x.max() + x.min()) / 2; x *= 6.9 / np.ptp(x)      # a strip of paper round the front
        def round_(x, out, z): a = x / R; k = R - .62 * (z - 2.6) + out; return np.stack([np.sin(a) * k + .35, -np.cos(a) * k, z], -1)
        plate = through(P.loft([[round_(x, .1, z) for x in np.linspace(-3.8, 3.8, 13)] for z in (2.55, 4.15)], False, False), ('SOLIDIFY', dict(thickness=.14, offset=0))).paint('ffe38a'); t.v = round_(t.v[:, 0], .16 - t.v[:, 1], t.v[:, 2] + 2.88); out.add(plate, t)
        for q in (-1, 1): k = turn(box((0, 0, 0), (1.5, .14, .6), 'e8a86c', .03), 'Y', q * 35); out.add(move(turn(move(k, 0, -4.62, 4.05), 'Z', q * 42), .35))
    return out


# ------------------------------------------------------------------ the goldfish bowl
BOWL = [(3.9, .25), (5.3, 1.6), (6.0, 3.4), (6.15, 5.0), (5.7, 6.9), (4.6, 8.5), (4.2, 9.1), (4.55, 9.6)]


def bowl(lod=0):
    """The parts that aren't see-through: what is in it."""
    n = (28, 16, 10)[lod]; s = Shape(); r = np.random.default_rng(5)
    s.add(lathe([(0, 1.9, NIGHT), (3.2, 1.65, NIGHT), (3.95, .9, NIGHT), (4.15, 0, GOLD), (4.4, .3, GOLD), (4.3, .42, GOLD), (4.7, 1.2, 'ff7fb8'), (4.9, 1.75, 'ff7fb8'), (3, 2.15, 'ff9ccb'), (0, 2.3, 'ff7fb8')], n))
    if lod < 2:
        for i in range(26 if lod == 0 else 8): a, q = r.uniform(0, tau), 4.5 * sqrt(r.uniform(.05, 1)); s.add(ball((q * cos(a), q * sin(a), 1.95 + .12 * (4.5 - q) / 2), r.uniform(.3, .5), 1).paint(('ffd34d', '35c9c0', 'ffffff', 'ff5f9e')[i % 4]))
        stone = 'c9a6ff'; c = Shape()
        for x in (-1.6, 1.6): c.add(move(lathe([(.8, 0, stone), (.8, 3.4, stone), (1.0, 3.5, stone), (1.0, 4.0, stone), (.8, 4.02, stone)], 10 - 2 * lod), x, 0, 0), move(lathe([(1.15, 0, RED), (.05, 1.6, RED)], 10 - 2 * lod), x, 0, 4.0))
        c.add(box((0, 0, 1.5), (3.0, 1.5, 3.0), stone, .1 if not lod else 0), box((0, -.8, .95), (1.0, .14, 1.9), NIGHT, 0)); s.add(move(turn(grow(c, .8), 'Z', -20), 2.1, 1.3, 1.9))
        for x, y, h in ((-3.0, 1.9, 4.2), (-2.3, 2.6, 3.2), (-3.6, .9, 2.8)): s.add(tube(smooth([(x, y, 1.8), (x + .35, y, 1.8 + h * .4), (x - .3, y, 1.8 + h * .75), (x + .2, y, 1.8 + h)], 3), np.linspace(.32, .06, 10), 5).paint('3fc46a'))
    s.add(hoop(4.45, 9.55, .26, 'e9fbff', n, 6 - lod))
    if lod == 0:
        t = Shape().add(box((0, 0, 0), (5.2, .2, 1.5), WHITE, .05), text('MAYOR', 1.0, (0, -.14, -.5), RED, .06)); s.add(move(t, 0, -4.95, .95))
    return s


def goldie(lod=0):
    """The goldfish, fat and very pleased. Looks to -Y"""
    k = 3 - lod; k = max(k, 1); s = Shape(); O, A = 'ff8a1c', 'ffc04a'; s.add(ball((0, 0, 0), (.46, .66, .52), k).paint(O), ball((0, -.1, -.2), (.4, .5, .33), max(1, k - 1)).paint(A))
    for q in (-1, 1):
        s.add(ball((q * .33, -.42, .2), (.2, .19, .24), max(1, k - 1)).paint(WHITE), ball((q * .4, -.57, .19), (.1, .07, .14), 1).paint(INK))
        if lod < 2: s.add(turn(ball((q * .33, -.44, .4), (.23, .2, .09), 1).paint(O), 'Y', q * 14, (q * .33, -.44, .4)), turn(ball((q * .62, .1, -.12), (.32, .2, .07), 1).paint(A), 'Y', q * 28, (q * .4, .1, -.12)))
        s.add(turn(ball((q * .2, 1.0, .12), (.13, .46, .3), 1).paint(A), 'Z', q * -24, (0, .6, 0)))
    s.add(ball((0, .1, .52), (.08, .38, .28), 1).paint(A))
    if lod == 0:
        s.add(tube(smooth([(-.17, -.6, -.12), (-.05, -.66, -.17), (.1, -.65, -.14), (.22, -.58, -.02)], 4), .035, 6).paint(INK))
        s.add(lathe([(.4, .5, NIGHT), (.4, .56, NIGHT), (.27, .57, NIGHT), (.25, 1.0, NIGHT), (.0, 1.01, NIGHT)], 14))       # the mayor has a top hat
        s.add(lathe([(.275, .58, RED), (.265, .7, RED)], 14))
    return move(turn(grow(s, 3.1), 'Z', -22), -.9, -1.7, 5.5)


def glass(lod=0):
    n = (28, 16, 10)[lod]; prof = BOWL if lod == 0 else BOWL[::2] + BOWL[-1:]; s = P.loft([[(r * cos(tau * i / n), r * sin(tau * i / n), z) for i in range(n)] for r, z in prof], True, False); s.paint('9fe6ff'); w = lathe([(5.55, 7.15, '5fd0ff'), (0, 7.2, '8fe4ff')], n); return Shape().add(s, w)


BOUNCE = [(0, 0, 0, 0, 1), (2, 0, 0, 0, .84), (5, 1.05, 5, 4, 1.10), (8, 1.75, 10, 8, 1.03), (11, 1.25, 8, 5, 1.05), (14, 0, 0, -2, .86), (17, .45, -4, -4, 1.05), (19, .55, -3, -3, 1.0), (22, 0, 0, 1, .95), (25, 0, .8, 0, 1.015), (29, 0, 0, 0, 1)]
def bounce(t): q = np.array(BOUNCE, float); up, front, side, flat = (float(np.interp(t * 29, q[:, 0], q[:, i])) for i in range(1, 5)); w = flat ** -.5; return {'Hat': ((0, 0, up), (front, side, 0), (w, w, flat))}      # the coast's nine bounce like this
