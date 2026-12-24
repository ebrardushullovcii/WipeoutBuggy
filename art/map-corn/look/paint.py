"""The finished colours of the ground: teal evening grass, warm brown soil under the corn, orange tracks, pale straw in the crop circles, cracked mud in the ditch.

Only colours. Heights, and what the car's tires feel, stay the layout's: build.py keeps the layout's own colours in a second layer called Kind,
and the game's export sorts grass and dirt by that one."""
import numpy as np
from math import *
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ground(plan, land):
    """One colour per square metre, 0 to 1, rows from the south."""
    Z = land['z'].astype(float); X0, X1, Y0, Y1 = plan['extent']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); at = np.stack((X, Y), -1)

    def noise(size, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), size, mode='wrap'); return n / n.std()
    A, B, C, D = noise(18, 1), noise(6, 2), noise(2.2, 3), noise(.8, 4); fine = .55 * C + .45 * D
    near = lambda q: cKDTree(np.asarray(q)[:, :2]).query(at, workers=-1)[0]
    gy, gx = np.gradient(gaussian_filter(Z, 1.2)); slope = np.hypot(gx, gy); shade = ease(-.05, .35, -gx * .75 + gy * .35)      # the sun stands low in the west
    hollow = ease(.2, 2.2, gaussian_filter(Z, 9) - Z); crest = ease(.2, 1.8, Z - gaussian_filter(Z, 9)); R = np.hypot(X, Y); road, ditch = land['d_road'].astype(float), land['d_ditch'].astype(float)
    P = plan['corn']['patch']; corn = np.zeros(Z.shape); k = np.kron(land['corn'], np.ones((P, P))); corn[:k.shape[0], :k.shape[1]] = k; corn = gaussian_filter(corn, .8)
    out = np.zeros((*Z.shape, 3)); rgb = lambda c: np.array(list(bytes.fromhex(c))) / 255.

    def dye(c, w=1.): out[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - out)
    # ---- Grass: warm on the crests, teal in the hollows, clover in drifts
    dye('6fa84a'); dye('a9bf4f', .8 * ease(0, 1.2, crest + .4 * A + .25 * fine)); dye('d8c65c', .45 * ease(.8, 1.7, crest + .5 * B + .2 * fine)); dye('3c8a5c', .85 * ease(.15, .8, .7 * shade + .5 * hollow + .18 * A + .1 * C)); dye('246b5c', .55 * ease(.6, 1.2, shade + .6 * hollow + .15 * fine))
    dye('a875b8', .55 * ease(1.25, 2., .8 * C + .7 * B + .3 * A) * ease(.6, .2, slope))
    # ---- Soil between the plants: warm brown, light enough that a flattened lane still reads as earth in the shade and not as a hole
    dye('a0683c', corn); dye('86552f', .45 * corn * ease(-.6, 1., B + .6 * C)); dye('c08a4e', .4 * corn * ease(.3, 1.4, A + .5 * fine))
    # ---- Tracks and the yard round the tank
    ruts = np.minimum(abs(road - 1.4), abs(road + 1.4)); open_ = 1 - .75 * corn
    dye('a9683f', ease(9.2, 7., road + .6 * C) * open_); dye('cf8f58', ease(7.2, 5.2, road + .5 * C) * open_); dye('a86c44', .6 * ease(.8, .1, ruts + .15 * C) * open_); dye('8fae4e', .5 * ease(.8, .1, abs(road) + .3 * abs(C)) * open_ * ease(20, 34, R))
    yard = ease(43, 36, R + 1.8 * C + 1.2 * B); dye('b9774a', yard); dye('dba268', ease(37, 28, R + 1.8 * C) * .9); dye('eabd80', .6 * ease(.3, 1.5, B + .5 * fine) * yard); dye('9d6140', .5 * ease(.6, 1.6, -B + .6 * C) * yard)
    lane = np.maximum(abs(X), abs(Y) - 50); dye('b27446', .55 * ease(.9, .2, abs(abs(X) - 1.4) + .2 * abs(C)) * ease(6, 2, lane))
    # ---- The ditch: lips of dry grass, sun-baked mud with a darker, still damp middle
    dye('c9b25c', .8 * ease(23, 18.5, ditch + .8 * C) * ease(13, 16, ditch)); dye('b98558', ease(17, 11, ditch + 1.3 * C)); dye('d9a878', ease(11.5, 6.5, ditch + 1.1 * C)); dye('b87f68', .75 * ease(5.5, 2.5, ditch + 1.6 * B + .5 * C))
    dye('8b5b50', .6 * ease(1.05, 1.6, abs(np.sin(X * .9 + 2.2 * C) * np.cos(Y * .85 + 2.2 * B)) + .35 * D + .3) * ease(12, 8, ditch)); dye('f0cfa0', .5 * ease(1., 1.9, D + .4 * C) * ease(12, 9, ditch))
    # ---- Crop circles: straw laid in a swirl
    for x, y, r in plan['circles']:
        d = np.hypot(X - x, Y - y); t = np.arctan2(Y - y, X - x); bare = np.maximum(ease(4.2, 3., abs(d - r)), ease(r * .42 + 1.2, r * .42, d)); dye('d9b75a', bare); dye('f7e3a0', .85 * bare * ease(-.1, .8, np.sin(d * 2.1 + t * 3) + .35 * C)); dye('a98338', .5 * bare * ease(.5, 1., -np.sin(d * 2.1 + t * 3)))
    # ---- Trodden earth round everything that throws you up, so nobody misses the foot of a ramp
    for x, y, *_ in plan['kickers']: d = np.hypot(X - x, Y - y); dye('a9683f', .85 * ease(15.5, 12.8, d + .7 * C)); dye('d39a62', .7 * ease(13.6, 12.6, d + .4 * C))
    for x, y, deg, l, h, _ in plan['barns']: a = radians(deg); u = (X - x) * cos(a) + (Y - y) * sin(a); v = (Y - y) * cos(a) - (X - x) * sin(a); d = np.hypot(np.maximum(0, abs(u) - l / 2), v) - h / .46; dye('8f5a3a', .9 * ease(3.5, .5, d + .7 * C))
    g = plan['greenhouses']; a = radians(g['deg']); u = (X - g['x']) * cos(a) + (Y - g['y']) * sin(a); v = (Y - g['y']) * cos(a) - (X - g['x']) * sin(a); dye('b9a07c', .9 * ease(6, 2, np.maximum(abs(u) - g['gap'] * g['n'] / 2, abs(v) - g['long'] / 2 - 4) + .7 * C))
    x, y, deg, h, _ = plan['ramp']; dye('a9683f', .9 * ease(5, 1, np.maximum(np.maximum(x - 28 - X, X - x - 18), abs(Y - y) - 13) + .7 * C))
    for x, y, r in [(plan['silo'][0], plan['silo'][1], 15), (plan['scarecrow'][0], plan['scarecrow'][1], 7), (*plan['race_out'][:2], 17), (*plan['race_in'][:2], 15)] + [(q[0], q[1], 14) for q in plan['gates']]: d = np.hypot(X - x, Y - y); dye('b27446', .9 * ease(r + 1, r - 3, d + .8 * C)); dye('d9a066', .6 * ease(r - 3, r - 7, d + .9 * C + B))
    out *= (1 + .04 * fine)[..., None]; return np.clip(out, 0, 1)
