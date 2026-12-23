"""Turns the finds into finished files. blender -b -P package.py -- golden-duck [size]
Bakes one shared set of pictures per file, makes two lighter versions, one bone per part, all clips, then saves ../<file>.blend and writes ../<file>/*.glb."""
import os, sys, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import base, export
FILES = {      # module, picture size, how much bigger things are while baking (so scratches fit their size), room on the picture for single parts
    'golden-duck': ('duck', 2048, 2.2, dict(Duck_Head=2.2, Duck_Body=1.5, Duck_Beak=2, Duck_Crown=1.6, Duck_Tag=4, Nest_Board=2.4, Pond_Board=2.2, Pond_Edge=.5, Pond_Water=.3, Nest_Base=.8)),
    'wheel-of-misfortune': ('wheel', 4096, 1, dict(Wheel_Face=1.7, Wheel_Jaw=1.6, Wheel_Wheel=1.3, Wheel_Base=.55, Wheel_Turntable=.8, Wheel_Glove=1.4)),
    'sandcastle': ('castle', 4096, 1, dict(Hill_Hill=.62, Tower_Low=1.1, Tower_High=1.2, Crown_Crown=1.6)),
    'leap-of-shame': ('leap', 4096, 1, dict(Gull_Head=4.5, Gull_Beak=4, Gull_Body=3.5, Gull_Wing_L=3, Gull_Wing_R=3, Gull_Tip_L=3, Gull_Tip_R=3, Gull_Feet=3, Gull_Lid_L=4, Gull_Lid_R=4)),
    'shopping-cart': ('cart', 4096, 1.2, dict(Cart_Cockpit=.8, Cart_Handle=2.2, Cart_Flyer=2.6, **{'Receipt_Paper_%02d' % i: 2 for i in range(1, 11)})),
    'gnorman': ('gnome', 2048, 3.2, dict(Gnorman_Head=2, Gnorman_Hat=1.2, Gnorman_Base=.7, Gnorman_Sign=1.6))}
LOOSE = {'Cart', 'Racks', 'Bricks', 'Pole'}      # driven by the game part by part, like the other cars. No skeleton
LIGHT = (.36, .11)


def scale_all(k):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.data.transform(Matrix.Diagonal((k, k, k, 1)))
        elif o.name.startswith('PROJ_'): o.matrix_basis = Matrix.Diagonal((k, k, k, 1)) @ o.matrix_basis
    bpy.context.view_layer.update()
def lighter(o, k):
    n = tri_count(o)
    if n < 40: return
    if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(k, 24 / n); d.use_collapse_triangulate = True; bake_mods(o)
def copy(o, name): q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; bpy.context.scene.collection.objects.link(q); return q
def skeleton(f):
    d = bpy.data.armatures.new(f.name + '_Rig'); a = bpy.data.objects.new(f.name, d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    r = d.edit_bones.new('Root'); r.head, r.tail = (0, 0, 0), (0, .2, 0)
    for n, p in f.parts.items(): b = d.edit_bones.new(n); b.head = (0, 0, 0); b.tail = (0, .12, 0); m = Matrix([list(p['B'][i]) + [p['at'][i]] for i in range(3)] + [[0, 0, 0, 1]]); b.matrix = m; b.parent = r; b.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT'); d.display_type = 'STICK'
    for b in a.pose.bones: b.rotation_mode = 'QUATERNION'
    return a
def skin(f, arm, lod):
    obs = []
    for n, p in f.parts.items():
        o = copy(p['ob'], 'tmp_' + n)
        if lod: lighter(o, LIGHT[lod - 1])
        o.vertex_groups.clear(); o.vertex_groups.new(name=n).add(range(len(o.data.vertices)), 1, 'REPLACE'); obs.append(o)
    o = join('%s_LOD%d' % (f.name, lod), obs); o.parent = arm; o.modifiers.new('Rig', 'ARMATURE').object = arm; return o
def clips(f, arm, C):
    rest = {n: arm.data.bones[n].matrix_local.copy() for n in f.parts}; arm.animation_data_create()
    for name, c in C.items():
        act = bpy.data.actions.new('%s_%s' % (f.name, name)); arm.animation_data.action = act; keys = {}; last = {}
        for i in range(c.frames + 1):
            for n, m in f.solve(c.fn(min(i / FPS, c.seconds) if not c.loop else i / FPS)).items():
                l, q, s = (rest[n].inverted() @ Matrix([list(r) for r in m]) @ rest[n]).decompose()
                if n in last and last[n].dot(q) < 0: q.negate()
                last[n] = q; k = keys.setdefault(n, []); k.append((*l, *q, *s))
        for n, k in keys.items():      # one key at the start so Blender makes the curves, then all numbers in one go
            b = arm.pose.bones[n]; k = np.array(k, F)
            for path in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(path, frame=0, group=n)
        cv = {(q.data_path, q.array_index): q for l in act.layers for s in l.strips for cb in s.channelbags for q in cb.fcurves}
        for n, k in keys.items():
            k = np.array(k, F)
            for path, o, w in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
                for j in range(w):
                    q = cv['pose.bones["%s"].%s' % (n, path), j]; v = k[:, o + j]; still = np.ptp(v) < 1e-6; x = np.arange(len(v), dtype=F); v, x = (v[[0, -1]], x[[0, -1]]) if still else (v, x); q.keyframe_points.add(len(v) - len(q.keyframe_points)); q.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); q.keyframe_points.foreach_set('interpolation', [1] * len(v)); q.update()
        arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = name; s = t.strips.new(name, 0, act); t.mute = True
        for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)
        print('RESULT clip', f.name, name, c.seconds, 's', flush=True)


def main(file, size=0):
    t0 = time.time(); reset(); forget(); mod, px, k, room = FILES[file]; px = size or px; mod = __import__(mod); fs = [fn() for fn in mod.FINDS.values()]; obs = [p['ob'] for f in fs for p in f.parts.values()]
    for o in obs: o['texel'] = room.get(o.name, 1)
    print('RESULT built', {f.name: f.tris() for f in fs}, round(time.time() - t0, 1), 's', flush=True); scale_all(k); bake_atlas(file, obs, px, 12); scale_all(1 / k); print('RESULT baked', round(time.time() - t0, 1), 's', flush=True)
    for m in bpy.data.materials:
        if m.name == file + ' | atlas': m.name = file
    for o in [o for o in bpy.data.objects if o.name.startswith('PROJ_')]: bpy.data.objects.remove(o)
    info = {}; x = 0
    for f in fs:
        f.settle(); col = bpy.data.collections.new('find ' + f.name); bpy.context.scene.collection.children.link(col); made = []
        if f.name in LOOSE:
            for lod in (0, 1, 2):
                for n, p in f.parts.items():
                    o = copy(p['ob'], n if not lod else '%s_LOD%d' % (n, lod))
                    if lod: lighter(o, LIGHT[lod - 1])
                    pivot(o, V(p['at'])); o['lod'] = lod; o.hide_render = lod > 0; made.append(o)
        else: arm = skeleton(f); clips(f, arm, getattr(mod, 'CLIPS', {}).get(f.name, {})); made = [arm] + [skin(f, arm, lod) for lod in (0, 1, 2)]; [setattr(o, 'hide_render', i > 1) for i, o in enumerate(made)]
        for o in made:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        ms = [o for o in made if o.type == 'MESH']; info[f.name] = dict(triangles=[sum(tri_count(o) for o in ms if (o.name.endswith('_LOD%d' % l) or (l == 0 and '_LOD' not in o.name))) for l in (0, 1, 2)], clips={n: dict(seconds=c.seconds, loop=c.loop, about=c.about) for n, c in getattr(mod, 'CLIPS', {}).get(f.name, {}).items()}, parts=len(f.parts))
        for p in f.parts.values(): bpy.data.objects.remove(p['ob'])
        bpy.data.collections.remove(f.col); print('RESULT', f.name, info[f.name]['triangles'], flush=True)
    for im in bpy.data.images:
        if im.packed_file: im.filepath_raw = '//' + im.name + '.png'; [setattr(q, 'filepath', im.filepath_raw) for q in im.packed_files]
    for o in bpy.data.objects:
        if '_LOD1' in o.name or '_LOD2' in o.name: o.hide_set(True)
    bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; s = bpy.context.scene; s.frame_start, s.frame_end = 0, 372; s.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, file + '.blend'), compress=True); json.dump(info, open(os.path.join(ROOT, 'work', file + '.json'), 'w'), indent=1); print('RESULT saved', file, round(os.path.getsize(os.path.join(ROOT, file + '.blend')) / 1e6, 1), 'MB', round(time.time() - t0, 1), 's', flush=True); export.run(file)


if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:]; main(a[0], int(a[1]) if len(a) > 1 else 0)
