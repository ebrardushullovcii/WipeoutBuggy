"""The finished look of UNSINKABLE 7, at high noon. It goes on top of the plain gray ship.
python source/dress.py   after land.py, parts.py, paint.py and SAVE=work/base.blend python source/build.py. Writes map-ship.blend.

Nothing here can change how the ship drives. The solid pieces keep every point and only get colours, the ground keeps its heights, and its
gray paint stays as a second layer called Kind, because the game reads from that how the car grips. Everything new is only to look at.
Places come from design.py and work/map.json, and whatever needs free deck looks for it itself, so a new layout only needs another run."""
import json, os, random as ran, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent; ROOT = (HERE / '..').resolve(); WORK = ROOT / 'work'; sys.path[:0] = [str(HERE)]
import design as d
bpy.ops.wm.open_mainfile(filepath=str(WORK / 'base.blend')); s = bpy.context.scene; data = bpy.data; s.name = 'UNSINKABLE 7'
import ship_kit as k
from ship_kit import Batch, Paint, look, again, words, rgb, white, cream, navy, teal, aqua, coral, gold, wood, dark, pink, orange, flags
k.materials(); plan = json.loads((WORK / 'map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; m = np.load(WORK / 'map.npz'); H = m['z']; D = m['d']; paint = np.load(WORK / 'paint.npz'); rng = ran.Random(7)
col = {c.name[:2]: c for c in s.collection.children}; solid_, deco, far, cams = col['06'], col['07'], col['09'], col['10']; ht = Paint(H, X0, Y0).ht; layer = lambda lift=.035: Paint(H, X0, Y0, lift)
def edge(x, y): return float(D[int(round(min(max(y, Y0), Y1) - Y0)), int(round(min(max(x, X0), X1) - X0))])          # metres past the edge of the deck

# ================================================================ the ground
g = data.objects['Ship • ground'].data; n = len(g.vertices); plain = np.empty(n * 4, 'f'); g.color_attributes['Dye'].data.foreach_get('color', plain)
kind = g.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT'); kind.data.foreach_set('color', plain)
a = np.ones((n, 4), 'f'); a[:, :3] = paint['rgb'].reshape(-1, 3) ** 2.2; a[:, 3] = paint['kind'].ravel(); g.color_attributes['Dye'].data.foreach_set('color', a.ravel()); g.color_attributes.active_color = g.color_attributes['Dye']
import deck_material; deck_material.make(k.ground_paint); g.materials.clear(); wooden = k.ground_paint.copy(); wooden.name = 'Deck'; g.materials.append(wooden)

# ================================================================ the solid pieces get colours, nothing else
def recolour(name, tint):
    """tint(middle, normal, old gray, index) gives every face its colour. Faces of these pieces have points of their own."""
    me = data.objects[name].data; at = me.color_attributes['Dye']; c = np.empty(len(me.vertices) * 4, 'f'); at.data.foreach_get('color', c); c = c.reshape(-1, 4)
    for p in me.polygons:
        old = float(c[p.vertices[0], 0]) ** (1 / 2.2) * 255; c[list(p.vertices), :3] = k.dye(tint(p.center, p.normal, old, p.index))
    at.data.foreach_set('color', c.ravel()); me.materials[0] = k.enamel
line = d.outline(.5); from scipy.spatial import cKDTree; along = cKDTree(line)
def kerb(p, n, old, i):
    far_ = float(along.query((p.x, p.y))[1]) * .5; out = V((*p.xy, 0)).normalized(); inward = -(n.x * line_out(p)[0] + n.y * line_out(p)[1])
    return white if n.z > .93 else (coral if int(far_ / 6) % 2 else white) if inward > .5 else 'f4e3c4'
def line_out(p): i = int(along.query((p.x, p.y))[1]); t = line[(i + 2) % len(line)] - line[i - 2]; t = t / np.linalg.norm(t); return np.array([t[1], -t[0]]) * (-1 if np.dot([t[1], -t[0]], p.xy) < 0 else 1)
recolour('Ship rail', kerb)
recolour('Ship side', lambda p, n, old, i: 'f4e3c4' if n.z > .5 else white)
recolour('Water slide', lambda p, n, old, i: coral if old < 160 else white if n.z < 0 else aqua if old > 200 else '8ceae6')
recolour('Slide foot', lambda *q: white)
ball = [coral, white, gold, white, teal, white]
recolour('Kicker', lambda p, n, old, i: cream if hypot(p.x, p.y) < 4 else navy if hypot(p.x, p.y) < 5 else ball[int((atan2(p.y, p.x) % tau) / tau * 6)])
recolour('Lifeboat', lambda p, n, old, i: 'fff3df' if hypot(p.x / 15, p.y / 8) < .33 else navy if .84 < hypot(p.x / 15, p.y / 8) < .95 else orange if abs(p.y) > .9 or p.x > 9 or p.x < -9 else orange)
x0, y0, _, bz = plan['bottle']; tx, ty = plan['catch']; ba = atan2(ty - y0, tx - x0)
bottle_u = lambda p: (p.x - x0) * cos(ba) + (p.y - y0) * sin(ba)
recolour('Champagne bottle', lambda p, n, old, i: gold if bottle_u(p) > -10.2 else '1d7a45' if bottle_u(p) > -13 else '15663a')
for n_ in ('Race post', 'Race post.001', 'Arch gate'): recolour(n_, lambda *q: white) if n_ in data.objects else 0
recolour('LOCK rising barrier', lambda *q: coral)
recolour('Funnel', lambda *q: white); recolour('Cabin house', lambda *q: white)
for n_, c in (('Berth', gold), ('Berth.001', gold), ('Berth inset', 'c98f52'), ('Foundation', '7b4a2a'), ('Blowhole • spring', gold), ('Spring • landing', coral)):
    pass
for me in {o.data for o in data.objects if o.type == 'MESH' and o.name.startswith(('Berth', 'Foundation', 'Blowhole', 'Spring'))}:
    at = me.color_attributes['Dye']; c = np.empty(len(me.vertices) * 4, 'f'); at.data.foreach_get('color', c); c = c.reshape(-1, 4); amber = c[0, 0] > c[0, 2] * 1.3; name = me.name
    c[:, :3] = rgb('d9a868') if name.startswith('Berth inset') else rgb('6d4022') if name.startswith('Foundation') else rgb(coral) if name.startswith('Spring') else rgb(gold) if amber else rgb('35c9c4'); at.data.foreach_set('color', c.ravel()); me.materials[0] = k.enamel

# ================================================================ free deck: whoever needs a place asks here
roads = [np.array(q) for q in plan['roads']]; byroad = cKDTree(np.vstack(roads)[:, :2]); taken = []
keepers = [(x, y, 14.5) for x, y, *_ in plan['cones']] + [(x, y, 16.5) for x, y, *_ in plan['boats']] + [(d.funnel[0], d.funnel[1], 30.)] + [(d.bottle[0], d.bottle[1], 8), (d.catch[0], d.catch[1], 8), (0, 0, 30)]
singles = [(x, y) for r, x, y, t, i in plan['sites'] if not i]
def clear(x, y, gap=0., road=9.6):
    if edge(x, y) > -6.5 - gap or byroad.query((x, y))[0] < road + gap: return False
    if any(hypot(x - a, y - b) < r + gap for a, b, r in keepers) or any(max(abs(x - a), abs(y - b)) < 6.3 + gap for a, b in singles): return False
    if any(float(g_.outside(np.array(x), np.array(y))) < 1.8 + gap for g_ in d.groups): return False
    if any(hypot((x - q[0]) / (q[2] + 6.8 + gap), (y - q[1]) / (q[3] + 6.8 + gap)) < 1 for q in (d.pool, d.dry_pool)): return False
    x_, y_, w, h = d.high_dive
    if abs(x - x_) < w / 2 + 3 + gap and y_ - 27 - gap < y < y_ + 14: return False
    if abs(x - d.cake[0][0]) < 53 + gap and abs(y - d.cake[0][1]) < 53 + gap: return False
    if hypot(x - d.CRES_X, y) < d.CRES_R + 22 and x < -212: return False
    if any(abs(x - a) < w / 2 + 9 + gap and abs(y - b) < l / 2 + 9 + gap for a, b, w, l, h in d.sundecks) or hypot(x - d.helipad[0], y - d.helipad[1]) < d.helipad[2] + 16 + gap: return False
    return True
def spot(x, y, w, l, turn=0., reach=46, gap=0.):
    """The free place nearest to x, y for something w long and l deep that is turned by turn."""
    c, s_ = cos(turn), sin(turn); us = np.linspace(-w / 2, w / 2, max(2, int(w / 4) + 1)); vs = np.linspace(-l / 2, l / 2, max(2, int(l / 4) + 1))
    for r in np.arange(0, reach, 2.):
        for i in range(max(1, int(r * 1.6))):
            t = tau * i / max(1, int(r * 1.6)); a, b = x + r * cos(t), y + r * sin(t); q = [(a + u * c - v * s_, b + u * s_ + v * c) for u in us for v in vs]
            if all(clear(*p, gap) for p in q) and not any(hypot(a - e, b - f) < r_ + max(w, l) * .5 for e, f, r_ in taken): taken.append((a, b, max(w, l) * .42)); return a, b
    print('no room for', round(x), round(y), w, l); return None
from_tank = lambda x, y: atan2(y, x) - pi / 2                              # words that run this way can be read by whoever comes from the tank
exec((HERE / 'dress_deck.py').read_text(encoding='utf8'))
exec((HERE / 'dress_ship.py').read_text(encoding='utf8'))
exec((HERE / 'dress_things.py').read_text(encoding='utf8'))

# ================================================================ light, and out with everything nobody uses
sun = data.objects['Sun']; sun.data.energy = 5.; sun.data.angle = .02; sun.data.color = (1, .95, .86); sun.rotation_euler = V((-.42, -.50, .76)).to_track_quat('Z', 'Y').to_euler()
for f in list(data.fonts): data.fonts.remove(f)
for me in list(data.meshes):
    if not me.users: data.meshes.remove(me)
bpy.context.preferences.filepaths.save_version = 0; data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / os.getenv('SAVE', 'map-ship.blend')).resolve()), compress=True)
new = [o for o in s.objects if o.type == 'MESH']; print('SHIP', len(new), 'pieces of', len({o.data for o in new}), 'kinds,', sum(len(m_.loop_triangles) or sum(len(p.vertices) - 2 for p in m_.polygons) for m_ in {o.data for o in new}), 'triangles')
