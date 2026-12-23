"""Finds where the big waves can roll in at high water, two lanes for each of the four landing places, and writes storm-tide.json.

A lane is 36 m wide and 110 m long, runs over open water at least 1 m deep, keeps away from the ships and rocks, meets the shore head-on, and everyone can walk to the tank from its end."""
import csv
import json

from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from tide import *

# the Big Cheese: where he sits, what he looks at, how far away he starts, how deep his origin is then, and how much bigger he is than in the file
MOON = dict(near=[379, 577], looks_at=[20, 200], near_m=520, far_m=1500, far_below_sea_m=114, scale=7)
WIDE, LONG, FRONT = 36., 110., 14.          # the wave, its way, and how far off the shore the last metres may get shallow


def walk(H, B, level, x0, y0, tank=(32, 104)):
    """Metres to the tank from everywhere at this level, by the rules of map-coast/source/grid.py: at most 0.9 m of water, steps up to 0.84 times the distance or 35 cm."""
    h, w = H.shape; n = h * w; I = np.arange(n).reshape(h, w); ok = (B == 0) & (H > level - .9); E = []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = slice(0, h - dy), slice(max(0, -dx), w - max(0, dx)); b = slice(dy, h), slice(max(0, dx), w + min(0, dx)); d = np.hypot(dx, dy); up = abs(H[a] - H[b]); m = ok[a] & ok[b] & (up <= np.maximum(.84 * d, .35)); E.append((I[a][m], I[b][m], np.hypot(d, up[m])))
    r, c, v = (np.concatenate(q) for q in zip(*E)); y, x = np.mgrid[0:h, 0:w]; near = np.hypot(x + x0 + .5 - tank[0], y + y0 + .5 - tank[1]) < 12
    return dijkstra(coo_matrix((v, (r, c)), (n, n)).tocsr(), False, I[near & ok], min_only=True).reshape(h, w)


if __name__ == '__main__':
    H, B, x0, y0 = grid(); D = walk(H, B, HIGH, x0, y0); L = HIGH; h, w = H.shape
    bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend'); hard = np.zeros((h, w), bool); ships = []; bpy.context.view_layer.update(); O = bpy.data.objects
    from mathutils import Vector as V
    for o in O:                             # everything that sticks out of the high water off the shore
        if o.type != 'MESH' or not o.name.startswith(('Tuff', 'Reef runner', 'Sunbreak Light', 'Salt Rush', 'Skerry')): continue
        c = np.array([(o.matrix_world @ V(q))[:] for q in o.bound_box]); top = c[:, 2].max(); a, b = c.min(0), c.max(0)
        if o.name.startswith('Reef runner • landing'): ships.append(((a + b) / 2)[:2].round(1).tolist())
        elif o.name.startswith('Reef runner') or top < L + .3: continue
        i0, i1 = (np.clip(int(q - x0), 0, w) for q in (a[0], b[0] + 1)); j0, j1 = (np.clip(int(q - y0), 0, h) for q in (a[1], b[1] + 1)); hard[j0:j1, i0:i1] = True
    deep = nd.map_coordinates; bad = ((H > L - 1) | hard).astype(float); rock = hard.astype(float)
    roads = [r for r in csv.DictReader(open(REPO + '/data/map_road_points.csv')) if r['Map'] == 'Coast' and r['Point'] == '0']; starts = {int(r['Road']): (float(r['X']), float(r['Y'])) for r in roads}; sea = nd.label(H < L)[0]; sea = sea == sea[0, 0]; shore = sea & nd.binary_dilation((H >= L) & np.isfinite(D) & (D > 0)); ys, xs = np.nonzero(shore); out = []
    look = lambda A, p: nd.map_coordinates(A, [p[..., 1] - y0 - .5, p[..., 0] - x0 - .5], order=1, mode='nearest')
    S = np.linspace(-WIDE / 2, WIDE / 2, 13); T = np.arange(FRONT, LONG, 3.)
    for road, (sx, sy) in starts.items():
        cand = []; near = np.hypot(xs + x0 - sx, ys + y0 - sy) < 105
        for x, y in zip(xs[near][::3] + x0 + .5, ys[near][::3] + y0 + .5):
            for deg in range(0, 360, 10):
                d = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))]); n = np.array([-d[1], d[0]]); p = np.array([x, y])
                q = p + d * T[:, None, None] + n * S[None, :, None]
                if look(bad, q).max() > .01 or look(rock, p + d * np.arange(0, FRONT, 2.)[:, None, None] + n * S[None, :, None]).max() > .01: continue
                k = np.arange(-30, 40, 1.); line = look(H, p + d * k[:, None, None] + n * S[None, :, None]) < L      # where the shore is across the width of the wave
                first = np.array([k[np.flatnonzero(line[:, c])[0]] if line[:, c].any() else 99 for c in range(len(S))]); cand.append((np.ptp(first) + .15 * abs(np.hypot(x - sx, y - sy) - 60), x, y, deg))
        cand.sort(); got = []
        for c in cand:
            if all(np.hypot(c[1] - g[1], c[2] - g[2]) > 48 for g in got) and all(np.hypot(c[1] - q['shore'][0], c[2] - q['shore'][1]) > 60 for q in out): got.append(c)
            if len(got) == 2: break
        for k, (score, x, y, deg) in enumerate(got):
            d = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))]); ground = p = np.array([x, y]) - d * 6; way = float(D[int(p[1] - y0), int(p[0] - x0)]); a = np.array([x, y]) + d * LONG
            out.append(dict(road=road, lane='ab'[k], start=a.round(1).tolist(), shore=[round(float(x), 1), round(float(y), 1)], heading_deg=(deg + 180) % 360, walk_left_m=round(way))); print(out[-1], 'score %.1f' % score)
    assert len(out) == 8 and all(q['walk_left_m'] > 0 for q in out)
    markers = {o.name: round(o.matrix_world.translation.z, 1) for o in O if o.name.startswith('Recovery_')}; dry = sorted(n for n, z in markers.items() if z > L + .3); print('dry reset points', len(dry), 'of', len(markers))
    json.dump(dict(level_m=L, normal_level_m=.02, wave=11, rise_seconds=14, fall_seconds=10, wave_width_m=WIDE, wave_length_m=LONG, wave_speed_mps=12, lanes=out, ship_middles=ships, dry_recovery=dry, moon=MOON, barry=dict(at=[41.5, 82], turn_deg=-22)), open(ROOT + '/storm-tide.json', 'w'), indent=1)
