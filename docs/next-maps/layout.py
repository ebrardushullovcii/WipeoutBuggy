"""Rough layouts of the five suggested maps: draws them and checks the numbers in the pages next to this file.

  python docs/next-maps/layout.py            draws all five and prints the checks
  python docs/next-maps/layout.py Ship Moon  only these

These are sketches to start the plain shapes from, not finished ground. Metres, +X east, +Y north, one height per square metre.
The drives use the coast's own test car, art/map-coast/source/roam.py. Needs numpy, scipy, matplotlib, numba and Pillow."""
import os, sys, types
import numpy as np
from math import cos, sin, pi, radians, degrees, hypot, atan2
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
STEEP = 40.                                   # degrees, the limit that steep.py uses for the maps we have


def soft(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def box(X, Y, x, y, w, l, turn=0.):
    """Distance to a rectangle, w along its own X and l along its Y. Below zero inside."""
    a = radians(turn); u = (X - x) * cos(a) + (Y - y) * sin(a); v = -(X - x) * sin(a) + (Y - y) * cos(a)
    p, q = np.abs(u) - w / 2, np.abs(v) - l / 2
    return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0)


def oval(X, Y, x, y, a, b):
    """About the distance to an ellipse. Below zero inside."""
    return (np.hypot((X - x) / a, (Y - y) / b) - 1) * min(a, b)


def curve(points, step=2.):
    """A smooth line through the points, one point every two metres."""
    P = np.array(points, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [P[-2][None]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]
    at = np.linspace(0, s[-1], int(s[-1] / step) + 1)
    return np.c_[np.interp(at, s, out[:, 0]), np.interp(at, s, out[:, 1])]


class Map:
    half = (340, 290); water = -50.; gravity = 9.81; from_m = 0

    def __init__(self):
        a, b = self.half
        self.gx, self.gy = np.arange(-a, a + 1.), np.arange(-b, b + 1.)
        self.X, self.Y = np.meshgrid(self.gx, self.gy); self.R = np.hypot(self.X, self.Y)
        self.wall = np.zeros(self.X.shape, bool)   # steep on purpose: hulls and house walls
        self.off = np.zeros(self.X.shape, bool)    # outside the playground
        self.solids = []                           # x, y, radius, height
        self.Z = self.ground().astype(float)
        self.roads = [curve(r) for r in self.ways]
        self.lay_roads(); self.smooth()

    def bump(self, d, h, w): self.Z += h * soft(1 - d / w)
    def level(self, d, z, w): k = soft(1 - d / w); self.Z += (z - self.Z) * k

    def waves(self, h, long, turn, bend=0.):
        """Long slopes that meet in a crest, like the dunes on Redwater. The crests turn over the map, so some always come at you."""
        a = radians(turn) + bend * np.sin(self.X / 95 + 1) * np.cos(self.Y / 80); u = (self.X * np.cos(a) + self.Y * np.sin(a)) / long
        self.Z = self.Z + h * (1 - np.abs(np.sin(pi * u)))

    def kickers(self, places, h=2.3, r=12.):
        for x, y in places: self.bump(np.hypot(self.X - x, self.Y - y), h, r)

    def lay_roads(self):
        """Even the ground under each road, wide enough for a boss, and let it run out softly."""
        for P in self.roads:
            P = P[self.from_m // 2:]; i, j = self.cell(P); z = nd.gaussian_filter1d(self.Z[j, i], 9, mode='nearest')
            d, k = cKDTree(P).query(np.c_[self.X.ravel(), self.Y.ravel()], distance_upper_bound=27.)
            near = np.isfinite(d); w = np.zeros(d.shape); t = np.zeros(d.shape)
            w[near] = soft(1 - (d[near] - 8) / 18); t[near] = z[k[near]]
            w = w.reshape(self.Z.shape) * ~self.wall; self.Z += (t.reshape(self.Z.shape) - self.Z) * w
        self.level(np.hypot(self.X, self.Y) - 13, float(self.Z[self.cell([(0, 0)])[::-1]][0]), 14)

    def smooth(self, s=1.6):
        k = ~(self.wall if self.wall.any() else np.zeros_like(self.off)); a = nd.gaussian_filter(self.Z * k, s); b = nd.gaussian_filter(k.astype(float), s)
        self.Z = np.where(k, a / np.maximum(b, 1e-6), self.Z)
        for _ in range(60):                         # the last step on every map: no open slope a car can't drive
            hot = nd.gaussian_filter(((self.slope() > 36) & k).astype(float), 3)
            if hot.max() < .01: break
            a = nd.gaussian_filter(self.Z * k, 3) / np.maximum(nd.gaussian_filter(k.astype(float), 3), 1e-6); self.Z += (a - self.Z) * np.clip(hot * 2, 0, .8) * k

    def cell(self, P):
        P = np.asarray(P, float).reshape(-1, 2)
        return (np.clip(np.round(P[:, 0] - self.gx[0]).astype(int), 0, len(self.gx) - 1), np.clip(np.round(P[:, 1] - self.gy[0]).astype(int), 0, len(self.gy) - 1))

    # ---- the checks
    def slope(self): b, a = np.gradient(self.Z); return np.degrees(np.arctan(np.hypot(a, b)))

    def walk(self):
        """Where surfers can walk, and how far it is to the tank, on a 2 m grid. Same step rule as the game's grids."""
        Z = self.Z[::2, ::2]; ok = (Z > self.water - .9) & ~self.off[::2, ::2]; h, w = Z.shape; n = np.arange(h * w).reshape(h, w); A, B, D = [], [], []
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = (slice(0, h - di), slice(max(0, -dj), w - max(0, dj))); b = (slice(di, h), slice(max(0, dj), w - max(0, -dj)))
            flat = 2 * hypot(di, dj); up = np.abs(Z[a] - Z[b]); go = ok[a] & ok[b] & (up <= .84 * flat)
            A.append(n[a][go]); B.append(n[b][go]); D.append(np.hypot(flat, up)[go])
        G = coo_matrix((np.concatenate(D), (np.concatenate(A), np.concatenate(B))), (h * w, h * w)).tocsr()
        i, j = self.cell([(0, 0)]); d = dijkstra(G, directed=False, indices=n[j[0] // 2, i[0] // 2]).reshape(h, w)
        return ok, d

    def check(self, drive=True):
        S = self.slope(); land = (self.Z > self.water - .9) & ~self.off; free = land & ~self.wall
        ok, d = self.walk(); o = {}
        o['steepest open ground, degrees'] = round(float(S[free].max()), 1); o['open m2 steeper than %d' % STEEP] = int((free & (S > STEEP)).sum())
        o['land m2'] = int(land.sum()); o['reachable on foot, %'] = round(100 * np.isfinite(d[ok]).mean(), 1)
        self.build = nd.maximum_filter(self.Z, 9) - nd.minimum_filter(self.Z, 9); self.build = (self.build < 1.5) & free
        o['an 8 m tower square fits, % of land'] = round(100 * self.build[land].mean()); near = land & (self.R < 150)
        o['same, within 150 m of the tank'] = round(100 * self.build[near].mean()); o['room for tower squares by the roads'] = self.squares()
        for k, P in enumerate(self.roads, 1):
            i, j = self.cell(P); z = self.Z[j, i]; L = np.hypot(np.hypot(*np.diff(P, axis=0).T), np.diff(z)).sum()
            g = np.abs(z[2:] - z[:-2]) / 4
            o['road %d' % k] = 'starts %.0f, %.0f, %.0f m long, %.0f m straight to the tank, on foot %.0f m, steepest %.0f%%' % (*P[0], L, hypot(*P[0]), d[j[0] // 2, i[0] // 2], 100 * g.max())
        if drive: o.update(self.drives())
        return o

    def squares(self):
        """How many 8 m squares fit beside the roads: 12 to 30 m from a road, 24 m apart, not where surfers land."""
        A = cKDTree(np.vstack(self.roads)).query(np.c_[self.X.ravel(), self.Y.ravel()])[0].reshape(self.X.shape); ok = self.build & (A > 12) & (A < 30) & (self.R > 34)
        for P in self.roads: ok &= np.hypot(self.X - P[0, 0], self.Y - P[0, 1]) > 30
        for x, y, r, _ in self.solids: ok &= np.hypot(self.X - x, self.Y - y) > r + 8
        P = np.c_[self.X[ok], self.Y[ok]][::7]; P = P[np.argsort(np.hypot(*P.T))]; got = np.empty((0, 2))
        for p in P:
            if not len(got) or np.hypot(*(got - p).T).min() >= 24: got = np.vstack([got, p])
        return len(got)

    def drives(self, n=1000):
        """The coast's test car: flat out from random open spots, never steering. What the README of each map lists."""
        text = open(os.path.join(ROOT, 'art/map-coast/source/roam.py'), encoding='utf8').read().replace('9.81', '%.4f' % self.gravity).replace('4.905', '%.4f' % (self.gravity / 2)).replace('cache=True', '')
        car = types.ModuleType('car'); exec(compile(text, 'roam', 'exec'), car.__dict__); T, I = [], []
        for k, (x, y, r, h) in enumerate([(0, 0, 8, 20)] + self.solids):
            i, j = self.cell([(x, y)]); z = self.Z[j[0], i[0]] - 3; a = np.linspace(0, 2 * pi, 13); p = np.c_[x + r * np.cos(a), y + r * np.sin(a)]
            for q in range(12):
                A, B = (*p[q], z), (*p[q + 1], z); C, D = (*p[q + 1], z + h + 3), (*p[q], z + h + 3); T += [(A, B, C), (A, C, D), (D, C, (x, y, z + h + 3))]; I += [k] * 3
        path = os.path.join('/tmp', 'layout-%s.npz' % type(self).__name__)
        np.savez(path, tri=np.array(T, 'f4'), id=np.array(I, 'i4'), names=np.array(['Tank'] + ['Piece'] * len(self.solids)), gx=self.gx, gy=self.gy, H=self.Z, water=max(self.water, -49.) + .02)
        w = car.load(path); os.remove(path); g = np.random.default_rng(5); P = np.c_[g.uniform(-250, 250, n * 6), g.uniform(-230, 230, n * 6), g.uniform(0, 2 * pi, n * 6)]
        i, j = self.cell(P[:, :2]); P = P[(self.slope()[j, i] < 20) & ~self.off[j, i] & ~self.wall[j, i] & (self.Z[j, i] > self.water + .1)]; P = P[car.clear(*car.args(w), P)][:n]; o = {}
        for v in (16.7, 21.):
            r = car.batch(*car.args(w), P, v, 25, w['soft'], w['water']); km = r[:, 1].sum() / 1000
            o['drives at %.0f km/h' % (v * 3.6)] = '%.0f%% stopped, a jump every %.0f m, %.0f%% of the time in the air, %.0f%% end in water, longest jump %.0f m' % (100 * (r[:, 0] == 2).mean(), 1000 * km / max(1, r[:, 9].sum()), 100 * r[:, 2].sum() / (r[:, 1].sum() / v), 100 * (r[:, 0] == 1).mean(), r[:, 7].max())
        return o


class Ship(Map):
    """UNSINKABLE 7. The bow points east."""
    title = 'UNSINKABLE 7'; half = (350, 230); water = 0.; from_m = 60
    ways = [[(-198, 200), (-198, 150), (-184, 112), (-128, 96), (-84, 104), (-40, 74), (-14, 26), (-6, 13)], [(203, -197), (201, -146), (190, -104), (146, -92), (96, -104), (52, -72), (30, -26), (12, -7)],
            [(-190, -202), (-190, -150), (-194, -112), (-160, -84), (-150, -30), (-104, -12), (-52, -18), (-14, -4)], [(207, 194), (205, 144), (188, 100), (140, 92), (92, 100), (56, 66), (34, 24), (12, 8)]]

    def ground(self):
        X, Y = self.X, self.Y; x = np.clip((X - 150) / 162, 0, 1); s = np.clip((-262 - X) / 44, 0, 1)
        hw = 150 * np.sqrt(np.clip(1 - x ** 2.6, 0, 1)) * np.sqrt(np.clip(1 - s ** 3, 0, 1)); hull = (np.abs(Y) < hw) & (X > -306) & (X < 312); self.hull = hull
        self.Z = 12 + 0 * X; self.waves(4.2, 46, 0, .35)
        self.level(box(X, Y, -270, 0, 40, 170), 17, 24)
        for w, l, z in ((74, 74, 17), (44, 44, 21.5), (14, 14, 26)): self.level(box(X, Y, 126, 0, w, l), z, 13)            # the wedding cake
        self.bump(oval(X, Y, -92, 58, 34, 17), -.8, 9); self.bump(oval(X, Y, -92, -62, 32, 17), -4.6, 15)                    # the pool, and the closed pool
        self.bump(np.hypot(X - 246, Y) - 9, 4, 17)                                                                          # helipad
        self.kickers([(-40, 128), (0, 128), (40, 128), (80, 130), (-60, -128), (-20, -128), (20, -128), (60, -130), (56, 6), (-58, 28), (4, -58), (10, 62), (-232, 60), (-232, -60), (196, 40), (196, -42)])
        for x, y in ((-198, 149), (201, -144), (-190, -149), (205, 144)):       # the deck is level where a gangway lands
            i, j = self.cell([(x, y)]); self.level(oval(X, Y, x, y, 14, 12), self.Z[j[0], i[0]], 18)
        self.Z = np.where(hull, self.Z, -8.)
        for fx, fy, tx, ty in ((-198, 206, -198, 149), (203, -203, 201, -144), (-190, -208, -190, -149), (207, 200, 205, 144)):      # gangways
            L = hypot(tx - fx, ty - fy); u = ((X - fx) * (tx - fx) + (Y - fy) * (ty - fy)) / L; v = np.abs(-(X - fx) * (ty - fy) + (Y - fy) * (tx - fx)) / L
            i, j = self.cell([(tx, ty)]); top = self.Z[j[0], i[0]]; on = (v < 9) & (u > -8) & (u < L + 3) & ~hull; self.Z = np.where(on, .4 + (top - .4) * soft((u - 6) / (L - 6)), self.Z); hull = hull | on
        self.deck = hull; self.off = ~hull; self.wall = nd.binary_dilation(~hull, iterations=6)
        self.solids = [(-176, 24, 13, 60)]
        return self.Z


class Corn(Map):
    title = 'CROP CIRCLE COUNTY'
    ways = [[(-262, 40), (-226, 58), (-186, 40), (-150, 66), (-102, 58), (-62, 30), (-13, 5)], [(212, -150), (176, -126), (166, -86), (124, -62), (100, -20), (52, -18), (13, -4)],
            [(-96, 236), (-70, 198), (-88, 156), (-54, 122), (-60, 84), (-22, 58), (-5, 13)], [(196, 176), (158, 160), (140, 118), (98, 110), (84, 66), (40, 44), (9, 11)]]
    def corn(self, X, Y, tracks=True):
        """Corn stands everywhere except around the tank, on the roads, in the ditch and in the farmyard."""
        P = np.c_[X.ravel(), Y.ravel()]; far = lambda line: cKDTree(line).query(P)[0].reshape(X.shape); k = (np.hypot(X, Y) > 62) & (oval(X, Y, 0, 0, 312, 262) < 0) & (far(self.ditch) > 17)
        for r in self.roads if tracks else []: k &= far(r) > 8
        for x, y, w, l, t in ((40, 136, 150, 74, 12), (-150, 0, 44, 60, 80), (-196, -84, 40, 40, 0), (108, -108, 44, 44, 0)): k &= box(X, Y, x, y, w, l, t) > 0
        return k

    def ground(self):
        X, Y = self.X, self.Y
        self.Z = 9 + 4.6 * np.sin(X / 27.5 + .8 * np.sin(Y / 60)) * np.cos(Y / 34) + 3 * np.sin((X + 1.6 * Y) / 41); self.waves(4.7, 47, 70, .4)
        self.level(np.hypot(X, Y) - 20, 11, 46)
        path = curve([(-340, -30), (-250, -70), (-170, -30), (-90, -70), (0, -96), (90, -118), (180, -60), (250, -90), (340, -40)]); d = cKDTree(path).query(np.c_[X.ravel(), Y.ravel()])[0].reshape(X.shape); self.ditch = path
        self.bump(d - 5, -3.2, 14)                                                                                          # the dry irrigation ditch
        for x, y, t in ((36, 118, 12), (62, 132, 12), (88, 146, 12), (-20, 150, 12)): self.bump(box(X, Y, x, y, 1, 34, t), 4.6, 12)      # greenhouses
        for x, y, t in ((-150, 0, 80), (60, -72, 20), (-40, -150, 65)): self.bump(box(X, Y, x, y, .5, 30, t), 6., 17)                     # sunken barns
        self.kickers([(-54, -36), (50, 14), (-36, 40), (24, -52), (-110, 110), (120, 20), (-200, 110), (220, 60), (-210, -120), (150, -180), (-110, -210), (30, 230)])
        self.edge(300, 255); self.solids = [(108, -108, 2.5, 32), (-196, -84, 6, 26), (-322, 64, 16, 24)]
        return self.Z

    def edge(self, a, b): self.bump(-oval(self.X, self.Y, 0, 0, a, b), 6, 40)                                                 # a last bank, so the end of the map throws you back


class Airport(Map):
    title = 'LOST LUGGAGE INTERNATIONAL'
    ways = [[(-236, 128), (-196, 124), (-164, 92), (-164, 50), (-116, 30), (-60, 34), (-13, 6)], [(238, 104), (196, 112), (150, 92), (138, 48), (94, 36), (52, 14), (13, 3)],
            [(-206, -186), (-176, -154), (-168, -98), (-120, -62), (-76, -66), (-36, -34), (-10, -10)], [(150, -222), (134, -176), (150, -120), (112, -74), (66, -70), (36, -34), (10, -10)]]
    belts = [(0, .30, .56), (0, .70, .93), (1, .28, .54), (1, .68, .92), (2, .38, .62), (3, .42, .66)]                       # road, from, to

    def ground(self):
        X, Y = self.X, self.Y
        self.Z = 8 + 3.4 * np.sin(X / 26 + .7 * np.sin(Y / 50)) * np.cos(Y / 31) + 2.4 * np.sin((X - 1.4 * Y) / 44); self.waves(5., 47, 20, .4)
        self.level(np.hypot(X, Y) - 18, 10, 44)
        self.level(np.abs(Y + 132) - 22, 6, 26)                                                                              # the runway, over its six hills
        for x in range(-270, 300, 90): self.Z += 4 * soft(1 - np.abs(X - x) / 23) * soft(1 - (np.abs(Y + 132) - 20) / 20)
        for x, y, w, l, t in ((-90, 150, 26, 104, 24), (0, 168, 26, 112, 0), (90, 150, 26, 104, -24)): self.level(box(X, Y, x, y, w, l, t), 15.5 + 1.1 * np.sin(Y / 7), 24)   # three piers
        for x, y, t in ((-60, -178, 70), (24, -186, 100), (96, -40, 60), (-206, 10, 20)): self.bump(box(X, Y, x, y, 1, 34, t), 3.8, 10)  # parked planes
        self.kickers([(-52, -14), (46, -40), (-24, 52), (38, 50), (-100, -30), (190, 30), (-250, 60), (250, -20), (-120, -210), (220, -200), (-200, 200), (200, 190)])
        self.bump(-oval(X, Y, 0, 0, 305, 255), 6, 40); self.solids = [(52, 96, 5, 42), (-262, -132, 7, 12)]
        return self.Z


class Ski(Map):
    title = 'OFF-PISTE'
    ways = [[(-216, 150), (-170, 136), (-150, 90), (-104, 86), (-86, 40), (-44, 34), (-11, 9)], [(214, 148), (188, 104), (140, 104), (120, 58), (76, 60), (46, 24), (13, 5)],
            [(-190, -168), (-168, -120), (-120, -122), (-96, -78), (-52, -76), (-34, -32), (-9, -10)], [(200, -160), (156, -142), (150, -96), (104, -92), (84, -46), (44, -40), (11, -8)]]
    slabs = [(-196, 62, 80), (0, 190, 0), (218, 64, -74), (-60, -196, 170), (92, -192, 200), (112, 176, -32)]                 # middle, and which way is up
    lifts = [((-250, -40), (250, 10)), ((-70, 240), (60, -236))]

    def ground(self):
        X, Y = self.X, self.Y; r = np.hypot(X, Y * 1.14); a = np.arctan2(Y, X)
        self.Z = 46 * (np.clip(r - 78, 0, None) / 235) ** 1.25 + 4. * (1 - np.abs(np.sin(pi * (r / 47 + .3 * np.sin(3 * a))))) * soft((r - 40) / 60) + 1.6 * np.sin(X / 23 + 1) * np.cos(Y / 25)
        self.level(np.hypot(X, Y) - 20, 8, 42); self.level(oval(X, Y, -92, -22, 34, 24), .5, 20)                              # the tank's hill, and the rink
        for x, y in ((104, -8), (130, 4), (156, -6), (118, -32), (144, -28), (170, -34), (186, 0), (130, -58), (196, -62), (182, 26)): self.bump(np.hypot(X - x, Y - y), 3.7, 12.)   # igloos
        self.kickers([(-50, 66), (56, -4), (0, 60), (-50, -36), (10, -64), (30, 100), (-140, 30), (-20, 150), (-130, -80), (60, 150), (30, -140)])
        self.bump(np.hypot(X - 150, Y - 205) - 6, 9, 28); self.Z += .0075 * np.clip(r - 292, 0, 28) ** 2 + .42 * np.clip(r - 320, 0, None)     # ski jump, and the rim that sends you back
        self.off = r > 318; self.solids = [(-24, 236, 14, 40)]
        return self.Z


class Moon(Map):
    title = 'MOON BEACH'; gravity = 9.81 * .4
    ways = [[(-248, 84), (-206, 58), (-190, 10), (-138, 14), (-96, 6), (-52, 18), (-13, 6)], [(246, 78), (208, 48), (186, 4), (134, 14), (92, -4), (48, 12), (13, 3)],
            [(-96, -236), (-104, -204), (-70, -196), (-52, -126), (-66, -84), (-26, -52), (-6, -12)], [(28, 252), (46, 206), (4, 170), (18, 122), (-10, 86), (12, 46), (3, 13)]]
    craters = [(-108, 100, 44, 9.5), (108, 100, 44, 9.5), (-190, -76, 30, 7), (196, -84, 34, 8), (-230, 168, 26, 6), (222, 176, 28, 6.5), (74, -66, 18, 5), (-116, -60, 20, 5), (100, 208, 24, 6), (-92, 210, 26, 6), (150, -210, 24, 5.5), (62, 44, 13, 3.4), (-60, 52, 13, 3.4), (-262, 0, 20, 5), (268, 6, 20, 5)]

    def ground(self):
        X, Y = self.X, self.Y; r = np.hypot(X, Y * 1.12)
        self.Z = 14 + 2.2 * np.sin(X / 25 + .8 * np.sin(Y / 40)) * np.cos(Y / 27); self.waves(2.6, 60, 45, .4)
        self.level(np.hypot(X, Y) - 24, 23, 56)                                                                              # his nose, with the tank on its tip
        t = np.clip(np.arctan2(Y - 40, X), radians(-146), radians(-34)); d = np.hypot(X - 196 * np.cos(t), Y - 40 - 196 * np.sin(t)); self.bump(d - 12, -8, 25)   # the grin
        for x, y, R, h in self.craters:
            d = np.hypot(X - x, Y - y); self.bump(d - .25 * R, -h, .8 * R); self.bump(np.abs(d - 1.12 * R), .2 * h, .45 * R)
        self.kickers([(-40, -30), (44, -32), (-160, 60), (160, 60), (-20, -100), (30, 100), (-210, -160), (230, -160)], 2., 13.)
        self.Z -= .0045 * np.clip(r - 262, 0, 60) ** 2; self.off = r > 326; self.solids = [(156, -20, 5, 35)]
        return self.Z


ALL = dict(Ship=Ship, Corn=Corn, Airport=Airport, Ski=Ski, Moon=Moon)

def one(name):
    import draw
    m = ALL[name](); o = m.check(); draw.plan(m, name)
    return '\n'.join([m.title] + ['  %s: %s' % q for q in o.items()])


if __name__ == '__main__':
    from multiprocessing import get_context
    names = [a for a in sys.argv[1:] if a in ALL] or list(ALL)
    with get_context('spawn').Pool(min(4, os.cpu_count())) as pool:
        for text in pool.imap(one, names): print(text + '\n')
