"""Checks the finished files: python check.py
Both files go through a GLB and are compared with themselves. The GLB leaves out triangles without an area, so a light version may lose a few. Then: do the loops close, do feet slide, does anything go through the ground, is a planted fir where the finished fir would be, does anybody run into the road, a slope that's too steep, or another plant."""
import json
from base import *
import act, fir
sys.path.insert(0, os.path.dirname(HOME)); from faces import backs
R = act.R; bad = []
def say(ok, *t): print('OUT', 'ok ' if ok else 'BAD', *t); ok or bad.append(t)
def shape(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def box(v): return np.r_[v.min(0), v.max(0)]
def load(f): bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, f), load_ui=False)
LOOPS = ('Fir_Sneak', 'Fir_Run', 'Fir_Frozen', 'Fir_Peek')
def survey(rigs):
    out = {}
    for rig in rigs:
        kids = [o for o in rig.children if o.type == 'MESH']; name = lambda o: o.name.split('.')[0]
        for o in kids: out[name(o), 'mesh'] = (tris(o), len(rig.data.bones))
        for t in list(rig.animation_data.nla_tracks) if rig.animation_data else []:
            n = int(t.strips[0].action.frame_range[1])
            for f in (1, n // 3, n // 2, n): play(rig, t.name, f); [out.__setitem__((name(o), t.name, f), box(shape(o))) for o in kids]
    return out


for file in ('sneaking-forest', 'sneaking-forest-lods'):
    load(file + '.blend'); s = bpy.context.scene; rigs = [o for o in s.objects if o.type == 'ARMATURE']; say(len(bpy.data.fonts) + len(bpy.data.libraries) == 0 and not any(HOME in str(i.filepath) for i in bpy.data.images), file, 'no fonts, no links, no private paths')
    for o in s.objects: o.hide_set(False); o.hide_viewport = False
    A = survey(rigs); rig = rigs[0]
    for t in list(rig.animation_data.nla_tracks) if rig.animation_data else []:
        if t.name in LOOPS: n = int(t.strips[0].action.frame_range[1]); play(rig, t.name, 1); a = [b.matrix.copy() for b in rig.pose.bones]; play(rig, t.name, n); g = max((b.matrix.translation - m.translation).length for b, m in zip(rig.pose.bones, a)); say(g < .003, t.name, 'closes')
    if rig.animation_data:                              # feet: what stands on the ground has to go back as fast as the fir goes forward
        for c, n, way in (('Fir_Sneak', SNEAK, SNEAK_WAY), ('Fir_Run', RUN, RUN_WAY)):
            slip = low = 0; last = None
            for f in range(1, n + 2):
                play(rig, c, f); q = {s_: rig.pose.bones['foot.' + s_].matrix @ rig.data.bones['foot.' + s_].matrix_local.inverted() for s_ in 'LR'}; toe = {s_: m @ V(((1 if s_ == 'L' else -1) * WIDE, -.62, 0)) for s_, m in q.items()}; low = min(low, min(t.z for t in toe.values()))
                if last:
                    for s_ in 'LR':
                        if toe[s_].z < .03 and last[s_].z < .03: slip = max(slip, abs((toe[s_].y - last[s_].y) - way / n))
                last = toe
            say(slip < .02 and low > -.03, c, 'feet slide %.3f m per frame at most, lowest toe %.2f' % (slip, low))
        with bpy.data.libraries.load(os.path.join(ART, 'plants-dam', 'Fir.blend')) as (a, b): b.meshes = ['Fir_00_LOD0']
        play(rig, 'Fir_Plant', 31); o = next(q for q in rig.children); v = shape(o) - np.array(rig.location); w = np.array([q.co[:] for q in b.meshes[0].vertices]); from scipy.spatial import cKDTree; d = cKDTree(v).query(w)[0]; say(d.max() < .25, 'a planted fir covers the finished fir, largest gap %.2f m' % d.max())
        for q in rigs:
            for t in q.animation_data.nla_tracks: t.mute = False
    for q in rigs:
        for b in q.pose.bones: b.matrix_basis = Matrix()
    s.frame_set(1); bpy.ops.export_scene.gltf(filepath=HOME + '/work/%s.glb' % file, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/work/%s.glb' % file); rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
    for q in rigs:
        if q.animation_data:
            q.animation_data.action = None
            for t in q.animation_data.nla_tracks: t.name = '_'.join(t.strips[0].action.name.split('.')[0].split('_')[:2]).split(' ')[0]; t.strips[0].name = t.name
    C = survey(rigs); off = n = 0
    for k, v in A.items():
        if k[1] == 'mesh': k in C and v[0] * .92 - 1 <= C[k][0] <= v[0] and C[k][1] == v[1] or say(False, file, k, v, C.get(k))
        elif k in C: off = max(off, abs(C[k] - v).max()); n += 1
        else: say(False, file, 'no clip', k)
    say(off < .02, file, '.glb: %d poses, largest difference %.4f m' % (n, off))

# ---- in the race
bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE, 'race-canyon.blend'), load_ui=False); dg = bpy.context.evaluated_depsgraph_get(); trees = [i.matrix_world.translation.copy() for i in dg.object_instances if i.object.name.startswith(('Fir_', 'Maple', 'Birch'))]; A = np.arange(1540, 1650, .5); L = np.array([[float(q) for q in R.line(a)[:2]] for a in A]); W = np.array([float(R.width(a)) for a in A])
def ground(p): h = bpy.context.scene.ray_cast(dg, V((p.x, p.y, 90)), -Z); return h[1].z, h[4].name
near, steep, tree, on, clash = 99, 0, 99, set(), 99
for speed in (15., 26.4, 36.):
    for t in np.arange(0, 9, .1):
        P = [act.state(i, t, speed)[2] for i in range(len(act.CAST))]
        for i, p in enumerate(P):
            d = np.hypot(*(L - np.array(p[:2])).T); near = min(near, (d - W).min() - 1.2 * act.CAST[i][3]); z, n = ground(p); on.add(n.split('.')[0]); steep = max(steep, g := degrees(atan(max(abs(ground(p + V(q))[0] - z) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)))))); g > 40 and print('OUT     steep', i, round(t, 1), speed, round(g)); tree = min(tree, min((q - p).xy.length for q in trees))
            clash = min([clash] + [(p - q).xy.length / (3.0 * (act.CAST[i][3] + act.CAST[j][3])) for j, q in enumerate(P) if j != i])
say(near > 2.5, 'no foot comes closer to the edge of the road than %.1f m' % near); say(steep < 42, 'steepest ground under a fir: %.0f degrees, on' % steep, on); say(tree > 5, 'nearest other tree: %.1f m' % tree); print('OUT     crowns: distance between two firs is at least %.2f of what they need to not touch' % clash)
for file in ('sneaking-forest', 'sneaking-forest-lods'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(HOME, file + '.blend')) as (a, b): b.objects = [n for n in a.objects if 'rig' not in n and n != 'Sun']
    for o in b.objects: much, who = backs(o); say(much < (4 if 'LOD' in o.name else 1.5), '%-24s %.1f%% of what you see is the back of a face' % (o.name, much), who)
print('OUT', len(bad), 'problems'); assert not bad
