"""The colours of the ground: a moon made of cheese, with a face you see from above.

Everything is placed by work/map.json and work/map.npz, so a moved road, crater or square takes its colours along. Only colours, never heights.

There is one colour per metre, so an edge fades over a metre here. The game draws the sharp ones on top, with Game/Tools/shaders/moon_ground.hlsl. That's why everything with a hard edge ends SHY metres further inside here: whoever changes a colour or a size changes it there, too."""
import json
from math import *
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

# The Big Cheese's own colours, from map-coast/pieces/storm-tide
RIND, CHEESE, PALE, CREAM, HOLE, DEEP = 'e08a1c', 'fdd35a', 'ffea96', 'fff3cc', 'c26f12', '8a430c'
WHITE, INK, TEAL, TEAL_DARK, BROW, BROW_LIGHT, LIP, MOUTH, TONGUE, BLUSH, NOSE = 'fffaf0', '1d2436', '1fa39a', '0d6468', '8f4214', 'c8702a', 'd4661f', '7d1a33', 'ff7f86', 'ff7d5a', 'f58f45'
SHY = 1.5
MOLD, MOLD_DEEP, RED = '6fa9b8', '2f6c8c', 'e0413a'


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rgb(c): return np.array(list(bytes.fromhex(c))) / 255.


def pores(X, Y):
    """The small holes, one in every square of 16 m: metres to its middle, and its radius. The game draws the same ones."""
    def dice(x, y): q = np.modf(np.stack((x * .1031, y * .1030, x * .0973)) % 1.)[0]; q = q + (q * (q[[1, 2, 0]] + 33.33)).sum(0); return ((q[0] + q[1]) * q[2]) % 1.
    x, y = np.floor(X / 16.), np.floor(Y / 16.); return np.hypot(X - (x + .22 + .56 * dice(x + 40, y + 60)) * 16, Y - (y + .22 + .56 * dice(x + 190, y + 60)) * 16), .9 + 1.7 * dice(x + 40, y + 310) ** 2


def circle(q): q = np.asarray(q)[:, :2]; a, b, c = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)[0]; return a, b, sqrt(c + a * a + b * b)      # the grin is part of one


def paint(plan, land):
    Z = land['z'].astype(float); X0, X1, Y0, Y1 = plan['extent']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); road, grin = land['d_road'].astype(float), land['d_grin'].astype(float)
    def noise(size, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), size, mode='wrap'); return n / n.std()
    big, mid, small, fine = noise(26, 1), noise(9, 2), noise(3.2, 3), noise(1.1, 4); grain = .6 * small + .4 * fine
    C = np.empty((*Z.shape, 3)); C[:] = rgb(CHEESE)
    def dye(c, w=1.): C[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - C)
    gy, gx = np.gradient(gaussian_filter(Z, 1.)); slope = np.hypot(gx, gy); high = Z - gaussian_filter(Z, 11); R = np.hypot(X, Y)
    A, B = plan['oval']; edge = (np.hypot(X / A, Y / B) - 1) * min(A, B)
    near = lambda q: cKDTree(np.asarray(q)[:, :2]).query(np.stack((X, Y), -1), workers=2)[0]

    # ---- Cheese: pale where the light sits on the waves, golden in between, rind where it's steep or low
    dye(PALE, .95 * ease(-.1, 1.7, high + .35 * mid)); dye(CREAM, .75 * ease(1.1, 2.6, high + .4 * small)); dye('f4b23c', .8 * ease(.2, 2.1, -high + .3 * mid)); dye(RIND, .55 * ease(.3, .52, slope + .04 * small))
    # Blue cheese: veins in a few places, never on his features
    quiet = ease(30, 44, grin) * ease(12, 20, road) * ease(44, 58, R) * ease(-8, -24, edge)
    for x, y, r, *_ in plan['bowls']: quiet = quiet * ease(r + 6, r + 16, np.hypot(X - x, Y - y))
    for q in plan['brows']: quiet = quiet * ease(18, 28, near(q))
    patch = ease(.0, .8, big) * quiet; vein = np.exp(-(noise(7, 11) / .13) ** 2) + .8 * np.exp(-(noise(4.5, 12) / .10) ** 2)
    dye(MOLD, .5 * patch * ease(.2, 1.2, mid + .4 * grain)); dye(MOLD_DEEP, .85 * patch * np.clip(vein * (.8 + .3 * small), 0, 1))
    # Pores, so you see how fast you are
    d, r = pores(X, Y); dye(CREAM, .5 * quiet * ease(r + 1.6, r + .4, d)); dye(HOLE, .85 * quiet * ease(r - .3, r - 1.3, d)); paint.pores = quiet
    for q in (-1, 1): dye(BLUSH, .72 * ease(56, 10, np.hypot((X - q * 226) / 1.1, Y + 22) + 3 * mid))                     # red cheeks

    # ---- Holes in the cheese: a bright lip, a glowing wall, dark at the bottom
    for i, (x, y, r, *_) in enumerate(plan['bowls'][2:]):
        d = np.hypot(X - x, Y - y) + .5 * small; dye(CREAM, .85 * ease(r + 5, r + .5, d)); dye('eb9a26', ease(r + .3 - SHY, r - 1.3 - SHY, d)); dye(HOLE, ease(r - 1, .62 * r, d)); dye('9a4c12', .9 * ease(.62 * r, .22 * r, d)); dye('f9b84a', .7 * np.exp(-((d - .8 * r) / 1.1) ** 2) * ease(-.2, .8, (Y - y) / r))
    # ---- Eyes. He's looking at the tank on his nose, because it tickles
    for x, y, r, *_ in plan['bowls'][:2]:
        d = np.hypot(X - x, Y - y); up = (Y - y) / np.maximum(d, 1); a = atan2(-y, -x); px, py = x + 8 * cos(a), y + 8 * sin(a); e = np.hypot(X - px, Y - py); t = np.arctan2(Y - py, X - px)
        dye(BROW, ease(r + 4.2 - SHY + 3 * np.clip(up, -.4, 1), r + 2.8 - SHY + 3 * np.clip(up, -.4, 1), d)); dye(WHITE, ease(r + .6, r - .8, d)); dye('cfdfea', .75 * ease(.72 * r, r, d) * ease(r + .6, r - .8, d) * ease(-.3, .9, up))
        dye(TEAL_DARK, ease(24.5, 23, e)); dye(TEAL, ease(22.6, 21, e)); dye('5fe0c8', .75 * ease(22, 15, e) * (.5 + .5 * np.sin(t * 26 + 1.5 * small)) * ease(12, 14, e)); dye(INK, ease(14, 12.6, e)); dye(WHITE, ease(5.4, 4.2, np.hypot(X - px + 7, Y - py - 9))); dye(WHITE, ease(2.7, 1.7, np.hypot(X - px - 7, Y - py + 7)))
    # ---- Eyebrows, combed towards the middle
    for q in plan['brows']:
        q = np.asarray(q); k = cKDTree(q[:, :2]).query(np.stack((X, Y), -1), workers=2); d, i = k; dye(BROW, ease(15 - SHY, 13.8 - SHY, d)); dye(BROW_LIGHT, .9 * ease(13, 11, d) * ease(.35, .85, np.sin(d * 1.15 + i * .33 + .6 * small))); dye('e89a4a', .5 * ease(2.2, .4, d))
    # ---- The grin: lips, a dark mouth, a tongue, three teeth
    gx, gy, gr = circle(plan['grin']); t = np.degrees(np.arctan2(Y - gy, X - gx)); out = np.hypot(X - gx, Y - gy) - gr
    dye(LIP, ease(30.2 - SHY, 29 - SHY, grin)); dye('f08a3a', .8 * np.exp(-((grin - 26.5) / 1.4) ** 2)); dye(MOUTH, ease(23.5, 22, grin)); dye('4a0f24', .7 * ease(12, 3, grin)); dye('a8334c', .75 * ease(22, 20, grin) * ease(.45, .8, np.sin(t * radians(1) * gr * tau / 11 + .15 * small)))
    dye(TONGUE, ease(10.8 - SHY, 9.6 - SHY, np.hypot(np.maximum(abs((t + 96.5) * radians(1) * gr) - 26, 0), out - 5)) * ease(23, 21, grin)); dye('e85f70', .8 * ease(1.2, .3, abs(out - 5)) * ease(24, 20, abs((t + 96.5) * radians(1) * gr)))
    for x, y, q in plan['teeth']:
        a = radians(q); u = abs((X - x) * cos(a) + (Y - y) * sin(a)); w = abs((Y - y) * cos(a) - (X - x) * sin(a)); m = ease(24.6, 23.2, grin) * ease(30, 28, w); dye('b9cbd6', m * ease(10.6, 9.6, u)); dye(WHITE, m * ease(9.2, 7.6, u)); dye('dfeaf0', .8 * m * ease(.9, .2, abs(u - 3.4)))
    # ---- Nose
    dye(NOSE, .95 * ease(41, 31, R + 1.2 * mid)); dye('ffb873', .8 * ease(27, 12, np.hypot(X + 9, Y - 11)))
    # ---- The ski jump: a white run with red edges, and lines that show how far you came
    x, y, deg, h, top = plan['ramp']; u, v = x - X, Y - y; on = ease(12.4 - SHY, 11.4 - SHY, abs(v)) * ease(-27.5 + SHY, -26.5 + SHY, u) * ease(1.6 - SHY, .6 - SHY, u)
    dye('f4f7fb', on); dye('9fc3e0', .8 * on * ease(.3, .8, np.sin(v * 1.6))); dye(RED, on * ease(9.4, 10.2, abs(v))); dye(RED, on * ease(-3, -2, u))
    # ---- Roads: trodden dust, pale and easy to see from far away, with a rind along the edges
    dye('d58a24', .8 * ease(12.5, 7.5, road + .3 * small)); dye(CREAM, ease(7.6 - SHY, 6.6 - SHY, road + .2 * small)); dye('fffdf0', .5 * ease(.9, .2, road + .2 * small))
    dye(CREAM, ease(24 - SHY, 22 - SHY, R + .4 * small)); dye('e9c88e', .6 * ease(23, 14, R + small) * ease(.2, .9, small))
    # ---- The edge crumbles to rind
    dye(RIND, .75 * ease(-14, 10, edge + 3 * mid)); dye(HOLE, .85 * ease(8, 46, edge + 4 * mid))
    for x, y, r in ((302, 60, 13), (-300, -90, 15), (-130, 262, 14), (150, 262, 10), (60, -276, 13), (-250, 214, 15), (262, -232, 17), (320, -120, 9), (-322, 60, 12)):
        d = np.hypot(X - x, Y - y) + small; dye(DEEP, .8 * ease(r, r - 3, d) * ease(4, 12, edge))
    C *= (1 + .05 * grain)[..., None]; return np.clip(C, 0, 1)


def edges(plan, land):
    """What the game's material draws the sharp edges from: metres to the nearest road, the grin, the nearest eyebrow and the edge of the nearest hole, less than 0 inside. One of each per point of the ground."""
    X0, X1, Y0, Y1 = plan['extent']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); at = np.stack((X, Y), -1); far = 60.
    brow = np.minimum.reduce([cKDTree(np.asarray(q)[:, :2]).query(at, workers=2)[0] for q in plan['brows']]); hole = np.full(X.shape, far)
    for x, y, r, *_ in plan['bowls'][2:]: hole = np.minimum(hole, np.hypot(X - x, Y - y) - r + .5)
    return [np.minimum(q, far) for q in (land['d_road'].astype(float), land['d_grin'].astype(float), brow, hole)]


if __name__ == '__main__':
    from PIL import Image
    plan = json.loads(Path('work/map.json').read_text()); land = np.load('work/map.npz'); C = paint(plan, land); G = np.gradient(land['z'].astype(float)); N = np.stack([-G[1], -G[0], np.ones_like(G[0])], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); L = np.array([-.55, .35, .75]); L /= np.linalg.norm(L)
    Image.fromarray((np.clip(C * (.4 + .75 * np.clip(N @ L, 0, 1))[..., None], 0, 1)[::-1] * 255).astype('u1')).resize((1362, 1162), 3).save('work/paint.png')
