"""Opens the finished files the way the game would and stops at the first thing that's wrong. Prints the table for the README."""
import bpy, os, sys, json, tempfile, numpy as np
from mathutils.kdtree import KDTree
OUT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/..')
CLIPS = {'Rower_Row': (36, True), 'Rower_Bonk': (72, True), 'Rower_Cheer': (40, True), 'Rower_Toss': (40, True), 'Rower_Sit_Up': (90, False), 'Boat_Wave': (48, True), 'Drop_Crown': (54, False), 'Slurp_Loop': (30, True), 'Sand_Spring': (30, True)}
MATS = {'Redwater enamel', 'Redwater drop', 'Redwater foam'}
def tris(me): return sum(len(p.vertices) - 2 for p in me.polygons)
def load(n): bpy.ops.wm.open_mainfile(filepath=f'{OUT}/{n}.blend'); return [o for o in bpy.context.scene.objects if o.type == 'MESH'], [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']


def points(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', a); e.to_mesh_clear(); return a.reshape(-1, 3)


def gap(a, b, name):
    """How far the last picture is from the first. The water column and the spring turn by a third of a circle, so there any point may take another one's place."""
    if name not in ('Slurp_Loop', 'Sand_Spring'): return np.abs(a - b).max()
    t = KDTree(len(b)); [t.insert(q, i) for i, q in enumerate(b)]; t.balance(); return max(t.find(q)[2] for q in a)


def play(rig, name): a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]; return a


table = {}; full = {}
for file in ('the-drop', 'the-drop-light'):
    M, R = load(file); assert not bpy.data.images and not [f for f in bpy.data.fonts], 'a picture or a font is in the file'; assert not bpy.data.libraries
    assert {a.name for a in bpy.data.actions} == {c for c in CLIPS if file == 'the-drop' or c.startswith(('Rower', 'Boat'))}, sorted(a.name for a in bpy.data.actions)
    for o in M:
        me = o.data; assert len(me.materials) == 1 and me.materials[0].name in MATS, (o.name, [m.name for m in me.materials]); assert 'Dye' in me.color_attributes, o.name; assert not me.validate(), o.name
        assert all(abs(s - 1) < 1e-6 for s in o.scale), o.name; table.setdefault(o.name.split('_LOD')[0], []).append(tris(me))
        if o.parent and o.vertex_groups:
            for v in me.vertices: assert len(v.groups) == 1 and abs(v.groups[0].weight - 1) < 1e-4, (o.name, v.index, len(v.groups))
    for r in R:
        assert all(b.name in {g for o in M if o.parent == r for g in o.vertex_groups.keys()} or b.children or b.name in ('root', 'hat', 'head') for b in r.data.bones), r.name
        for t in r.animation_data.nla_tracks[:]:
            n, loop = CLIPS[t.name]; a = play(r, t.name); assert tuple(a.frame_range) == (1, n + 1), (t.name, tuple(a.frame_range)); kids = [o for o in M if o.parent == r]
            bpy.context.scene.frame_set(1); p = {o.name: points(o) for o in kids}; bpy.context.scene.frame_set(n + 1); d = max(gap(points(o), p[o.name], t.name) for o in kids)
            if loop: assert d < .002, (t.name, 'loop is open by', d)
            low = high = 0
            for f in range(1, n + 2, 6): bpy.context.scene.frame_set(f); q = np.vstack([points(o) for o in kids]); assert np.isfinite(q).all(); low = min(low, q[:, 2].min()); high = max(high, q[:, 2].max())
            if file == 'the-drop': print('%-14s %3d frames %s  from %.2f to %.2f m, first and last differ by %.4f' % (t.name, n, 'loop' if loop else 'once', low, high, d))
    # to a GLB, the way it leaves for the game, and back
    p = tempfile.mkdtemp() + '/x.glb'; want = {o.name: tris(o.data) for o in M}
    for r in R: r.animation_data.action = None; [setattr(t, 'mute', False) for t in r.animation_data.nla_tracks]
    bpy.ops.export_scene.gltf(filepath=p, export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_yup=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p)
    got = {o.name: tris(o.data) for o in bpy.context.scene.objects if o.type == 'MESH' and o.name in want}; assert got == want, {k: (want[k], got.get(k)) for k in want if want[k] != got.get(k)}
    names = {a.name.split('.')[0] for a in bpy.data.actions} | {t.name for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks}; assert all(any(c in n for n in names) for c in CLIPS if file == 'the-drop' or c.startswith(('Rower', 'Boat'))), names
    print(file, '%.1f MB,' % (os.path.getsize(f'{OUT}/{file}.blend') / 1e6), len(want), 'meshes; GLB there and back is the same,', '%.1f MB' % (os.path.getsize(p) / 1e6))
J = json.load(open(OUT + '/the-drop.json')); P = np.array(J['river']); d = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); assert d.max() < 4.6 and abs(d.sum() - J['river_length']) < 3, (d.max(), d.sum())
M, R = load('the-drop')
for r in R: r.animation_data.action = None
print()
for o in M: print('| `%s` | %s | %s |' % (o.name, ' x '.join('%.1f' % v for v in o.dimensions), ' / '.join('{:,}'.format(k) for k in table[o.name])))
print('everything is right')
