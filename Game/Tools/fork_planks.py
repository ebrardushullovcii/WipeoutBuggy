"""Where a shortcut leaves or joins the road, its floor lies on the road or just under it. This keeps it on the side it belongs to, so that neither cuts through the other.

  python fork_planks.py <ArtCache>/race_<Track> [--check]

export_race.py and stretch_race.py call it at the end. A shortcut that mostly lies on the road stays at least 3 cm above it, and one that mostly hides below the road
stays below it. Only heights of the shortcut's floor change, each as little as possible, and nothing outside the overlap does. --check only measures. Needs numpy.
"""
import json, os, re, struct, sys
import numpy as np

GAP = .03     # metres between the two
CELL = .2     # how closely they are compared
NEAR = 1.5    # further apart than this, one is a bridge over the other
FINE = 1.7    # metres between the corners of a floor that has to follow the road
TALL = 1.     # and so is everything around a spot that is this far apart
EASE = .03    # metres per cell
KINDS = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
LITTLE = .5   # square metres that may stay as they are


class Mesh:
    """A .glb's corners in the axes of Blender. They can get more corners and go back into the file."""
    def __init__(self, path):
        self.path = path; raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; self.doc = json.loads(raw[20:20 + n]); self.bin = raw[28 + n:]; self.parts = []; turn = lambda v: np.c_[v[:, 0], -v[:, 2], v[:, 1]]
        for m in self.doc['meshes']:
            for q in m['primitives']:
                v = {k: self.read(i).astype(float) for k, i in q['attributes'].items()}
                for k in ('POSITION', 'NORMAL'):
                    if k in v: v[k] = turn(v[k])
                self.parts.append([q, v, self.read(q['indices']).astype(np.int64).reshape(-1, 3)])
        self.join()

    def read(self, i):
        a = self.doc['accessors'][i]; v = self.doc['bufferViews'][a['bufferView']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; assert not v.get('byteStride')
        return np.frombuffer(self.bin, KINDS[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)

    def join(self):
        self.start = np.cumsum([0] + [len(v['POSITION']) for _, v, _ in self.parts]); self.p = np.concatenate([v['POSITION'] for _, v, _ in self.parts]); self.faces = np.concatenate([f + s for (_, _, f), s in zip(self.parts, self.start)])

    def split(self, spots, size):
        """Cuts long edges near some spots in half until none is longer than size. Both faces at an edge get the same cut, so no gap opens."""
        spots = np.unique(np.floor(spots / size).astype(np.int64), axis=0); near = set()
        for x in range(-3, 4):
            for y in range(-3, 4): near.update(map(tuple, (spots + (x, y)).tolist()))
        for _ in range(30):
            done = True
            for part in self.parts:
                _, v, f = part; p = v['POSITION']; e = np.sort(f[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); e, back = np.unique(e, axis=0, return_inverse=True); back = back.ravel(); mid = p[e].mean(1)
                size_ = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1).round(4); most = size_[back.reshape(-1, 3)]; long = np.zeros(len(e), bool); long[back[(most >= most.max(1)[:, None] - 1e-3).ravel()]] = True; long &= size_ > size   # only the longest edge of a face, or splinters would be left
                where = [np.floor((p[e[:, 0]] * (1 - t) + p[e[:, 1]] * t)[:, :2] / size).astype(np.int64).tolist() for t in (0, .25, .5, .75, 1)]
                cut = np.array([l and any(tuple(w[i]) in near for w in where) for i, l in enumerate(long)], bool)
                if not cut.any(): continue
                done = False; new = np.full(len(e), -1); new[cut] = len(p) + np.arange(cut.sum())
                for k in v: v[k] = np.concatenate([v[k], v[k][e[cut]].mean(1)])
                m = new[back].reshape(-1, 3); count = (m >= 0).sum(1); out = [f[count == 0]]
                for i in range(3):   # one cut edge, or two, starting at each corner
                    a, b, c = (np.roll(f, -i, 1)).T; x, y, z = (np.roll(m, -i, 1)).T
                    k = (count == 1) & (x >= 0); out += [np.c_[a, x, c][k], np.c_[x, b, c][k]]
                    k = (count == 2) & (z < 0); out += [np.c_[x, b, y][k], np.c_[a, x, y][k], np.c_[a, y, c][k]]
                k = count == 3; (a, b, c), (x, y, z) = f[k].T, m[k].T; part[2] = np.concatenate(out + [np.c_[a, x, z], np.c_[x, b, y], np.c_[z, y, c], np.c_[x, y, z]])
            if done: break
        self.join()

    def save(self):
        lists, views, data = [], [], b''; back = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]; assert not self.doc.get('images')
        def add(v, kind, type_, target, **more):
            nonlocal data
            if kind != 5126: v = np.round(v)
            v = np.ascontiguousarray(v.astype(KINDS[kind])); data += b'\0' * (-len(data) % 4); views.append(dict(buffer=0, byteOffset=len(data), byteLength=v.nbytes, target=target)); data += v.tobytes()
            lists.append(dict(bufferView=len(views) - 1, componentType=kind, count=len(v) if v.ndim > 1 else v.size, type=type_, **more)); return len(lists) - 1
        for (q, v, f), a, b in zip(self.parts, self.start, self.start[1:]):
            v['POSITION'] = self.p[a:b]; old = self.doc['accessors']; made = {}
            for k, i in q['attributes'].items():
                w = back(v[k]) if k in ('POSITION', 'NORMAL') else v[k]; w = w.astype('<f4') if old[i]['componentType'] == 5126 else w; more = dict(normalized=True) if old[i].get('normalized') else {}
                if k == 'POSITION': more.update(min=w.min(0).tolist(), max=w.max(0).tolist())
                made[k] = add(w, old[i]['componentType'], old[i]['type'], 34962, **more)
            q['attributes'] = made; q['indices'] = add(f.ravel(), 5125, 'SCALAR', 34963)
        data += b'\0' * (-len(data) % 4); self.doc.update(accessors=lists, bufferViews=views, buffers=[dict(byteLength=len(data))]); text = json.dumps(self.doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
        open(self.path, 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(text) + len(data)) + struct.pack('<I', len(text)) + b'JSON' + text + struct.pack('<I', len(data)) + b'BIN\0' + data)

    def samples(self, box):
        """Every spot of a fine grid on the floor inside a box: its cell, its face and how much each of the three corners counts there."""
        T = self.p[self.faces]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1)
        keep = np.flatnonzero((abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1)) & (abs(n[:, 2]) > 1e-9) & (hi >= box[0]).all(1) & (lo <= box[1]).all(1)); T = T[keep]
        lo = np.ceil(np.maximum(lo[keep], box[0]) / CELL).astype(np.int64); w = (np.floor(np.minimum(hi[keep], box[1]) / CELL).astype(np.int64) - lo + 1).clip(0); c = w.prod(1)
        i = np.repeat(np.arange(len(T)), c); o = np.arange(len(i)) - np.repeat(np.cumsum(c) - c, c); X, Y = lo[i, 0] + o % w[i, 0].clip(1), lo[i, 1] + o // w[i, 0].clip(1)
        A, B, C = T[i, 0], T[i, 1], T[i, 2]; x, y = X * CELL, Y * CELL; d = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1])
        u = ((B[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (y - C[:, 1])) / d; v = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (y - C[:, 1])) / d
        W = np.c_[u, v, 1 - u - v]; k = (W >= -1e-6).all(1); i = i[k]; W = W[k]
        return (X[k] + 500000) * 1000000 + Y[k] + 500000, self.faces[keep[i]], W, (W * T[i, :, 2]).sum(1)


def bridge(cell, tall, wrong):
    """Of the spots on the wrong side, those in one piece with a tall one."""
    if not tall.any(): return tall
    x, y = cell // 1000000, cell % 1000000; x, y = x - x.min() + 1, y - y.min() + 1; grid, go = np.zeros((2, x.max() + 2, y.max() + 2), bool); grid[x[tall], y[tall]] = True; go[x[wrong], y[wrong]] = True
    while True:
        new = grid.copy(); new[1:] |= grid[:-1]; new[:-1] |= grid[1:]; new[:, 1:] |= new[:, :-1].copy(); new[:, :-1] |= new[:, 1:].copy(); new &= go | grid
        if (new == grid).all(): return grid[x, y] & wrong
        grid = new


def up(p, faces):
    n = np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]]); return n / np.linalg.norm(n, axis=1).clip(1e-12)[:, None]


def compare(m, roads):
    """Every spot where a floor and a road are close: its corners, how much each counts, metres between the two, its cell. And on which side the floor belongs."""
    rows = []
    for r in roads:
        box = np.maximum(m.p.min(0), r.p.min(0))[:2], np.minimum(m.p.max(0), r.p.max(0))[:2]
        if (box[0] > box[1]).any(): continue
        kr, _, _, zr = r.samples(box); km, f, W, zm = m.samples(box); o = np.argsort(kr, kind='stable'); kr, zr = kr[o], zr[o]; a, b = np.searchsorted(kr, km), np.searchsorted(kr, km, 'right')
        for j in range(int((b - a).max(initial=0))):
            k = np.flatnonzero(a + j < b); g = zm[k] - zr[a[k] + j]; k, g = k[abs(g) < NEAR], g[abs(g) < NEAR]; rows.append((f[k], W[k], g, km[k]))
    if not sum(len(r[2]) for r in rows): return None
    f, W, g, cell = [np.concatenate(v) for v in zip(*rows)]; side = np.sign(np.median(g)) or 1.; k = ~bridge(cell, g * side < -TALL, g * side < 0); return f[k], W[k], g[k] * side, cell[k], side


def main(folder, check=False):
    L = json.load(open(os.path.join(folder, 'layout.json'), encoding='utf-8')); files = [p['mesh'] for p in L['places'] if p['role'] == 'road' and os.path.isfile(os.path.join(folder, p['mesh'] + '.glb'))]
    roads = [Mesh(os.path.join(folder, f + '.glb')) for f in files if not re.search('boardwalk|deck|Kick|Runout', f)]; left = 0
    for name in [f for f in files if 'boardwalk' in f]:
        m = Mesh(os.path.join(folder, name + '.glb')); found = compare(m, roads)
        if not found: continue
        _, _, g, cell, side = found; wrong = (g < -.005).sum() * CELL ** 2; text = f'{name}: {"on" if side > 0 else "under"} the road, {wrong:.1f} of {len(g) * CELL ** 2:.0f} m2 on the wrong side, up to {max(-g.min(), 0):.2f} m'
        if check or wrong < LITTLE: print(text); left += check and wrong > LITTLE; continue
        k = g < GAP; m.split(np.c_[cell[k] // 1000000 - 500000, cell[k] % 1000000 - 500000] * CELL, FINE); f, W, g, cell, _ = compare(m, roads); need = GAP - g
        _, same = np.unique(m.p.round(3), axis=0, return_inverse=True); same = same.ravel(); dz = np.zeros(same.max() + 1); c = same[f]
        # Every corner goes as far as the spots around it need. Spots between corners that still aren't clear then move their three corners by their share.
        x, y = cell // 1000000, cell % 1000000; at = np.array([x.min(), y.min()]) - 20; field = np.full((x.max() - at[0] + 22, y.max() - at[1] + 22), -1.); np.maximum.at(field, (x - at[0], y - at[1]), need.clip(0)); free = field < 0
        for _ in range(20):   # past the road's edge it goes back gently instead of with a step
            far = field.copy(); far[1:] = np.maximum(far[1:], field[:-1] - EASE); far[:-1] = np.maximum(far[:-1], field[1:] - EASE); far[:, 1:] = np.maximum(far[:, 1:], field[:, :-1] - EASE); far[:, :-1] = np.maximum(far[:, :-1], field[:, 1:] - EASE); field = np.where(free, far, field)
        q = m.p[:, :2] / CELL + 500000 - at; i = np.floor(q).astype(np.int64); k = ((i >= 0) & (i < np.array(field.shape) - 1)).all(1); i, t = i[k], (q - i)[k]; much, all_ = np.zeros(len(i)), np.zeros(len(i))
        for a in (0, 1):
            for b in (0, 1): v = field[i[:, 0] + a, i[:, 1] + b]; w = abs(1 - a - t[:, 0]) * abs(1 - b - t[:, 1]) * (v >= 0); much += w * v; all_ += w
        np.maximum.at(dz, same[k], much / all_.clip(1e-9))
        for _ in range(4000):
            miss = need - (dz[c] * W).sum(1); k = np.flatnonzero(miss > 1e-3)
            if not len(k): break
            push = np.zeros_like(dz); np.maximum.at(push, c[k].ravel(), ((miss[k] / (W[k] ** 2).sum(1))[:, None] * W[k]).ravel()); dz += push * .6
        was = up(m.p, m.faces); m.p[:, 2] += side * dz[same]; now = up(m.p, m.faces); turn = np.zeros_like(m.p); count = np.zeros(len(m.p))
        for i in range(3): np.add.at(turn, m.faces[:, i], now - was); np.add.at(count, m.faces[:, i], 1)
        for (_, v, _), a, b in zip(m.parts, m.start, m.start[1:]):
            if 'NORMAL' in v: n = v['NORMAL'] + (turn / count.clip(1)[:, None])[a:b]; v['NORMAL'] = n / np.linalg.norm(n, axis=1).clip(1e-9)[:, None]
        m.save(); rest = (need - (dz[c] * W).sum(1)).max(); print(f'{text}. Moved {int((dz > 1e-4).sum())} corners by up to {dz.max():.2f} m, {"all clear" if rest < .01 else f"still {rest:.2f} m short"}'); left += rest > .01
    return left


if __name__ == '__main__': sys.exit(1 if main(sys.argv[1], '--check' in sys.argv) else 0)
