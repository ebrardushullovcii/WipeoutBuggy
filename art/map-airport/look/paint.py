"""The colours of the ground: a mown airfield on a pink morning, lilac taxiways and a dark runway.

  python look/paint.py       after source/land.py. Writes work/paint.npz

Only colours. How the car grips comes from the plain map's colours, which look.py keeps in a second layer called Kind."""
import json, sys
from math import *
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'source')); import design
land = np.load('work/map.npz'); Z = land['z'].astype(float); plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float)


def noise(size, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), size, mode='wrap'); return n / n.std()


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


A, B, C_, D = noise(17, 1), noise(6, 2), noise(2.2, 3), noise(.8, 4); fine = .55 * C_ + .45 * D; gy, gx = np.gradient(gaussian_filter(Z, 1.2)); slope = np.hypot(gx, gy); hollow = ease(.2, 2.4, gaussian_filter(Z, 9) - Z); crest = ease(.2, 1.9, Z - gaussian_filter(Z, 9)); shade = ease(-.05, .35, gx * -.6 + gy * .5)
rgb = lambda c: np.array(list(bytes.fromhex(c))) / 255.; C = np.zeros((*Z.shape, 3))


def dye(c, w=1.): C[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - C)


# ---- Grass: mown in long stripes, cool in the hollows, lime on the crests, clover and dandelions in drifts
turn = .22 * np.sin(X / 95 + .5) + .18 * np.sin(Y / 80 + 1.); stripe = np.sin((Y * np.cos(turn) - X * np.sin(turn)) * pi / 9)
dye('8fd062'); dye('c0e468', .8 * ease(.0, 1.1, crest + .35 * A + .2 * fine)); dye('4db26c', .8 * ease(.1, .85, .55 * shade + .6 * hollow + .16 * A + .1 * C_)); dye('ecea7c', .5 * ease(.9, 1.9, A + .5 * crest + .25 * fine))
dye('d8f590', .5 * ease(-.12, .12, stripe) * ease(.55, .3, slope)); dye('4aa862', .34 * ease(.12, -.12, stripe) * ease(.55, .3, slope))
dye('ffa9c4', .22 * ease(1.25, 2.1, .9 * B + .7 * D) * ease(.5, .2, slope)); dye('ffe98a', .3 * ease(1.5, 2.3, -.8 * B + .8 * noise(.8, 9)) * ease(.5, .2, slope))
edge = (np.hypot(X / design.OVAL[0], Y / design.OVAL[1]) - 1) * min(design.OVAL); dye('4fae83', .45 * ease(2, 26, edge + 4 * B))      # longer grass on the bank round the playground
# ---- Tarmac. Lilac on the taxiways, darker on the runway, with worn edges, patches and rubber
road = land['d_road']; R = np.hypot(X, Y); W = plan['runway']
dye('b9a58f', ease(11.6, 9.2, road + .6 * C_)); dye('bdb4bd', ease(9.9, 8.6, road + .25 * C_)); dye('a79ea9', .55 * ease(.2, 1.4, B) * ease(9, 8, road)); dye('8f8794', .5 * ease(1.1, .3, np.minimum(abs(road - 1.4), abs(road + 1.4)) + .2 * C_))
plaza = ease(27, 23, R + .8 * C_); dye('eadcd2', plaza); dye('cfc0c0', .5 * plaza * ease(.1, 1.2, B)); dye('bdb4bd', ease(17, 14, R) * .5)
strip = np.minimum(W['half'] - abs(Y - W['y']), 266 - abs(X)); dye('b9a58f', ease(-2.6, -.4, strip + .5 * C_)); dye('6e6b78', ease(-.6, .8, strip)); k = ease(0, 2, strip); dye('83808c', .7 * k * ease(.3, 1.5, B)); dye('55525f', .55 * k * ease(.2, 1.3, noise(9, 11) + .3 * C_) * ease(11, 3, abs(Y - W['y'])))
# ---- Round the pieces
for x, y, deg, l, w, h, top in plan['piers']:
    u, v = design.local(X, Y, x, y, deg); a, b = abs(u) - l / 2, abs(v) - w / 2; out = np.hypot(np.maximum(a, 0), np.maximum(b, 0)); low = ease(20, 17, out + .5 * C_); dye('eadcd2', low); dye('3f8fae', ease(15, 14, out)); m = np.maximum(a, b); s = np.sin(v * pi / 3.)
    dye('fff2da', ease(.8, .2, out)); dye('7fcf72', ease(-1., -2., m)); dye('b2e27c', .75 * ease(-1., -2., m) * ease(-.2, .2, s))
for i, (x, y, deg, l, w, h, top) in enumerate(plan['cases']): u, v = design.local(X, Y, x, y, deg); q = design.roof(u, v, l, w, h); dye(('e0503f', '2f9c90', 'f2a531', '3f6fae', 'c9568c')[i], ease(.2, 1., q + .2 * C_))
for x, y, deg, top in plan['planes']: q = design.plane(*design.local(X, Y, x, y, deg), *design.PLANE); dye('5da877', .7 * ease(-.8, .1, q + .3 * C_)); dye('f2e6d2', ease(.2, .7, q))
x, y, deg, h, top = plan['stairs']; u, v = design.local(X, Y, x, y, deg); dye('eadcd2', ease(0, 1, np.minimum(np.minimum(u + 42, 16 - u), 15 - abs(v)) / 2 + .2 * C_)); dye('ff8638', ease(0, 1.5, np.minimum(np.minimum(u + 34, 1.5 - u), 12.5 - abs(v))))
for x, y, t, z in plan['halls']: u, v = design.local(X, Y, x, y, t); dye('eadcd2', ease(0, 1.4, np.minimum(17 - abs(u), 16 - abs(v)) + .5 * C_)); dye('9a919c', ease(0, 1.4, np.minimum(15 - abs(u), 9.5 - abs(v))))
for x, y, z, a, b in plan['kickers']: q = np.hypot(X - x, Y - y); dye('eadcd2', ease(15.4, 14.2, q + .4 * C_)); dye('9a919c', ease(13.6, 12.8, q))
for b in plan['belts']: x, y, z = b['button']; dye('eadcd2', ease(7.4, 6.2, np.hypot(X - x, Y - y) + .3 * C_))
x, y, z = plan['engine']; dye('eadcd2', ease(15, 12, np.hypot(X - x, Y - y) + C_) * (strip < 1)); x, y, *_ = plan['tower']; dye('eadcd2', ease(10, 8, np.hypot(X - x, Y - y) + .5 * C_)); x, y, *_ = plan['board']; dye('eadcd2', ease(0, 1.4, np.minimum(6 - abs(Y - y), 18 - abs(X - x)) + .5 * C_))
x, y, z = plan['catch']; L = design.LANE; t = degrees(atan2(y - design.engine[1], x - design.engine[0])); u, v = design.local(X, Y, x, y, t); dye('e8dcae', .55 * ease(0, 6, np.minimum(np.minimum(u + 12, L[0] - 10 - u), L[1] / 2 - abs(v))) * (.5 + .5 * ease(-.3, .3, np.sin(u * pi / 7)))); dye('eadcd2', ease(13, 11, np.hypot(X - x, Y - y) + .5 * C_))
x, y, t, z = plan['race_out']; dye('bdb4bd', ease(0, 2, np.minimum(40 - abs(X - x), 10 - abs(Y - y)) + .5 * C_)); x, y, t, z = plan['race_in']; dye('bdb4bd', ease(0, 2, np.minimum(np.minimum(x + 60 - X, X - x + 22), 9 - abs(Y - y)) + .5 * C_))
C *= (1 + .035 * fine)[..., None]; np.savez('work/paint.npz', rgb=np.clip(C, 0, 1).astype('f4'))
if __name__ == '__main__':
    from PIL import Image
    n = np.stack([-gx, -gy, np.ones_like(Z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([.6, -.3, .62]); Image.fromarray((np.clip(C * (.5 + .7 * np.clip(n @ (l / np.linalg.norm(l)), 0, 1))[..., None], 0, 1)[::-1] * 255).astype('u1')).save('work/paint.png')
