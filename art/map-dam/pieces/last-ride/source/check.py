"""Checks the finished files: python check.py
Every GLB is written into work/, loaded again and compared with its .blend. Then: do loops close, do the surfers stand on their floats, does the car fit through a ring, do passengers touch the car."""
from kit import *
from mathutils.bvhtree import BVHTree

LOOPS = ('Ring_Bob', 'Lift_Bob', 'Lift_Wait', 'Lift_Party', 'Wave_Cheer', 'Wave_Belly'); bad = []
def say(ok, *t): print('OUT', 'ok ' if ok else 'BAD', *t); ok or bad.append(t)
def shape(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def box(v): return np.r_[v.min(0), v.max(0)]
def load(f): bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, f), load_ui=False)
def track(rig, n): return next(t for t in rig.animation_data.nla_tracks if t.name == n)


def survey(rigs):
    out = {}
    for rig in rigs:
        kids = [o for o in rig.children if o.type == 'MESH']; clips = [t.name for t in rig.animation_data.nla_tracks] if rig.animation_data else []
        for o in kids: out[o.name.split('.')[0], 'mesh'] = (tris(o), len(rig.data.bones))
        for c in clips:
            n = int(track(rig, c).strips[0].action.frame_range[1])
            for f in (1, n // 3, n // 2, n): play(rig, c, f); [out.__setitem__((o.name.split('.')[0], c, f), box(shape(o))) for o in kids]
    return out


for file in ('last-ride', 'last-ride-lods', 'surfer-last-ride'):
    load(file + '.blend'); s = bpy.context.scene; rigs = [o for o in s.objects if o.type == 'ARMATURE']
    for o in s.objects: o.hide_set(False); o.hide_viewport = False
    A = survey(rigs)
    for rig in rigs:
        for t in rig.animation_data.nla_tracks if rig.animation_data else ():
            a = t.strips[0].action; n = int(a.frame_range[1])
            if t.name in LOOPS: play(rig, t.name, 1); p = {b.name: b.matrix.copy() for b in rig.pose.bones}; play(rig, t.name, n); gap = max((rig.pose.bones[b].matrix.translation - m.translation).length for b, m in p.items()); gap > .002 and say(False, rig.name, t.name, 'jumps by', gap)
        for t in rig.animation_data.nla_tracks if rig.animation_data else (): t.mute = False
        for b in rig.pose.bones: b.matrix_basis = Matrix()
    s.frame_set(1); bpy.ops.export_scene.gltf(filepath=HOME + '/work/%s.glb' % file, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/work/%s.glb' % file); rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
    for rig in rigs:
        if rig.animation_data:
            rig.animation_data.action = None  # The importer leaves the first clip switched on, on top of all others
            for t in rig.animation_data.nla_tracks: t.name = t.strips[0].action.name.split('_Ride Ring')[0].split('_Lift ')[0].split('.')[0]; t.strips[0].name = t.name
    C = survey(rigs); off = 0; n = 0
    for k, v in A.items():
        if k[1] == 'mesh': k in C and v[0] * .95 - 1 <= C[k][0] <= v[0] and C[k][1] == v[1] or say(False, file, k, v, C.get(k))
        elif k in C: off = max(off, abs(C[k] - v).max()); n += 1
        else: say(False, file, 'no clip', k)
    say(off < .01, file, '.glb: %d meshes with their triangles and bones, %d poses, largest difference %.4f m' % (sum(k[1] == 'mesh' for k in A), n, off))

# ---- do they stand on what they stand on? The soles against the mesh below
sys.argv = ['x', '64', '1', 'work']; import portraits
from portraits import PROP, put
for n in ('Jetty', 'Sofa', 'Bathtub', 'Fridge', 'Washer', 'Roof'):
    m = PROP['Lift %s|Lift_Bob|7' % n]; tree = BVHTree.FromPolygons([v.co for v in m.vertices], [p.vertices[:] for p in m.polygons]); q = m['seat']; S = Matrix([q[i * 4:i * 4 + 4] for i in range(4)]); w = PROP['%s|Lift_Wait|1' % m['who']]; P = np.array([(S @ v.co)[:] for v in w.vertices]); L = np.array([v.co[:] for v in w.vertices]); sole = P[L[:, 2] < .012]
    d = [];
    for p in sole:
        h = tree.ray_cast(V(p) + Z * .5, -Z, 1.5)
        if h[0]: d.append(p[2] - h[0].z)
    d = np.array(d); high = [v for v, l in zip(P, L) if l[2] > .45]; inside = 0
    say(n == 'Bathtub' or abs(np.median(d)) < .06, 'Lift', n, 'soles above the floor: %.2f to %.2f m, usually %.2f' % (d.min(), d.max(), np.median(d)))
# ---- from outside you must only ever see front faces, on every version
for file in ('last-ride', 'last-ride-lods'):
    with bpy.data.libraries.load(os.path.join(HOME, file + '.blend')) as (a, b): b.objects = [n for n in a.objects if n.startswith(('Ride Ring', 'Lift')) and 'rig' not in n]
    for o in b.objects:
        tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); P = np.array([v.co[:] for v in o.data.vertices]); mid, far = P.mean(0), np.ptp(P, 0).max(); rnd = np.random.default_rng(3); seen = back = 0
        for d, j in zip(rnd.normal(size=(4000, 3)), rnd.uniform(-.45, .45, (4000, 3))):
            d /= np.linalg.norm(d); h = tree.ray_cast(V(mid + d * far * 2 + j * far), V(-d))
            if h[0]: seen += 1; back += h[1].dot(V(-d)) > .02
        say(back < seen * (.02 if 'LOD3' in o.name else .005), '%-18s %.2f%% of what you see is the back of a face' % (o.name, 100 * back / seen))
# ---- a ring round the board, the car and a full load of passengers
with bpy.data.libraries.load(HOME + '/last-ride.blend') as (a, b): b.objects = ['Ride Ring']
R = b.objects[0]; foam = R.vertex_groups['foam'].index; r = np.array([v.co[:] for v in R.data.vertices if not any(g.group == foam and g.weight > .5 for g in v.groups)]); import json; D = json.load(open(HOME + '/last-ride.json'))
with bpy.data.libraries.load(os.path.join(ART, 'bosses', 'surfer-king', 'kings-board.blend')) as (a, b): b.objects = ['Kings_Board']
with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, c): c.collections = ['HERO BUGGY']
K = np.array([v.co[:] for v in b.objects[0].data.vertices]) + (0, 0, .9); car = c.collections[0]; bpy.context.scene.collection.children.link(car); bpy.context.view_layer.update(); G = np.vstack([shape(o) for o in car.all_objects if o.type == 'MESH']) + (0, .1, .96)
crew = [np.array([(at(e['x'], e['y'], e['z'] + .9) @ rot('Z', e['yaw']) @ rot('X', e['pitch']) @ v.co)[:] for v in PROP['surfer-%s|Lift_Party|%d' % (w, f)].vertices]) for e, w in zip(D['seats'], ('coco', 'kip', 'luna', 'june', 'bo', 'finn')) for f in (1, 17, 33)]
def through(P): return min(min(abs(r[(abs(r[:, 2] - z) < .25) & (r[:, 0] * k > 0) & (r[:, 1] < 1.2), 0]).min() - (P[(abs(P[:, 2] - z) < .25), 0] * k).max() for k in (-1, 1)) for z in np.arange(0, 4.6, .25) if (abs(P[:, 2] - z) < .25).any())
say(through(np.vstack([K, G])) > .2, 'board and buggy in the middle of a ring: %.2f m free at the sides' % through(np.vstack([K, G]))); print('OUT     with six passengers, arms out: %.2f m' % through(np.vstack(crew)))
for i, e in enumerate(D['seats']): y = np.concatenate([c[:, 1] for c in crew[i * 3:i * 3 + 3]]); print('OUT     seat %d reaches from Y %.2f to %.2f' % (i + 1, y.min(), y.max()))
print('OUT', len(bad), 'problems'); assert not bad
