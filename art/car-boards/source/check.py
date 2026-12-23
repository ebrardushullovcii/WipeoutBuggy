"""Everything that can be measured: does every car stand on its board, does nothing touch, do the clips close, does the export match.

python check.py [car]"""
import sys
from common import kit
from kit import *
from common import HOME
import cars
from rig import CLIPS

FILE = os.path.join(HOME, 'car-boards.blend'); WORK = os.path.join(HOME, 'work'); os.makedirs(WORK, exist_ok=True); bad = []


def shape(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); P = [e.matrix_world @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return P, F
def tree(P, F): return BVHTree.FromPolygons(P, F)
def say(ok, *text): print('OK  ' if ok else 'BAD ', *text, flush=True); ok or bad.append(text)


bpy.ops.wm.open_mainfile(filepath=FILE); s = bpy.context.scene
for n in ([sys.argv[1]] if len(sys.argv) > 1 else cars.FILES):
    rig = bpy.data.objects[n + ' board rig']; rig.location = (0, 0, 0); board = bpy.data.objects['Board ' + n]; root, parts = cars.load(n); bpy.context.view_layer.update()
    car = [(o.name, *shape(o)) for o in parts]; car = [c for c in car if c[0] and c[1]]
    play(rig, 'Board_Surf', 1); rest = None
    for clip_, last in CLIPS.items():
        touch = {}
        for f in range(1, last + 1):
            play(rig, clip_, f); b = rig.pose.bones['car']; M = b.matrix @ b.bone.matrix_local.inverted(); T = tree(*shape(board))
            if clip_ == 'Board_Flip_Out' and f < 4 or clip_ == 'Board_Fold_In' and f > 11: continue                                   # small and hidden in the belly
            for name, P, F in car:
                k = len(T.overlap(tree([M @ p + V((0, 0, .02)) for p in P], F)))
                if k: touch.setdefault(name, []).append(f)
            if clip_ == 'Board_Surf' and f == 1:
                for name, P, F in car:
                    if 'Wheel' not in name: continue
                    foot = min(P, key=lambda p: p.z); h = T.ray_cast(M @ (foot + V((0, 0, .1))), V((0, 0, -1))); say(h[0] is not None and abs((M @ foot).z - h[0].z) < .03, n, name, 'stands on the deck, gap', round((M @ foot).z - h[0].z, 3) if h[0] else 'no deck')
                    if name.split('_')[-1] in ('FL', 'FR', 'FrontWheel') or name.startswith('FrontWheel'):
                        lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; c = V([(a + d) / 2 for a, d in zip(lo, hi)])
                        for a in (-30, 30): say(not T.overlap(tree([M @ (about(c, rot('Z', a)) @ p) + V((0, 0, .02)) for p in P], F)), n, name, 'steers', a, 'degrees without touching a wedge')
        say(not touch, n, clip_, 'never touches the car', touch or '')
    def state(c, f): play(rig, c, f); return np.array(shape(board)[0])
    say(np.abs(state('Board_Surf', 1) - state('Board_Surf', CLIPS['Board_Surf'])).max() < 1e-3, n, 'Board_Surf closes')
    a = [state(c, f) for c, f in (('Board_Flip_Out', CLIPS['Board_Flip_Out']), ('Board_Land', 1), ('Board_Land', CLIPS['Board_Land']), ('Board_Fold_In', 1))]; say(max(np.abs(q - a[0]).max() for q in a) < 1e-3, n, 'flip, land and fold share one resting pose')
    d = np.abs(state('Board_Surf', 1) - a[0]).max(); say(d < .15, n, 'from there to the first frame of Board_Surf:', round(float(d), 3), 'm')
    for o in parts + [root]: bpy.data.objects.remove(o)

# export and import again
for file in ('car-boards', 'car-boards-lods'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, file + '.blend')); T = {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH'}; J = {o.name: len(o.data.bones) for o in bpy.data.objects if o.type == 'ARMATURE'}; [o.hide_set(False) for o in bpy.data.objects]
    for r in [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.animation_data]: [setattr(t, 'mute', False) for t in r.animation_data.nla_tracks]
    g = os.path.join(WORK, file + '.glb'); bpy.ops.export_scene.gltf(filepath=g, export_animation_mode='NLA_TRACKS', export_extras=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g)
    N = {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH' and o.name in T}; say(N.keys() == T.keys(), file, 'all', len(T), 'meshes come back'); w = max(T, key=lambda k: abs(T[k] - N.get(k, 0))); say(abs(T[w] - N.get(w, 0)) < 40, file, 'triangles, largest difference', w, T[w], N.get(w))
    say({o.name: len(o.data.bones) for o in bpy.data.objects if o.type == 'ARMATURE'} == J, file, 'bones come back')
    if file == 'car-boards': c = {a.name.split('_' + r)[0] for a in bpy.data.actions for r in ('x',)}; say(all(any(k in q for q in c) for k in CLIPS), file, 'clips', len(bpy.data.actions))
print('ALL GOOD' if not bad else 'PROBLEMS: %d' % len(bad)); sys.exit(bool(bad))
