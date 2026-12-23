"""python check.py          loads both files, writes them as .glb into work/, loads those again and compares"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
CLIPS = dict(Tick=(60, 1), Entrance=(120, 0), Door=(21, 0), Cuckoo=(24, 1), Door_Shut=(15, 0), Backfire=(60, 0), Boot=(54, 0), Midnight=(150, 0), Attack=(60, 0), Stopped=(60, 1), Stunned=(60, 1), Wipeout=(200, 0), Souvenir=(120, 1), Wash=(64, 1), Refuse=(90, 0), Wrestled=(150, 0)); BACK = ('Tick', 'Backfire', 'Boot', 'Midnight', 'Attack', 'Refuse', 'Wrestled', 'Souvenir', 'Wash', 'Door_Shut'); bad = []
def ok(c, t): print('ok  ' if c else 'BAD ', t); c or bad.append(t)
def rig(): return next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
def use(A, n, f):
    A.animation_data.action = None
    for t in A.animation_data.nla_tracks: t.mute = t.name != n
    A.update_tag(); bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()
def bones(A): return np.array([[list(r) for r in A.matrix_world @ b.matrix] for b in sorted(A.pose.bones, key=lambda b: b.name)])
def points(n):
    o = D.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m = o.to_mesh(); p = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', p); M = np.array(o.matrix_world); return p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def look():
    A = rig(); r = {}
    for n in CLIPS:
        for f in (1, CLIPS[n][0] // 3, CLIPS[n][0]): use(A, n, f); r[n, f] = np.array([[x for b in (points('CK_S%s_Body_LOD0' % ('3' if n == 'Wipeout' else '0')),) for q in (b.min(0), b.max(0)) for x in q]])
    return r
def tris(): return {o.name: tri_count(o) for o in bpy.context.scene.objects if o.type == 'MESH' and (o.name.startswith(('CK_S', 'Klaus_')))}
def glb(p): bpy.context.view_layer; [(setattr(o, 'hide_viewport', False), o.hide_set(False)) for o in bpy.context.scene.objects]; bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True, export_rest_position_armature=True, export_yup=True, export_image_format='AUTO')
def back(p): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=p)


bpy.ops.wm.open_mainfile(filepath=ROOT + '/cuckoo-klaus.blend'); A = rig(); S = bpy.context.scene; bo = sorted(b.name for b in A.data.bones); t0 = tris(); print(t0)
ok(len(bo) <= 45, '%d bones' % len(bo)); ok({t.name for t in A.animation_data.nla_tracks} == set(CLIPS), '16 clips'); ok(all(o.data.uv_layers and len(o.data.materials) == 1 for o in S.objects if o.type == 'MESH'), 'one material each'); ok(all(i.packed_file and max(i.size) <= 2048 for i in D.images if i.users and i.type == 'IMAGE'), 'pictures packed: %s' % [(i.name, tuple(i.size)) for i in D.images if i.type == 'IMAGE'])
w = [len([g for g in v.groups if g.weight > 0]) for o in S.objects if o.type == 'MESH' for v in o.data.vertices]; ok(max(w) <= 3 and min(w) >= 1, 'bones per vertex %d to %d' % (min(w), max(w)))
use(A, 'Tick', 1); T1 = bones(A); LOW = {}
for n, (l, loop) in CLIPS.items():
    a_ = A.animation_data.nla_tracks[n].strips[0].action; ok(int(a_.frame_range[1]) == l + loop, '%s %d frames' % (n, a_.frame_range[1])); use(A, n, 1); a0 = bones(A); use(A, n, l + loop); a1 = bones(A)
    if loop: ok(np.abs(a0 - a1).max() < 1e-4, '%s closes' % n)
    if n in BACK: ok(np.abs(a1 - T1).max() < 2e-3, '%s ends on Tick frame 1, off by %.4f' % (n, np.abs(a1 - T1).max()))
for n in ('Tick', 'Boot', 'Attack', 'Stunned', 'Backfire'):
    q = []
    for f in range(1, CLIPS[n][0], 5): use(A, n, f); q.append(points('CK_S0_Body_LOD0')[:, 2].min())
    print('   lowest point in', n, round(min(q), 2), 'to', round(max(q), 2))
ob = D.objects['CK_S0_Body_LOD0']; names = {g.index: g.name for g in ob.vertex_groups}; own = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in ob.data.vertices]); c = np.isin(own, ['case']); gaps = []
for f in range(1, 31, 3):
    use(A, 'Tick', f); p = points('CK_S0_Body_LOD0'); l = p[np.isin(own, ['boot.L', 'calf.L', 'thigh.L'])]; r = p[np.isin(own, ['boot.R', 'calf.R', 'thigh.R'])]; gaps.append((l[l[:, 2] < 3.4][:, 0].min() - r[r[:, 2] < 3.4][:, 0].max(), p[c][:, 2].min(), p[own == 'pendulum'][:, 2].min()))
print('   between the legs %.2f m, under the house %.2f to %.2f m, under the heart %.2f m' % (min(g[0] for g in gaps), min(g[1] for g in gaps), max(g[1] for g in gaps), min(g[2] for g in gaps)))
use(A, 'Tick', 1); p = points('CK_S0_Body_LOD0'); print('   size', (p.max(0) - p.min(0)).round(2), 'from', p.min(0).round(2)); u = [(e.name, tuple(round(x, 2) for x in e.matrix_world.translation), e.parent_bone) for e in S.objects if e.type == 'EMPTY']; print('   points in Tick 1', u)
L0 = look(); glb(WORK + '/check.glb'); print('   GLB', os.path.getsize(WORK + '/check.glb') // 2 ** 20, 'MB'); back(WORK + '/check.glb'); A = rig(); t1 = tris(); ok(t0 == t1, 'triangles come back the same'); ok(sorted(b.name for b in A.data.bones) == bo, 'bones come back'); ok({t.name for t in A.animation_data.nla_tracks} >= set(CLIPS), 'clips come back'); L1 = look(); e = {k: float(np.abs(L0[k] - L1[k]).max()) for k in L0}; ok(max(e.values()) < .02, 'clips play the same, worst %.4f m in %s' % (max(e.values()), max(e, key=e.get)))
ok(all(D.objects.get(n) for n in ('Point_Hat', 'Point_Foam', 'Point_Globe', 'Point_Shirt')), 'four points come back')
bpy.ops.wm.open_mainfile(filepath=ROOT + '/klaus-props.blend'); t0 = tris(); print(t0); [print('  ', o.name, [tuple(round(x, 2) for x in q) for q in (o.bound_box[0], o.bound_box[6])]) for o in bpy.context.scene.objects]; glb(WORK + '/check2.glb'); back(WORK + '/check2.glb'); ok(tris() == t0, 'props come back'); print('BAD', bad) if bad else print('ALL FINE')
