"""Check the finished file against what the game's own import makes of it (Game/Tools/export_race.py):
marker names against race-coast, where the markers stand, colours, sizes, and whether anything solid stands in the way.
python source/check.py work/cache/race_BlackRun      writes work/collision.npz, what the game makes solid, for source/pack.py"""
import bpy, re, os, sys, json, numpy as np
sys.path[:0] = ['source']
from route import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
bad = []; folder = sys.argv[1]
def need(ok, what):
    if not ok: bad.append(what)
def marks(path): bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); return {o.name: o for c in bpy.context.scene.collection.children if c.name[:2] == '10' for o in c.objects}
def plain(n):
    for c in ('Needle Pier', 'Flume Nine', *cut_names): n = n.replace(c, '<cut>')
    return re.sub(r'-?\d+', '#', n)
coast = {plain(n): sorted(o.keys()) for n, o in marks('../race-coast/race-coast.blend').items()} if os.path.exists('../race-coast/race-coast.blend') else {}
own = marks('race-black-run.blend'); here = {plain(n): sorted(o.keys()) for n, o in own.items()}
print('kinds of markers: coast', len(coast), 'here', len(here), '| only on the coast:', sorted(set(coast) - set(here)), '| only here:', sorted(set(here) - set(coast)))
for k in set(coast) & set(here): need(set(coast[k]) <= set(here[k]), '%s lacks %s' % (k, set(coast[k]) - set(here[k])))
# ---- Where the markers stand
S = np.arange(-40, L + 60, .5); lx, ly, lt = line(S); n = 0
hops = [(p - RAMP * h * .25, p + (1 - RAMP) * h * .75) for p, (h, _) in zip(lips, HOPS)]
for name, o in own.items():
    p = o.matrix_world.translation; m = re.match('(CP|Line|Reset|Item|Grid)', name)
    if not m or 'main_m' in o: continue
    k = int(np.abs(S - o['station_m']).argmin()); u = (p.x - lx[k]) * sin(lt[k]) - (p.y - ly[k]) * cos(lt[k]); h = float(surface(S[k], u)); n += 1; d = hypot(lx[k] - p.x, ly[k] - p.y)
    need(d < 6 and -.1 < p.z - h < 1.15, '%s stands %.1f m off the line, %.1f m above it' % (name, d, p.z - h)); f = o.matrix_world.to_3x3().col[1]; need(f.x * cos(lt[k]) + f.y * sin(lt[k]) > .99, name + ' points the wrong way')
    for lip, *_, gap in jumps: need(not (lip - 20 < o['station_m'] < lip + gap + 2), name + ' stands in a jump')
    if m[1] == 'Item': need(not any(a < o['station_m'] < b for a, b in hops), name + ' lies where cars fly over it')
for o in own.values():
    for key in ('target', 'trigger_target'): need(key not in o or o[key] in bpy.data.objects, '%s points to missing %s' % (o.name, o.get(key)))
need(len([k for k in own if k.startswith('Item')]) % 4 == 0, 'item rows need 4'); cp = [own['CP %02d' % i]['station_m'] for i in range(sum(k.startswith('CP') for k in own))]; need(cp == sorted(cp), 'checkpoints out of order'); rs = sorted(o['station_m'] for k, o in own.items() if k.startswith('Reset'))
print(n, 'road markers checked |', len(cp), 'checkpoints, at most', round(max(np.diff(cp))), 'm apart |', len(rs), 'resets, at most', round(max(np.diff(rs))), 'm apart')
s = bpy.context.scene
for c in s.collection.children:
    for o in c.objects:
        if o.type != 'MESH': continue
        need('Dye' in o.data.color_attributes, o.data.name + ' has no colours'); need(o.matrix_world.determinant() > 0, o.name + ' is mirrored'); need(c.name[:2] != '07' or 'solid' in o, o.name + " doesn't say whether it's solid")
need(any(m.name.startswith('Marine enamel') for m in bpy.data.materials), 'Marine enamel is missing'); need(not any(i.source == 'FILE' for i in bpy.data.images), 'holds image files'); need(not bpy.data.libraries, 'links other files'); need(os.path.getsize('race-black-run.blend') < 1e8, 'file over 100 MB')
# ---- What the game's import made of it
lay = json.load(open(folder + '/layout.json', encoding='utf8')); size = {}
def points(me): co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); return co.reshape(-1, 3)
for name, i in lay['meshes'].items():
    if name in bpy.data.meshes: me = bpy.data.meshes[name]; co = points(me); use = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', use); co = co[np.unique(use)]; size[i['file']] = (co.min(0), co.max(0), sum(len(p.vertices) - 2 for p in me.polygons))
T = []; I = []; N = []; geo = {}
for name, i in lay['meshes'].items():
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (folder, i['file'])); new = [o for o in bpy.data.objects if o not in before]; me = next(o for o in new if o.type == 'MESH').data
    co = points(me); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); geo[i['file']] = co[t.reshape(-1, 3)]
    if i['file'] in size: a, b, k = size[i['file']]; need(np.abs(co.min(0) - a).max() < .02 and np.abs(co.max(0) - b).max() < .02, '%s came back with another size' % name); need(abs(len(t) // 3 - k) <= .01 * k + 2, '%s came back with %d triangles instead of %d' % (name, len(t) // 3, k))
    for o in new: bpy.data.objects.remove(o)
for p in lay['places']:
    if p['role'] in ('solid', 'track_solid', 'drop'): M = np.array(p['matrix']); t = geo[p['mesh']]; T.append((t @ M[:3, :3].T + M[:3, 3]).astype('f4')); I.append(np.full(len(t), len(N), 'i4')); N.append(p['mesh'])
q = np.load('work/land.npz'); x0, y0 = float(q['x'][0, 0]), float(q['y'][0, 0]); ground = lambda x, y: map_coordinates(q['z'].astype(float), [(y - y0) / 1.5, (x - x0) / 1.5], order=1, mode='constant', cval=-99.)
g = np.concatenate([geo[k].reshape(-1, 3) for k in geo if k.startswith('Headlands')]); need(max(abs(g[:, 2].min() - q['z'].min()), abs(g[:, 2].max() - q['z'].max())) < .02, 'ground heights changed')
moon = lambda x, y: map_coordinates(q['mz'].astype(float), [(y - q['my'][0, 0]) / 2, (x - q['mx'][0, 0]) / 2], order=1, mode='nearest'); X, Y = np.arange(x0, lx.max() + 90, 1.5), np.arange(ly.min() - 90, q['y'][-1, 0], 1.5); xx, yy = np.meshgrid(X, Y); H = np.maximum(ground(xx, yy), 3.); on = np.hypot((xx - MOON[0]) / 294, (yy - MOON[1]) / 249) < 1; H[on] = moon(xx, yy)[on]
tri = np.vstack(T); ids = np.concatenate(I); np.savez('work/collision.npz', tri=tri, id=ids, names=np.array(N), gx=X, gy=Y, H=H, water=-50.); print(len(geo), 'parts came back |', len(tri), 'solid triangles:', sorted(set(N)))
# ---- Does the ground stick into the road or the shortcuts?
a = np.arange(-50, L + 18, .25)
for p, _, _, _, gap in jumps: a = a[(a <= p - 20) | (a >= p + gap)]
on_moon = a > EDGE + 2; low = np.where(on_moon, 1, 0)
for v in np.linspace(-1, 1, 21):
    x, y, h = cross(a, v * width(a)); d = np.where(on_moon, moon(x, y), ground(x, y)) - h; d[(a > SKY) & ~on_moon] = -9; k = int(d.argmax()); need(d[k] <= .02, 'road, %+.1f of its width: ground %+.2f m at station %.0f' % (v, d[k], a[k]))
    for i in (0, 1): l = np.arange(0, cutlen(i), .25); x, y, h = short(i, l, v * shortcut_width(i, l)); d = ground(x, y) - h; k = int(d.argmax()); need(d[k] <= .02, '%s, %+.1f of its width: ground %+.2f m at %.0f m' % (cut_names[i], v, d[k], l[k]))
# ---- Solid shapes in the space a car needs: 0.35 to 5 m above the road, a metre inside the shoulder
k = ~np.isin(ids, [i for i, n in enumerate(N) if n == 'Track_solid']); P, who = tri[k], ids[k]; rng = np.random.default_rng(1); m = 40; r = np.sqrt(rng.random((len(P), m))); u = rng.random((len(P), m)); pts = ((1 - r)[..., None] * P[:, None, 0] + (r * (1 - u))[..., None] * P[:, None, 1] + (r * u)[..., None] * P[:, None, 2]).reshape(-1, 3); who = np.repeat(who, m)
def way(tag, x, y, t, wide, height):
    d, j = cKDTree(np.c_[x, y]).query(pts[:, :2], distance_upper_bound=36); ok = np.isfinite(d); p, o, j = pts[ok], who[ok], j[ok]; u = (p[:, 0] - x[j]) * np.sin(t[j]) - (p[:, 1] - y[j]) * np.cos(t[j]); h = height(j, np.clip(u, -wide[j], wide[j])); hit = (abs(u) < wide[j] - 1) & (p[:, 2] > h + .35) & (p[:, 2] < h + 5)
    found = {N[n]: (int(j[hit & (o == n)].min()), int(j[hit & (o == n)].max())) for n in set(o[hit])}; need(not found, '%s: solid in the way %s' % (tag, found))
for tag, p0, p1 in (('before the bridge', -40, 850), ('after it', 850, int(L + 38))): l = np.arange(p0, p1, .4); x, y, t = line(l); way('road ' + tag, x, y, t, shoulder(l), lambda j, u: surface(l[j], u))
for i in (0, 1): l = np.arange(0, cutlen(i), .4); x, y, _ = short(i, l); way(cut_names[i], x, y, np.full(len(l), float(line(cuts[i][0])[2])), shortcut_width(i, l) + 0 * l, lambda j, u: deck(i, l[j], u))
print('\n'.join(['PROBLEM ' + b for b in bad]) or 'all good'); sys.exit(bool(bad))
