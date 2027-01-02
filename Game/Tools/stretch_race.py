"""Makes a race track longer without changing its art: python Game/Tools/stretch_race.py <race_Track folder> <new folder> <metres> [--route art/race-coast/source/route.py]

Works on what export_race.py wrote (layout.json and .glb files), so it needs no Blender, only numpy and scipy. Import the new folder like any other.

Everything moves apart along the road and nothing across it: the road keeps its width and its banks, and what stands beside it keeps its size and its distance.
How much depends on the place:
  - a jump's landing by JUMP, because that's how much faster the cars got. Its ramp by less, or it would get too flat, and its gap hardly at all: somebody who was just rammed is slower
    than their car could be, and with a gap as much longer as the cars are faster, one in seven fell in
  - the start, the finish and the bridges that drop not at all, because their pieces have to fit together, and what the track's own file names
  - everything else as much as it takes to reach the length. One number inside each shortcut, so it stays a straight line
Bends keep their angle and get wider. Where the road crosses itself, both parts still meet. Far from the road the land grows evenly.
The small crests are taken out of the road and put back in at the length that throws a faster car up as before, and more of them where nothing else happens.
Rows of small things and plants beside the road get more of the same in between, so as much passes by as before.
"""
import argparse, csv, json, math, os, re, shutil, struct, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
import fork_planks

JUMP, RAMP, GAP = 1.64, 1.35, 1.
NEAR, FAR = 26., 72.   # metres from the middle of the road: up to the first everything keeps its place beside it, from the second on the land grows evenly
TALL = 100., 300.     # metres from the road from where on what is far away gets taller too, up to as much as the land grows. Else mountains shrink on the horizon
KERB = 1.35            # how much longer a kerb's blocks are
CREST = 17.            # half the length of a small crest, as in the tracks' route.py
soft = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def smooth(v, width):
    n = int(width * 3); k = np.exp(-.5 * (np.arange(-n, n + 1) / width) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, n, 'edge'), k, 'valid')


# ---------------------------------------------------------------- the plan along the road
class Line:
    """A middle line in samples of about a metre: where it was, where it goes, and how much it was stretched there."""
    def __init__(self, s, old, new, factor):
        self.s, self.p, self.to, self.factor = s, old, new, factor
        self.way = np.gradient(old, s, axis=0); self.way /= np.linalg.norm(self.way, axis=1)[:, None]
        self.bend = smooth(np.gradient(np.unwrap(np.arctan2(self.way[:, 1], self.way[:, 0])), s), 8)
        self.shift = new


class Plan:
    def __init__(self, layout, metres, crests=(), still_too=(), more=None, hop=None):
        self.more = more or {}; self.hop = hop   # what the track's own file adds, see spice() below
        r = layout['route']; pts = np.array(r['points']); step, first, self.length = r['step'], r['first'], r['length']
        at = first + step * np.arange(len(pts)); s = np.arange(first, at[-1], 1.)
        old = np.stack([np.interp(s, at, pts[:, i]) for i in (0, 1)], 1)
        way = np.gradient(old, axis=0); size = np.linalg.norm(way, axis=1); way = way / size[:, None]
        # ---- How much each metre gets
        still = np.zeros(len(s), bool); jump = np.zeros(len(s), bool)
        still |= (s < 45) | (s > self.length - 45)
        for b in r['bridges']: still |= abs(s - b) < 34
        for a, b in still_too: still |= (s > a) & (s < b)
        for j in r['jumps']: jump |= (s > j['lip'] - 32) & (s < j['lip'] + j['gap'] + 62)
        want = np.where(jump, JUMP, 1.)
        for j in r['jumps']: want[jump & (s > j['lip'] - 24) & (s < j['lip'] + 1)] = RAMP; want[jump & (s >= j['lip'] + 1) & (s < j['lip'] + j['gap'] + 1)] = GAP
        by = np.zeros(len(s), bool)
        for a, b, much in self.more.get('by', ()): here = (s > a) & (s < b) & ~still & ~jump; by |= here; want[here] = much
        free = ~still & ~jump & ~by
        inside = (s >= 0) & (s <= self.length); times = np.ones(len(s))   # how often each metre is driven
        self.find_laps(r, s, old)
        if self.lap:
            a, line, twin, again = self.lap_from, self.lap_from + self.lap, self.twin, self.again
            for v in (a - 22, line - 22, self.fork - self.lap + 22, self.fork + 22): still |= abs(s - v) < 24   # where roads run into each other they have to stay together
            np.logical_or.at(still, twin, still[again]); np.logical_or.at(jump, twin, jump[again]); np.logical_or.at(by, twin, by[again])
            for v in (still, jump, by, want): v[again] = v[twin]
            jump &= ~still; by &= ~still & ~jump; want = np.where(still, 1., want); free = ~still & ~jump & ~by; np.add.at(times, twin, 1.); times[again] = 0.
        loops = [(a, line)] if self.lap else self.crossings(s, old, r); self.loops = loops
        # The free metres get what's missing, and a bit more or less so that both parts of a crossing still meet.
        rows, goal = [inside * free * times], [metres - (want * inside * ~free * times).sum()]
        for a, b in loops:
            span = (s >= a) & (s < b)
            for i in (0, 1): rows.append(span * free * way[:, i]); goal.append(-(span * ~free * want * way[:, i]).sum())
        cuts = [(c['start'], c['end']) for c in r['cuts']]
        group = np.arange(len(s))
        for a, b in cuts:
            g = np.flatnonzero((s >= a) & (s <= b) & free); group[g] = g[0]   # one number for the whole shortcut
        _, group = np.unique(group, return_inverse=True); n = group.max() + 1
        A = np.stack([np.bincount(group, w, n) for w in rows]); weight = np.bincount(group, free * 1., n)
        base = np.full(n, goal[0] / max((inside * free * times).sum(), 1)); use = weight > 0
        W = np.where(use, 1. / np.maximum(weight, 1), 0)
        x = base + W * (A.T @ np.linalg.lstsq((A * W) @ A.T, np.array(goal) - A @ base, rcond=None)[0])
        f = np.where(free, x[group], want); f = np.where(s > self.length, 1., f)
        if self.lap: f[again] = f[twin]
        f0 = f.copy(); f = np.where(jump, smooth(f, 1.5), smooth(f, 5.))
        for a, b in cuts: f = np.where((s >= a) & (s <= b), f0, f)
        f *= np.where(inside & free, 1 + (metres - ((f * times)[inside] if self.lap else f[inside]).sum()) / max((f * inside * free * times).sum(), 1), 1)
        if self.lap: f[again] = np.interp(s[again] - self.lap, s, f)
        self.factor, self.s = f, s
        S = np.r_[0, np.cumsum((f[1:] + f[:-1]) / 2)]; self.S = S - np.interp(0, s, S)
        move = np.r_[[[0, 0]], np.cumsum((way * (f * size)[:, None])[1:] * .5 + (way * (f * size)[:, None])[:-1] * .5, 0)]
        new = move - move[np.argmin(abs(s))] + old[np.argmin(abs(s))]
        if self.lap: new = self.close_laps(s, new)
        self.new_length = self.at(self.length); self.even = self.new_length / self.length
        self.anchor = old[np.argmin(abs(s))]
        self.lines = [Line(s, old, new, f)]; self.lines[0].z = np.interp(s, at, pts[:, 2])
        for c in r['cuts']:
            p = np.array(c['points'])[:, :2]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.arange(0, l[-1], 1.); q = np.r_[q, l[-1]]
            o = np.stack([np.interp(q, l, p[:, i]) for i in (0, 1)], 1); a, b = (np.array([np.interp(v, s, new[:, i]) for i in (0, 1)]) for v in (c['start'], c['end']))
            a0, b0 = (np.array([np.interp(v, s, old[:, i]) for i in (0, 1)]) for v in (c['start'], c['end']))
            # A straight line keeps being one: along it by as much as its ends moved apart, and across it not at all.
            u = b0 - a0; far = u @ u; t = (o - a0) @ u / far; rest = o - a0 - t[:, None] * u
            self.lines.append(Line(q, o, a + t[:, None] * (b - a) + rest, np.full(len(q), np.linalg.norm(b - a) / math.sqrt(far)))); self.lines[-1].z = np.interp(q, l, np.array(c['points'])[:, 2])
        self.old_crests = [(float(a), float(h)) for a, h in crests]; self.new_crests = self.lay_crests(r)
        self.levels = np.concatenate([l.z[::4] for l in self.lines]); self.tree = cKDTree(np.concatenate([l.p for l in self.lines]))
        self.nodes = np.concatenate([l.p[::4] for l in self.lines]); self.moves = np.concatenate([l.to[::4] - self.big(l.p[::4]) for l in self.lines])

    # ---------------------------------------------------------------- laps: one long line that comes by the same places again
    def find_laps(self, r, s, p):
        """Which samples drive a road again (again), the sample of the first time (twin), and the station where the last lap leaves for the finish (fork)."""
        self.lap, self.lap_from, self.new_lap = r.get('lap', 0), r.get('lap_from', 0), 0.
        if not self.lap: return
        line = self.lap_from + self.lap; assert self.length < line + self.lap, 'only two laps for now'
        was = np.stack([np.interp(s - self.lap, s, p[:, i]) for i in (0, 1)], 1); same = np.hypot(*(p - was).T) < .1
        away = s[(s > line) & ~same]; self.fork = float(away[0]) - 1; self.again = np.flatnonzero((s >= line) & (s <= self.fork)); self.twin = np.round(s[self.again] - self.lap - s[0]).astype(int)
        # What a track's own file adds in the first lap is there in the second one, too
        self.more = dict(self.more)
        for k in ('crests', 'sides'): self.more[k] = [v for q in self.more.get(k, ()) for v in ([q, [q[0] + self.lap, *q[1:]]] if self.repeats(q[0]) else [q])]
        self.more['calm'] = [v for a, b in self.more.get('calm', ()) for v in ([[a, b], [a + self.lap, b + self.lap]] if self.repeats(a) else [[a, b]])]

    def repeats(self, s): return bool(self.lap) and self.lap_from <= s <= self.fork - self.lap
    def first_time(self, s): return np.where((s >= self.lap_from + self.lap) & (s <= self.fork), s - self.lap, s) if self.lap else s

    def close_laps(self, s, new):
        """The first lap ends exactly where it began, the second one lies exactly on it, and the way out goes on from there. Stations as well."""
        a, line, k = self.lap_from, self.lap_from + self.lap, self.again; at = lambda v: np.array([np.interp(v, s, new[:, i]) for i in (0, 1)])
        off = at(line) - at(a); self.off = float(np.hypot(*off)); new = new - off * np.clip((s - a) / self.lap, 0, 1)[:, None]
        out = s > self.fork; gone = new[k[-1]].copy(), self.S[k[-1]]
        self.new_lap = float(self.at(line) - self.at(a)); S = self.S.copy(); S[k] = np.interp(s[k] - self.lap, s, self.S) + self.new_lap
        new[k] = np.stack([np.interp(s[k] - self.lap, s, new[:, i]) for i in (0, 1)], 1)
        new[out] += new[k[-1]] - gone[0]; S[out] += S[k[-1]] - gone[1]; self.S = S; return new

    def big(self, p): return self.anchor + (p - self.anchor) * self.even
    def at(self, s): return np.interp(s, self.s, self.S)
    def back(self, S): return np.interp(S, self.S, self.s)

    @staticmethod
    def crossings(s, p, r):
        near = cKDTree(p).query_pairs(3., output_type='ndarray'); near = near[abs(s[near[:, 0]] - s[near[:, 1]]) > 60]; found = []
        for i, j in near[np.argsort(np.linalg.norm(p[near[:, 0]] - p[near[:, 1]], axis=1))]:
            if all(abs(s[i] - a) + abs(s[j] - b) > 60 for a, b in found): found.append((s[i], s[j]))
        return found

    def lay_crests(self, r):
        """The old ones where they were, and new ones in the long quiet stretches. Station on the new road, height."""
        if not self.old_crests: return []
        out = [(float(self.at(a)), h) for a, h in self.old_crests]
        busy = [(self.at(j['lip'] - 60), self.at(j['lip'] + j['gap'] + 90)) for j in r['jumps']] + [(self.at(b - 45), self.at(b + 45)) for b in r['bridges']]
        busy += [(self.at(v - 25), self.at(v + 25)) for c in r['cuts'] for v in (c['start'], c['end'])] + [(-100, self.at(50)), (self.at(self.length - 60), 1e9)]
        half = CREST * JUMP
        if self.lap: busy += [(self.at(v) - 75, self.at(v) + 75) for v in (self.lap_from, self.lap_from + self.lap, self.fork - self.lap, self.fork)]
        turn = lambda S: abs(np.interp(self.back(S), self.s, self.lines[0].bend / self.factor))
        for a, h in self.more.get('crests', ()):   # placed by hand: they take the place of what is there
            S = float(self.at(a)); out = [c for c in out if abs(c[0] - S) > 2 * half]; out.append((S, h))
        busy += [(self.at(a), self.at(b)) for a, b in self.more.get('calm', ())] + [(self.at(a) - 2 * half, self.at(a) + 2 * half) for a, *_ in self.more.get('sides', ())]
        for S in np.arange(60, self.new_length - 60, 5.):
            if any(a < S < b for a, b in busy) or min(abs(S - a) for a, _ in out) < 2 * half + 38: continue
            if self.lap and self.lap_from + self.lap <= self.back(S) <= self.fork: continue   # the second lap gets those of the first
            out.append((float(S), 1.9 if turn(S) < .002 else .9))
            if self.repeats(self.back(S)): out.append((out[-1][0] + self.new_lap, out[-1][1]))
        return sorted(out)

    def lift(self, s, S, right=0.):
        """How much higher the road is than before, at a station of the old road and its place on the new one."""
        bump = lambda x, all_, half: sum((h * np.clip(1 - abs(x - a) / half, 0, 1) ** 1.35 for a, h in all_), np.zeros(np.shape(x)))
        up = bump(S, self.new_crests, CREST * JUMP) - bump(s, self.old_crests, CREST)
        # Bumps on one half of the road, like the baggage sorter's flaps: station, height, 1 right or -1 left
        for a, h, side in self.more.get('sides', ()): up = up + h * np.clip(1 - abs(S - self.at(a)) / (CREST * JUMP), 0, 1) ** 1.35 * soft(-2.5, 4., side * right) * soft(17, 11.5, side * right)
        # Hops that the route makes by itself: higher by a share, because stretching makes them flat: [station, share], and in between in even steps
        if self.hop and self.more.get('hops'): up = up + (np.interp(s, *zip(*self.more['hops'])) - 1) * self.hop(np.asarray(s, float))
        return up

    def lift_cut(self, k, l):
        """The same on shortcut k, l old metres after its fork. Hops as [share of its length, height]."""
        c = self.lines[k + 1]; far = c.s[-1]; much = c.factor[0]
        return sum((h * np.clip(1 - abs(l - a * far) * much / (15. * JUMP), 0, 1) ** 1.35 for a, h in self.more.get('cut_hops', {}).get(str(k % (len(self.lines) // 2) if self.lap else k), ())), np.zeros(np.shape(l)))

    # ---------------------------------------------------------------- the land around it
    def taller(self, p):
        """How much taller something is than before, by its distance from any road."""
        return 1 + max(self.even - 1, 0) * soft(*TALL, self.tree.query(np.asarray(p, float)[..., :2])[0])

    def move(self, p, normals=None):
        p = np.asarray(p, float); out = p.copy(); n = None if normals is None else np.asarray(normals, float).copy()
        for a in range(0, len(p), 3000):
            q = p[a:a + 3000, :2]; m = len(q); up, down, share, high = np.zeros((m, 2)), np.zeros(m), np.zeros(m), np.zeros(m); squeeze, along = np.zeros(m), np.zeros((m, 2))
            for k, c in enumerate(self.lines):
                d2 = ((q[:, None] - c.p[None]) ** 2).sum(2); wide = np.pad(d2, ((0, 0), (1, 1)), constant_values=np.inf)
                r, j = np.nonzero((d2 <= wide[:, :-2]) & (d2 < wide[:, 2:]) & (d2 < (FAR + 3) ** 2))
                if not len(r): continue
                l, mid, h = wide[r, j], d2[r, j], wide[r, j + 2]; inner = np.isfinite(l) & np.isfinite(h)
                t = np.zeros(len(r)); t[inner] = np.clip(.5 * (l[inner] - h[inner]) / np.maximum(l[inner] - 2 * mid[inner] + h[inner], 1e-9), -.5, .5)
                j2 = np.clip(j + np.sign(t).astype(int), 0, len(c.p) - 1); w2 = abs(t)[:, None]
                mix = lambda v: v[j] * (1 - (w2 if v.ndim > 1 else w2[:, 0])) + v[j2] * (w2 if v.ndim > 1 else w2[:, 0])
                was, to = mix(c.p), mix(c.to); o = q[r] - was; d = np.linalg.norm(o, axis=1)
                side = c.way[j, 0] * o[:, 1] - c.way[j, 1] * o[:, 0]; inside = np.clip(c.bend[j] * np.sign(side), 0, None)  # inside a bend there's only room up to its middle
                far, near = np.minimum(FAR, .85 / np.maximum(inside, 1e-4)), np.minimum(NEAR, .5 / np.maximum(inside, 1e-4))
                f = 1 - soft(0, 1, (d - near) / (far - near)); w = 1 / np.maximum(d, .05) ** 4
                np.add.at(up, r, (w * f)[:, None] * (to + o)); np.add.at(down, r, w); np.add.at(share, r, w * f)
                np.add.at(squeeze, r, w * f * (1 - 1 / mix(c.factor))); np.add.at(along, r, (w * f)[:, None] * c.way[j])
                if k == 0:
                    st = mix(c.s); np.add.at(high, r, w * f * self.lift(st, self.at(st), -side))
                else: np.add.at(high, r, w * f * self.lift_cut(k - 1, mix(c.s)))
            total = np.maximum(down, 1e-30); f = np.where(down > 0, share / total, 0)
            w = 1 / (((q[:, None] - self.nodes[None]) ** 2).sum(2) + 4.) ** 2; even = self.big(q) + (w @ self.moves) / w.sum(1)[:, None]
            out[a:a + m, :2] = np.where(down[:, None] > 0, up / total[:, None], 0) + (1 - f)[:, None] * even;
            # Only what rises above the road: water and valleys stay at their height
            k = self.taller(q); out[a:a + m, 2] += np.where(down > 0, high / total, 0) + np.maximum(p[a:a + m, 2] - (w @ self.levels) / w.sum(1), 0) * (k - 1)
            if n is not None:
                g = n[a:a + m]; t = along / np.maximum(np.linalg.norm(along, axis=1), 1e-9)[:, None]; less = np.where(down > 0, squeeze / total, 0)
                g[:, :2] -= t * ((g[:, :2] * t).sum(1) * less)[:, None]; g[:, :2] *= ((1 - (1 - f) * (1 - 1 / self.even)) * k)[:, None]
                n[a:a + m] = g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
        return out if n is None else (out, n)

    def back_from(self, st, side, start):
        """The places on the old land that end up beside the new road at these old stations, as many metres from its middle as side says. Where another road is in the way, it's not found."""
        c = self.lines[0]; at = lambda v: np.stack([np.interp(st, c.s, v[:, i]) for i in (0, 1)], 1); way = at(c.way); goal = at(c.to) + np.stack([-way[:, 1], way[:, 0]], 1) * side[:, None]
        q = np.c_[np.asarray(start, float)[:, :2], np.zeros(len(st))]
        for _ in range(25): q[:, :2] += (goal - self.move(q)[:, :2]) / self.even
        if not hasattr(self, 'new_tree'): self.new_tree = cKDTree(np.concatenate([l.to for l in self.lines]))
        return q[:, :2], (np.hypot(*(goal - self.move(q)[:, :2]).T) < 1) & (self.new_tree.query(goal)[0] > abs(side) * .85)

    def beside(self, p):
        """Station and metres to the left of the main road."""
        c = self.lines[0]; d, j = cKDTree(c.p).query(np.asarray(p)[..., :2]); o = np.asarray(p)[..., :2] - c.p[j]
        return self.first_time(c.s[j] + (o * c.way[j]).sum(-1)), c.way[j][..., 0] * o[..., 1] - c.way[j][..., 1] * o[..., 0]


# ---------------------------------------------------------------- meshes
class Glb:
    def __init__(self, path):
        raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]
        self.doc = json.loads(raw[20:20 + n]); self.bin = bytearray(raw[28 + n:28 + n + struct.unpack('<I', raw[20 + n:24 + n])[0]])
        self.uses = [(q['attributes']['POSITION'], q['attributes'].get('NORMAL')) for m in self.doc['meshes'] for q in m['primitives']]

    def view(self, i):
        a = self.doc['accessors'][i]; v = self.doc['bufferViews'][a['bufferView']]
        assert a['componentType'] == 5126 and a['type'] == 'VEC3' and not v.get('byteStride')
        return np.frombuffer(self.bin, np.float32, a['count'] * 3, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3)

    def add(self, data, kind):
        """A new list of corners or faces at the end of the file. Gives back its number."""
        data = np.ascontiguousarray(data); self.bin = self.bin + b'\0' * (-len(self.bin) % 4); face = kind == 'SCALAR'
        self.doc['bufferViews'].append(dict(buffer=0, byteOffset=len(self.bin), byteLength=data.nbytes, target=34963 if face else 34962)); self.bin = self.bin + data.tobytes()
        a = dict(bufferView=len(self.doc['bufferViews']) - 1, componentType={'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[data.dtype.name], count=len(data.ravel()) if face else len(data), type=kind)
        if kind == 'VEC3' and data.dtype == np.float32: a['min'], a['max'] = data.min(0).tolist(), data.max(0).tolist()
        if not face and data.dtype != np.float32: a['normalized'] = True  # whole numbers stand for 0 to 1, or the game refuses the file
        self.doc['accessors'].append(a); return len(self.doc['accessors']) - 1

    def list(self, i):
        """Any list of numbers, as it is in the file."""
        a = self.doc['accessors'][i]; v = self.doc['bufferViews'][a['bufferView']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; assert not v.get('byteStride')
        out = np.frombuffer(self.bin, {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).copy(); return out.reshape(-1, n) if n > 1 else out

    def save(self, path):
        self.doc['buffers'][0]['byteLength'] = len(self.bin)
        text = json.dumps(self.doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); data = bytes(self.bin) + b'\0' * (-len(self.bin) % 4)
        open(path, 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(text) + len(data)) + struct.pack('<I', len(text)) + b'JSON' + text + struct.pack('<I', len(data)) + b'BIN\0' + data)


OURS = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # from a .glb's axes to Blender's


def stripes(plan, g, old):
    """The kerbs' blocks would get as long as the road. So they are cut anew: sharp blocks of the same two colors, KERB times as long as before, which passes a faster car in about the same rhythm."""
    every = plan.more.get('stripes', 0) * KERB / 2   # how long one block is
    for m in g.doc['meshes'] if every else ():
        for q in m['primitives']:
            at = q['attributes']
            if 'COLOR_0' not in at: continue
            names = list(at); raw = [g.list(at[n]) for n in names]; tri = g.list(q['indices']).reshape(-1, 3).astype(np.int64)
            col = raw[names.index('COLOR_0')]; c = col[:, :3] / (1. if col.dtype == np.float32 else np.iinfo(col.dtype).max)
            s, u = plan.beside(old[at['POSITION']]); edge = abs(u) - np.interp(s, plan.half[0], plan.half[1])
            dark = (c.max(1) < .12) | (c[:, 0] > .5) & (c[:, 1] < .32) & (c[:, 2] < .13); light = ((c.min(1) > .5) | (c[:, 0] > .85) & (c[:, 1] > .7) & (c[:, 2] > .4)) & (c[:, 0] > c[:, 2] + .015)   # cream, not the snow that lies on the road beside it
            band = ((edge > -1.35) & (edge < .45))[tri].all(1); D, W = tri[band & dark[tri].all(1)], tri[band & light[tri].all(1)]
            if not len(D) or not len(W): continue
            # Where two blocks share a corner, its color is somewhere between theirs
            a, z = np.median(c[D[:, 0]], 0), np.median(c[W[:, 0]], 0); on = np.clip((c - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); some = dark | light | (np.linalg.norm(c - a - on[:, None] * (z - a), axis=1) < .07)
            # Follow the edge as the road widens. Keep the two sides apart in the search, even at equal distances from the edge.
            out = np.sign(u) * (edge + 100)
            spot = lambda t: np.c_[s[t].mean(1), out[t].mean(1) * 40]   # 0.2 m across the road count like 8 m along it
            kerb = np.flatnonzero(band & some[tri].all(1)); trees = [cKDTree(spot(t)) for t in (W, D)]; found = [t.query(spot(tri[kerb])) for t in trees]
            both = (found[0][0] < 8) & (found[1][0] < 8); kerb = kerb[both]
            if not len(kerb): continue
            # Every corner of these faces for itself, with the block it lies in as a number that goes on evenly along the new road
            soup = [v[tri[kerb]].astype(float) for v in raw]; t = plan.at(s)[tri[kerb]] / every
            pick = np.stack([col[(W, D)[k][found[k][1][both], 0]] for k in (0, 1)], 1).astype(float)   # the light and the dark color next to each face
            for _ in range(24):
                low = np.floor(t.min(1) + 1e-6) + 1; cut = np.flatnonzero(t.max(1) > low + 1e-6)
                if not len(cut): break
                k = low[cut]; o = np.argsort(t[cut], 1); row = np.arange(len(cut))[:, None]; T = t[cut][row, o]; V = [v[cut][row, o] for v in soup]; flip = np.array([1, -1, -1, 1, 1, -1])[o[:, 0] * 2 + (o[:, 1] > o[:, 2])]
                f = lambda a, b_: ((k - T[:, a]) / np.where(abs(T[:, b_] - T[:, a]) < 1e-9, 1e-9, T[:, b_] - T[:, a])); mix = lambda v, a, b_: v[:, a] + (v[:, b_] - v[:, a]) * f(a, b_).reshape((-1,) + (1,) * (v.ndim - 2))
                early = T[:, 1] < k   # one corner beyond the cut, or two
                def parts(v):
                    far = mix(v, 0, 2); mid = np.where(early.reshape((-1,) + (1,) * (v.ndim - 2)), mix(v, 1, 2), mix(v, 0, 1)); e = early.reshape((-1,) + (1,) * (v.ndim - 1))
                    return [np.where(e, np.stack(x, 1), np.stack(y, 1)) for x, y in (((v[:, 0], v[:, 1], mid), (v[:, 0], mid, far)), ((v[:, 0], mid, far), (mid, v[:, 1], v[:, 2])), ((far, mid, v[:, 2]), (mid, v[:, 2], far)))]
                turn = lambda v: np.where((flip < 0).reshape((-1,) + (1,) * (v.ndim - 1)), v[:, [0, 2, 1]], v)
                keep = np.ones(len(t), bool); keep[cut] = False
                soup = [np.concatenate([v[keep]] + [turn(x) for x in parts(w)]) for v, w in zip(soup, V)]; t = np.concatenate([t[keep]] + [turn(x) for x in parts(T)]); pick = np.concatenate([pick[keep]] + [pick[cut]] * 3)
            block = np.floor(t.mean(1)).astype(int) % 2; n = names.index('COLOR_0'); soup[n] = np.repeat(pick[np.arange(len(t)), block][:, None], 3, 1)
            rest = np.ones(len(tri), bool); rest[kerb] = False; more = len(raw[0]) + np.arange(len(t) * 3).reshape(-1, 3)
            for i, (name, v, w) in enumerate(zip(names, raw, soup)):
                w = w.reshape(-1, v.shape[1]); w = w / np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None] if name == 'NORMAL' else w
                q['attributes'][name] = g.add(np.r_[v, w.astype('f4') if v.dtype == np.float32 else np.rint(w).astype(v.dtype)], f'VEC{v.shape[1]}')
            q['indices'] = g.add(np.r_[tri[rest], more].astype('u4').ravel(), 'SCALAR')


def soft_stripes(plan, g, old):
    """For a kerb that is painted on a coarse road and runs into the grass, as on Salt Rush: finer faces, and the same pattern goes on at the length that passes a faster car in the same rhythm."""
    every = plan.more.get('stripes', 0)
    for m in g.doc['meshes'] if every else ():
        for q in m['primitives']:
            at = q['attributes']
            if 'COLOR_0' not in at or not {'POSITION', 'NORMAL', 'COLOR_0'} >= set(at): continue
            pos, nor, col, tri = g.list(at['POSITION']), g.list(at['NORMAL']), g.list(at['COLOR_0']), g.list(q['indices']).reshape(-1, 3).astype(np.int64)
            s, u = plan.beside(old[at['POSITION']]); half = lambda x: np.interp(x, plan.half[0], plan.half[1]); edge = abs(u) - half(s)
            band = (edge > -1.6) & (edge < .8); was_s, was_u, was_col = s[band], u[band], col[band].astype(float)
            if not len(was_s): continue
            for _ in range(2):   # every face at the kerb becomes four, twice
                cut = (edge[tri] > -1.4).any(1) & (edge[tri] < .6).any(1) & (abs(edge[tri]) < 4).all(1); a = tri[cut]; pairs = np.sort(np.concatenate([a[:, [0, 1]], a[:, [1, 2]], a[:, [2, 0]]]), 1)
                if not len(a): break
                pairs, back = np.unique(pairs, axis=0, return_inverse=True); mid = lambda v: (v[pairs[:, 0]].astype(float) + v[pairs[:, 1]]) / 2; n = len(pos); i, j, k = (back.reshape(3, -1) + n)
                pos, nor, col = np.r_[pos, mid(pos).astype('f4')], np.r_[nor, mid(nor).astype('f4')], np.r_[col, np.rint(mid(col)).astype(col.dtype) if col.dtype != np.float32 else mid(col).astype('f4')]
                s, u, edge = (np.r_[v, mid(v)] for v in (s, u, edge)); tri = np.r_[tri[~cut], np.c_[a[:, 0], i, k], np.c_[i, a[:, 1], j], np.c_[k, j, a[:, 2]], np.c_[i, j, k]]
            nor /= np.maximum(np.linalg.norm(nor, axis=1), 1e-9)[:, None]
            here = (edge > -1.4) & (edge < .6); S = plan.at(s[here]) / JUMP; like = s[here] + (S - s[here] + every / 2) % every - every / 2
            d, i = cKDTree(np.c_[was_s, was_u * 3]).query(np.c_[like, u[here] * 3], k=3); w = 1 / (d + .02) ** 3; new = (was_col[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
            col[here] = np.rint(new).astype(col.dtype) if col.dtype != np.float32 else new
            q['attributes'] = dict(POSITION=g.add(pos, 'VEC3'), NORMAL=g.add(nor, 'VEC3'), COLOR_0=g.add(col, f'VEC{col.shape[1]}')); q['indices'] = g.add(tri.astype('u4').ravel(), 'SCALAR')


def bend_mesh(job):
    plan, source, target = job
    g = Glb(source); old = {}
    for pos, nor in dict.fromkeys(g.uses):
        v = g.view(pos); p = old[pos] = v @ OURS.T; n = None if nor is None else g.view(nor) @ OURS.T
        q = plan.move(p, n if n is not None else np.tile([0, 0, 1.], (len(p), 1)))
        for name, a, z, up, wide in plan.more.get('water', ()):   # water so thin that its channel comes through where both got longer: [mesh, from, to, metres higher, and as many beyond 16 m from the middle]
            if name not in os.path.basename(source): continue
            # Over a road that crosses below, the channel gets wider too, so how far out something is counts on the new road
            c = plan.lines[0]; here = np.flatnonzero((c.s > a - 15) & (c.s < z + 15)); far, i = cKDTree(c.to[here]).query(q[0][:, :2]); s = c.s[here[i]]
            q[0][:, 2] += (up + (wide - up) * soft(11, 16, far)) * soft(a - 15, a, s) * soft(z + 15, z, s) * (far < 32) * (abs(p[:, 2] - c.z[here[i]]) < 4)
        v[:] = q[0] @ OURS; a = g.doc['accessors'][pos]; a['min'], a['max'] = v.min(0).tolist(), v.max(0).tolist()
        if nor is not None: g.view(nor)[:] = q[1] @ OURS
    if os.path.basename(source)[:-4] in plan.striped: (soft_stripes if plan.more.get('soft') else stripes)(plan, g, old)
    g.save(target); return os.path.basename(target)


# ---------------------------------------------------------------- everything
def placed(plan, track, own):
    """What tables and code put on this track by its built place, and where that is now: data/race_moved.csv. The game looks there first, see FRaceFeel::Place."""
    data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data'); at = [tuple(p) for p in own.get('placed', ())]
    for table, columns in (('map_guards', ('X', 'Y', 'ToX', 'ToY')), ('find_spots', ('X', 'Y'))):
        for row in csv.DictReader(open(os.path.join(data, table + '.csv'), encoding='utf-8-sig')):
            if row['Map'] == track: at += [(float(row[a]), float(row[b])) for a, b in zip(columns[::2], columns[1::2])]
    path = os.path.join(data, 'race_moved.csv'); rows = [r for r in csv.reader(open(path, encoding='utf-8'))][1:] if os.path.exists(path) else []
    rows = [r[1:] for r in rows if r[1] != track]; at = sorted(set(at))
    for (x, y), q in zip(at, plan.move(np.array([[*p, 0.] for p in at])) if at else ()): rows.append([track, str(x), str(y), *(f'{round(float(v), 2) + 0.:.2f}' for v in q)])
    rows.sort(key=lambda r: (r[0], float(r[1]), float(r[2]))); named = [[f"{r[0]}_{sum(q[0] == r[0] for q in rows[:i]) + 1:02d}", *r] for i, r in enumerate(rows)]
    with open(path, 'w', encoding='utf-8', newline='') as f: csv.writer(f, lineterminator='\n').writerows([['Name', 'Track', 'X', 'Y', 'ToX', 'ToY', 'Up']] + named)
    print(len(at), 'places in race_moved.csv')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('source'); ap.add_argument('target'); ap.add_argument('metres', type=float); ap.add_argument('--route'); ap.add_argument('--plan', action='store_true'); ap.add_argument('--things', action='store_true', help='only write layout.json again, when nothing but the things beside the road changed'); ap.add_argument('--placed', action='store_true', help='only bring data/race_moved.csv up to date'); o = ap.parse_args()
    L = json.load(open(os.path.join(o.source, 'layout.json'), encoding='utf8')); crests = []
    if o.route:
        sys.path.insert(0, os.path.dirname(os.path.abspath(o.route))); import route; crests = getattr(route, 'crests', [])
    # A track's own file in Tools/races/longer can say more, all in metres of the track as it was built: "still", stations from and to where nothing gets longer, and "moved", places far from the road that the code asks for
    own = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'races', 'longer', os.path.basename(os.path.normpath(o.source))[5:] + '.json')
    own = json.load(open(own, encoding='utf8')) if os.path.exists(own) else {}
    plan = Plan(L, o.metres, crests, own.get('still', ()), own, getattr(sys.modules.get('route'), 'hop', None)); s, S = plan.s, plan.S
    print(f'{plan.length:.0f} m become {plan.new_length:.0f} m, {plan.even:.2f} times. Crossings', [(round(a), round(b)) for a, b in plan.loops], 'crests', len(plan.old_crests), '->', len(plan.new_crests))
    for a in range(0, int(plan.length), 100): print(f'{a}:{np.interp(a + 50, s, plan.factor):.2f}', end=' ')
    print()
    if o.plan: return plan
    placed(plan, os.path.basename(os.path.normpath(o.source))[5:], own)
    if o.placed: return plan
    os.makedirs(o.target, exist_ok=True)
    same = lambda m: np.allclose(m, np.eye(4))
    unique = {p['mesh'] for p in L['places'] if same(p['matrix'])}; jobs = []
    r = L['route']; plan.half = r['first'] + r['step'] * np.arange(len(r['half'])), np.array(r['half'])
    plan.striped = {m['file'] for m in L['meshes'].values() if m['role'] == 'road' and re.search(own.get('striped', 'road|Packed'), m['file']) and not re.search('boardwalk|deck', m['file'])}
    for f in sorted(os.listdir(o.source)):
        if not f.endswith('.glb') or o.things: continue
        base = re.sub(r'_LOD\d$', '', f[:-4])
        if base in unique: jobs.append((plan, os.path.join(o.source, f), os.path.join(o.target, f)))
        else: shutil.copy2(os.path.join(o.source, f), os.path.join(o.target, f))
    with ProcessPoolExecutor(6) as pool:
        for i, name in enumerate(pool.map(bend_mesh, jobs)): pass
    print(len(jobs), 'meshes bent')

    # ---- Things that are only put somewhere else, and more of them
    base = lambda ps: np.array([[r[3] for r in p['matrix'][:3]] for p in ps])
    rest = [p for p in L['places'] if not same(p['matrix'])]; at = base(rest)
    more, at = extra(plan, L, o.source, rest, at); new = plan.move(at)
    for p, q in zip(rest, new):
        for i in range(3): p['matrix'][i][3] = float(q[i])
    for p, k in zip(rest, plan.taller(at)):
        if k > 1.001: p['matrix'][:3] = [[float(v * k) for v in r[:3]] + r[3:] for r in p['matrix'][:3]]
    L['places'] += more; print(len(rest), 'things moved,', len(more), 'added')
    marks = L['markers']; names = list(marks); q = plan.move(base([marks[n] for n in names]))
    for n, v in zip(names, q):
        for i in range(3): marks[n]['matrix'][i][3] = float(v[i])
        if 'station_m' in marks[n]['props']: marks[n]['props']['station_m'] = float(plan.at(marks[n]['props']['station_m']))
    boxes(plan, L); again(plan, L, own)
    for f in L['falls']:
        for k in ('top', 'foot'): f[k] = plan.move(np.array([f[k]]))[0].tolist()

    # ---- The driving line, in even steps again
    r = L['route']; step = r['step']; at = r['first'] + step * np.arange(len(r['points'])); to = np.arange(S[0], S[-1], step); src = plan.back(to)
    pts = np.array(r['points']); line = np.stack([np.interp(src, s, plan.lines[0].to[:, i]) for i in (0, 1)], 1)
    height = np.interp(src, at, pts[:, 2]) + plan.lift(src, to)
    r['points'] = np.c_[line, height].tolist(); r['first'] = float(to[0]); r['heading'] = np.interp(src, at, np.unwrap(r['heading'])).tolist()
    for k in ('half', 'shoulder', 'bank'): r[k] = np.interp(src, at, r[k]).tolist()
    for c, l in zip(r['cuts'], plan.lines[1:]):
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l.to, axis=0), axis=1))]; q = np.arange(0, length[-1] + .01, step); old = np.interp(q, length, l.s); was = step * np.arange(len(c['points']))
        c['points'] = np.c_[np.interp(q, length, l.to[:, 0]), np.interp(q, length, l.to[:, 1]), np.interp(old, was, np.array(c['points'])[:, 2]) + plan.lift_cut(plan.lines.index(l) - 1, old)].tolist()
        c['half'] = np.interp(old, was, c['half']).tolist(); c['length'] = float(length[-1]); c['start'], c['end'] = float(plan.at(c['start'])), float(plan.at(c['end']))
    r['jumps'] = [dict(lip=float(plan.at(j['lip'])), gap=float(plan.at(j['lip'] + j['gap']) - plan.at(j['lip']))) for j in r['jumps']]
    r['bridges'] = [float(plan.at(b)) for b in r['bridges']] + [float(plan.at(d['at'])) for d in own.get('drops', ())]; r['crests'] = [a for a, _ in plan.new_crests]; r['length'] = float(plan.new_length)
    if plan.lap: r['lap_from'], r['lap'] = float(plan.at(plan.lap_from)), plan.new_lap
    # What the game's code and tables put at a fixed place finds its new one with this: for every point its old station and the old middle of the road.
    was = np.stack([np.interp(src, s, plan.lines[0].p[:, i]) for i in (0, 1)], 1)
    r['longer'] = dict(length=plan.length, stations=src.round(3).tolist(), points=[[float(x), float(y), 0.] for x, y in was],
                       moved={k: plan.move(np.array([[*v[:2], 0.]]))[0].tolist() for k, v in own.get('moved', {}).items()})
    json.dump(L, open(os.path.join(o.target, 'layout.json'), 'w'))
    fork_planks.main(o.target)   # bending moves the shortcut's floor and the road beside it a little differently
    print('done', {k: round(v, 1) for k, v in dict(length=r['length'], gap=r['jumps'][0]['gap'] if r['jumps'] else 0).items()})


def extra(plan, L, source, things, at):
    """More of the small things beside the road, where it got longer."""
    ground = []
    for p in L['places']:
        if p['role'] == 'ground': g = Glb(os.path.join(source, p['mesh'] + '.glb')); ground += [g.view(a) @ OURS.T for a, _ in dict.fromkeys(g.uses)]
    ground = np.concatenate(ground); tree = cKDTree(ground[:, :2])
    def land(q): d, i = tree.query(q, k=4); w = 1 / np.maximum(d, .01) ** 2; return (ground[i, 2] * w).sum(-1) / w.sum(-1)
    lines = cKDTree(np.concatenate([l.p for l in plan.lines])); c = plan.lines[0]; r = L['route']; half = np.array(r['half']); hs = r['first'] + r['step'] * np.arange(len(half))
    st, side = plan.beside(at); out, dice = [], np.random.default_rng(5); jumps = [(j['lip'] - 24, j['lip'] + j['gap'] + 4) for j in r['jumps']]
    # The land between NEAR and FAR moves away from the road. What grows there stays as far from it as it was, or the woods would thin out right where you see them.
    grows = lambda p: p['role'] in ('plant', 'foliage') or re.match('Plain_fir|Ironstone|Tuff', p['mesh'])
    def stay(q, st, side):
        new, ok = plan.back_from(st, side, q); keep = np.flatnonzero(ok); q = q.copy(); q[keep] = np.c_[new[keep], q[keep, 2] - land(q[keep, :2]) + land(new[keep])]; return q, ok
    far = np.array([i for i, p in enumerate(things) if grows(p) and NEAR - 6 < abs(side[i]) < 85 and 20 < st[i] < plan.length - 20], int); start = at.copy()
    if len(far): start[far] = stay(at[far], st[far], side[far])[0]
    groups, often = {}, Counter(p['mesh'] for p in things)
    for i, p in enumerate(things):
        if p['role'] in ('drop', 'falls', 'ground', 'road') or abs(side[i]) > 85 or not 20 < st[i] < plan.length - 20: continue
        name = p['mesh']
        if often[name] < 2: continue   # what's there only once is a sign, a gate or a joke, and nobody wants to read it twice
        if p['role'] == 'solid' and not re.match('Ironstone|Tuff', name): continue
        if re.match('Line_|Parasol', name): continue
        kind = 'people' if re.match('Kip|Riptide', name) else re.sub(r'_?\d+(_\d+)?$', '', name)
        groups.setdefault((kind, side[i] > 0), []).append(i)
    for (kind, _), all_ in groups.items():
        all_ = sorted(all_, key=lambda i: st[i]); clusters = [[all_[0]]]
        gap = 7. if kind in ('people', 'FLY_Tires', 'FLY_Cone', 'Drum') else 0.
        for i in all_[1:]:
            if st[i] - st[clusters[-1][-1]] < gap: clusters[-1].append(i)
            else: clusters.append([i])
        owed = dice.random()
        for k, group in enumerate(clusters):
            here = float(np.mean(st[group])); after = float(np.mean(st[clusters[k + 1]])) if k + 1 < len(clusters) else here + 30.
            owed += float(np.interp(here, plan.s, plan.factor)) - 1; n = int(owed); owed -= n
            room = min(after - here, 40.)
            for m in range(n):
                go = room * (m + 1) / (n + 1)
                if room < 3: go = dice.uniform(3, 14)
                new = []
                for i in group:
                    a, b = st[i], st[i] + go
                    if b > plan.length - 20 or any(x < b < y for x, y in jumps): new = []; break
                    way = [np.array([np.interp(v, c.s, c.way[:, d]) for d in (0, 1)]) for v in (a, b)]; mid = np.array([np.interp(b, c.s, c.p[:, d]) for d in (0, 1)])
                    q = mid + np.array([-way[1][1], way[1][0]]) * side[i]; near = lines.query(q)[0]
                    if near < np.interp(b, hs, half) + .3 and near < abs(side[i]) - .5: new = []; break
                    z0, z1 = land(at[i][:2]), land(q)
                    if z1 < .4 and z0 > .6: new = []; break
                    high = at[i][2] - z0 + z1; level = at[i][2] + float(np.interp(b, c.s, c.z) - np.interp(a, c.s, c.z))
                    # Close to the road it stands as high beside it as before. On a bridge, the ground is far below, or above in a tunnel
                    if abs(side[i]) < np.interp(b, hs, half) + 4 and abs(high - level) > .8: high = level
                    turn = math.atan2(way[1][1], way[1][0]) - math.atan2(way[0][1], way[0][0]); R = np.array([[math.cos(turn), -math.sin(turn), 0], [math.sin(turn), math.cos(turn), 0], [0, 0, 1]])
                    M = np.array(things[i]['matrix']); M[:3, :3] = R @ M[:3, :3]; M[:3, 3] = [q[0], q[1], high]; new.append(dict(things[i], name=things[i]['name'] + f' more {m + 1}', matrix=M.tolist()))
                out += new
    if out:
        q = np.array([[r_[3] for r_ in p['matrix'][:3]] for p in out]); a, u = plan.beside(q); far = np.array([i for i, p in enumerate(out) if grows(p) and abs(u[i]) > NEAR - 6], int)
        if len(far): q[far] = stay(q[far], a[far], u[far])[0]
        q = plan.move(q)
        # Where two roads cross, what stood beside one can end up on the other. Nothing new may stand on a road
        lines_ = np.concatenate([l.to for l in plan.lines]); wide = np.concatenate([np.interp(c.s, hs, half)] + [np.full(len(l.s), 6.5) for l in plan.lines[1:]]); level = np.concatenate([l.z for l in plan.lines])
        d, i = cKDTree(lines_).query(q[:, :2], k=40); on = ((d < wide[i] - .6) & (abs(q[:, 2:3] - level[i]) < 4)).any(1) & (lines.query(np.array([[r_[3] for r_ in p['matrix'][:2]] for p in out]))[0] > 9)
        if on.any(): print(on.sum(), 'added things left out, they would stand on a road:', sorted({p['mesh'] for p, x in zip(out, on) if x})); out = [p for p, x in zip(out, on) if not x]; q = q[~on]
        for p, v in zip(out, q):
            for i in range(3): p['matrix'][i][3] = float(v[i])
    return out, start


def boxes(plan, L):
    """Rows of item boxes in the longest stretches without any."""
    marks = L['markers']; rows = {}
    for n, m in marks.items():
        if n.startswith('Item '): rows.setdefault(n.split('.')[0], []).append(m)
    c = plan.lines[0]; r = L['route']; at = r['first'] + r['step'] * np.arange(len(r['points'])); z = np.array(r['points'])[:, 2]
    here = sorted(m[0]['props']['station_m'] for m in rows.values()); have = [0.] + here + [plan.new_length]; pattern = [-4.5, -1.5, 1.5, 4.5]
    busy = [(plan.at(j['lip'] - 45), plan.at(j['lip'] + j['gap'] + 45)) for j in r['jumps']] + [(plan.at(b - 30), plan.at(b + 30)) for b in r['bridges']]
    def put(S, sides, tilt=0.):
        s = float(plan.back(S)); mid = np.array([np.interp(s, c.s, c.to[:, d]) for d in (0, 1)]); way = np.array([np.interp(s, c.s, c.way[:, d]) for d in (0, 1)]); k = 50 + sum(n.startswith('Item') and n.endswith('.1') and int(n[5:7]) >= 50 for n in marks)
        for n, u in enumerate(sides, 1):
            M = np.eye(4); M[:2, 3] = mid + np.array([way[1], -way[0]]) * u; M[2, 3] = np.interp(s, at, z) + plan.lift(s, S, u) + tilt * u * np.interp(s, at, r['bank']) + 1.05
            marks[f'Item {k}.{n}'] = dict(matrix=M.tolist(), props=dict(station_m=float(S)))
    busy += [(plan.at(a), plan.at(b)) for a, b in plan.more.get('calm', ())]; full = set()
    for a, sides in plan.more.get('boxes', ()): put(float(plan.at(a)), sides, 1.); have.append(float(plan.at(a)))
    if plan.lap: have += [S + plan.new_lap for S in have if S and plan.repeats(plan.back(S))]   # the same boxes come by again
    have.sort()
    while True:
        gaps = np.diff(have); gaps[[i for i in range(len(gaps)) if have[i] in full]] = 0; i = int(np.argmax(gaps))
        if gaps[i] < 300: break
        S = (have[i] + have[i + 1]) / 2
        for _ in range(40):
            hit = [b for b in busy if b[0] < S < b[1]]
            if not hit: break
            S = hit[0][1] + 5
        if not have[i] + 40 < S < have[i + 1] - 40:
            if not plan.more: break   # as before, for a track that adds nothing
            full.add(have[i]); continue   # no room here, but maybe in the next longest stretch
        if plan.lap and plan.first_time(plan.back(S)) < plan.back(S): S -= plan.new_lap
        put(S, pattern); have.append(S)
        if plan.repeats(plan.back(S)): have.append(S + plan.new_lap)
        have.sort()


def again(plan, L, own):
    """Pieces the track already has, once more: things that drop, and single things such as the drowned roofs. Everything keeps its height above the road and its angle to it."""
    c = plan.lines[0]; r = L['route']; at = r['first'] + r['step'] * np.arange(len(r['points'])); z = np.array(r['points'])[:, 2]
    def copy(M, a, b, right=None, over=None):
        """The matrix of something at old station a, already moved, put to old station b. right: metres from the middle, over: metres above the road, else as high above it as it was."""
        A, B = float(plan.at(a)), float(plan.at(b)); M = np.array(M); (pa, ta), (pb, tb) = [(np.array([np.interp(v, c.s, c.to[:, d]) for d in (0, 1)]), np.array([np.interp(v, c.s, c.way[:, d]) for d in (0, 1)])) for v in (a, b)]
        turn = math.atan2(tb[1], tb[0]) - math.atan2(ta[1], ta[0]); R = np.array([[math.cos(turn), -math.sin(turn), 0], [math.sin(turn), math.cos(turn), 0], [0, 0, 1]]); o = M[:2, 3] - pa
        if right is not None: o = np.array([ta[1], -ta[0]]) * right
        up = [np.interp(v, at, z) + plan.lift(v, V, 0. if right is None else right) for v, V in ((a, A), (b, B))]
        if right is not None:   # beside the middle a road that leans is higher or lower
            was = float((M[:2, 3] - pa) @ [ta[1], -ta[0]]); tilt = [np.interp(v, at, r['bank']) for v in (a, b)]; over = M[2, 3] - np.interp(a, at, z) - plan.lift(a, A, was) - tilt[0] * was if over is None else over
            M[2, 3] = up[0] + over + tilt[1] * right
        M[:3, :3] = R @ M[:3, :3]; M[:2, 3] = pb + R[:2, :2] @ o; M[2, 3] += up[1] - up[0]; return M.tolist()
    marks = L['markers']
    for n, d in enumerate(own.get('drops', ()), len(r['bridges']) + 1):
        a = r['bridges'][d['like'] - 1]; A = np.array([np.interp(a, c.s, c.to[:, i]) for i in (0, 1)])
        span = next(p for p in L['places'] if p['role'] == 'drop' and p['name'].startswith(f"DROP {d['like']} ")); there = np.array(span['matrix'])[:2, 3]
        for p in [p for p in L['places'] if p is span or p['mesh'].startswith('Breakaway') and p['role'] != 'drop' and np.hypot(*(np.array(p['matrix'])[:2, 3] - there)) < 3]:
            L['places'].append(dict(p, name=p['name'].replace(f"DROP {d['like']} ", f'DROP {n} ') if p is span else p['name'] + f' again {n}', matrix=copy(p['matrix'], a, d['at'])))
        for k in ('Release', 'Pivot'):
            m = marks[f"{k} {d['like']}"]; q = dict(m['props'], station_m=m['props']['station_m'] - float(plan.at(a)) + float(plan.at(d['at'])))
            if 'trigger_target' in q: q['trigger_target'] = q['trigger_target'].replace(f"DROP {d['like']} ", f'DROP {n} ')
            marks[f'{k} {n}'] = dict(matrix=copy(m['matrix'], a, d['at']), props=q)
    for i, d in enumerate(own.get('things', ())):
        for name in d['like']:
            p = next(p for p in L['places'] if p['name'] == name); L['places'].append(dict(p, name=f'{name} again {i + 1}', matrix=copy(p['matrix'], d['from'], d['at'], d['right'], d.get('over'))))


if __name__ == '__main__': main()
