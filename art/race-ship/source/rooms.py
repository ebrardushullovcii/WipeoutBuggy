"""The inside of the ship: one floor that runs under the road and both shortcuts and curves up at its edges, the walls behind it, and the
height of the roof. Two layers, because the car deck passes below the front of the upper decks.
build.py turns this into Blender pieces. python source/rooms.py prints the sizes."""
from route import *
from scipy.spatial import cKDTree

SPLIT = sum(SLIDE) / 2                                                    # the upper decks end halfway down the slide
LAYERS = [(-60., SPLIT + 3, (0, 1)), (SPLIT - 3, J[3], ())]                # first and last station, shortcuts
WALL = BERM + .6                                                          # the walls stand this far outside the flat part
UNDER = .18                                                               # the floor lies this far below the planks you drive on


class Layer:
    def __init__(self, first, last, own):
        self.first, self.last, self.own = first, last, own
        self.S = np.arange(first, last + .1, .5); x, y, self.t = line(self.S); self.xy = np.c_[x, y]; self.tree = cKDTree(self.xy)

    def lanes(self, x, y):
        """For any points: station, side, how far outside the road, and the same for each shortcut."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i = self.tree.query(np.stack([x, y], -1), workers=4)[1]; t = self.t[i]
        dx, dy = x - self.xy[i, 0], y - self.xy[i, 1]; s = np.clip(self.S[i] + dx * np.cos(t) + dy * np.sin(t), self.first, self.last); u = dx * np.sin(t) - dy * np.cos(t)
        road = np.abs(u) - shoulder(s); past = np.abs(dx * np.cos(t) + dy * np.sin(t)) - .6; road = np.where(past > 0, np.maximum(road, past) if self.first < 0 else 1e3, road); road = np.where((past > 0) & (s > 0), 1e3, road); cut = []      # a layer only curves up behind the start
        for k in self.own:
            x0, y0, t0 = line(cuts[k][0]); d = cutlen(k); l = (x - x0) * cos(t0) + (y - y0) * sin(t0); v = (x - x0) * sin(t0) - (y - y0) * cos(t0); m = np.clip(l, 0, d)
            cut.append((m, v, np.where((l > 0) & (l < d), np.abs(v) - shortcut_width(k, m) - 1., 1e3)))
        return s, u, road, cut

    def height(self, x, y):
        """Height of the floor and how far outside every lane a point is."""
        s, u, e, cut = self.lanes(x, y); w = shoulder(s) + 2; v = np.clip(u, -w, w); z = surface(s, v)
        for i, (p, *_) in enumerate(jumps): z = np.where((s >= p - KICK) & (s <= p), ramp_z(i, s, v), z)
        far = e; low = UNDER * ease(2.2, 1., e)
        for k, (l, v, c) in zip(self.own, cut):
            top = deck(k, l); dip = top - .14 + .22 * np.maximum(np.abs(v) - shortcut_width(k, l) - .6, 0); on = c < 900; z = np.where(on & (np.abs(u) >= 8), np.minimum(z, dip), z)      # the game's export lets the road dip under a shortcut in the same way
            a, b = np.maximum(e, 0) + .01, np.maximum(c, 0) + .01; both = (z * b + top * a) / (a + b); both = np.where(c < 1.2, np.minimum(both, top), both); z = np.where(on, both, z); far = np.minimum(far, c); low = np.maximum(low, np.where(on, .03 + (UNDER - .03) * ease(-1.4, -2.4, c), 0) * ease(2.2, 1., c))      # between the two lanes it blends from one to the other
        return z + berm(far) - low, far, s

    def grid(self, step=1.):
        """Corner points of the floor and its squares. Nothing over the gaps."""
        reach = shoulder(self.S) + WALL + 3; x0, y0 = np.floor((self.xy - reach[:, None]).min(0)); x1, y1 = np.ceil((self.xy + reach[:, None]).max(0)); X, Y = np.meshgrid(np.arange(x0, x1 + .1, step), np.arange(y0, y1 + .1, step))
        z = np.zeros(X.shape); e = np.full(X.shape, 99.); s = np.zeros(X.shape); near = self.tree.query(np.stack([X, Y], -1), workers=4)[0] < 84
        z[near], e[near], s[near] = self.height(X[near], Y[near])
        inside = np.zeros(X.shape, bool)
        for k in self.own:                                                # the island between a shortcut and the road
            a, b = cuts[k]; x, y, t = line(a); d = cutlen(k); l = (X - x) * cos(t) + (Y - y) * sin(t); v = (X - x) * sin(t) - (Y - y) * cos(t); q = np.arange(a, b, 1.); rx, ry, _ = line(q); rl = (rx - x) * cos(t) + (ry - y) * sin(t); rv = (rx - x) * sin(t) - (ry - y) * cos(t)
            inside |= (l > 0) & (l < d) & (v > 0) & (v < np.interp(l, rl, rv))
        ok = (e < WALL + 1.3) | inside
        for p, _, _, _, gap in jumps: ok &= ~((s > p + .05) & (s < p + gap - .05) & (e < 60))
        cell = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; return X, Y, z, cell

    def walls(self):
        """Lines the walls stand on: lists of (x, y, floor, top, station). They leave out whatever lies inside another lane."""
        out = []
        def run(points, stations, own):
            x, y = points; e = self.lanes(x, y); far = e[2]
            for c in e[3]: far = np.minimum(far, c[2])
            z = self.height(x, y)[0]; row = []
            for i in range(len(x)):
                gap = any(p + .3 < stations[i] < p + g - .3 for p, _, _, _, g in jumps) if own < 0 else False
                if far[i] > WALL - .12 and not gap: row.append((float(x[i]), float(y[i]), float(z[i]), float(wall_top(stations[i])), float(stations[i])))
                elif row: out.append(row); row = []
            if row: out.append(row)
        a = np.unique(np.r_[np.arange(self.first, self.last, 2.), self.last, [v for p, _, _, _, g in jumps for v in (p, p + g) if self.first < v < self.last]]); x, y, t = line(a)
        for side in (-1, 1): w = side * (shoulder(a) + WALL); run((x + np.sin(t) * w, y - np.cos(t) * w), a, -1)
        for k in self.own:
            d = cutlen(k); l = np.linspace(0, d, 100)
            for side in (-1, 1): x, y, _ = short(k, l, side * (shortcut_width(k, l) + 1 + WALL)); run((x, y), cuts[k][0] + (cuts[k][1] - cuts[k][0]) * l / d, k)
        return [r for r in out if len(r) > 1]


def wall_top(a):
    """Under the open sky a low bulwark, inside the ship a wall that ends 4 m below the roof, so daylight comes in."""
    inside = float(ease(INSIDE[0] - 1, INSIDE[0], a) * ease(SLIDE[1] + 26, SLIDE[1] + 27, a) + ease(INSIDE[0] - 1, INSIDE[0], a) * ease(SLIDE[0] - 1, SLIDE[0] - 2, a)); low = float(grade(a)) + 5.4
    return max(low, inside * (float(ceiling(a)) - 4.) + (1 - inside) * low)


layers = [Layer(*q) for q in LAYERS]
if __name__ == '__main__':
    for q in layers:
        X, Y, z, cell = q.grid(); gy, gx = np.gradient(z); steep = np.hypot(gx, gy)[:-1, :-1]; w = q.walls()
        print('floor', X.shape, 'squares', int(cell.sum()), 'heights', round(float(z[:-1, :-1][cell].min()), 1), round(float(z[:-1, :-1][cell].max()), 1), '| steepest %.0f degrees, 99.9%% under %.0f' % (degrees(atan(steep[cell].max())), degrees(atan(np.percentile(steep[cell], 99.9)))), '| walls', len(w), 'parts', round(sum(hypot(b[0] - a[0], b[1] - a[1]) for r in w for a, b in zip(r, r[1:]))), 'm')
        j, i = np.unravel_index(np.where(cell, steep, 0).argmax(), cell.shape); print('  steepest at x %.0f y %.0f' % (X[j, i], Y[j, i]), 'station', round(float(q.lanes(X[j, i], Y[j, i])[0])))
