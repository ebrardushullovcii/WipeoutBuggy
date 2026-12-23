"""Checks the finished files: python check.py
Both files go through a GLB and are compared with themselves. Then: do the clips join, do his feet stay on the boards, does the paper close the road and get out of the way, is the booth off the road, do you only see front faces."""
import json
from base import *
sys.path.insert(0, os.path.dirname(HOME)); from faces import backs
import guard, wake, barrier
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0)
bad = []
def say(ok, *t): print('OUT', 'ok ' if ok else 'BAD', *t); ok or bad.append(t)
def shape(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def box(v): return np.r_[v.min(0), v.max(0)]
def load(f): bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, f), load_ui=False)
def survey(rigs):
    out = {}
    for rig in rigs:
        kids = [o for o in rig.children if o.type == 'MESH']; name = lambda o: o.name.split('.')[0]
        for o in kids: out[name(o), 'mesh'] = (tris(o), len(rig.data.bones))
        for t in list(rig.animation_data.nla_tracks) if rig.animation_data else []:
            n = int(t.strips[0].action.frame_range[1])
            for f in range(1, n + 1, 15): play(rig, t.name, f); [out.__setitem__((name(o), t.name, f), box(shape(o))) for o in kids]
    return out


for file in ('toll-booth', 'toll-booth-lods'):
    load(file + '.blend'); s = bpy.context.scene; rigs = [o for o in s.objects if o.type == 'ARMATURE']; say(len(bpy.data.fonts) + len(bpy.data.libraries) == 0 and not any(HOME in str(i.filepath) for i in bpy.data.images), file, 'no fonts, no links, no private paths')
    for o in s.objects: o.hide_set(False); o.hide_viewport = False
    A = survey(rigs)
    if file == 'toll-booth':
        B, Q = (next(r for r in rigs if r.name.startswith(n)) for n in ('Toll Booth', 'Toll Paper')); P = lambda rig, c, f: (play(rig, c, f), {q.name: q.matrix.copy() for q in rig.pose.bones})[1]
        far = lambda x, y: max([(x[k].translation - y[k].translation).length + x[k].to_quaternion().rotation_difference(y[k].to_quaternion()).angle for k in x if min(x[k].to_scale().length, y[k].to_scale().length) > .1] + [abs(x[k].to_scale().length - y[k].to_scale().length) for k in x])
        for rig, a, f, c, g, much in ((B, 'Toll_Sleep', 1, 'Toll_Sleep', wake.SLEEP, .01), (B, 'Toll_Sleep', 1, 'Toll_Wake', wake.WAKE, .06), (Q, 'Toll_Paper', 1, 'Toll_Paper', 61, .01), (Q, 'Toll_Paper_Torn', 1, 'Toll_Paper_Torn', 61, .01), (Q, 'Toll_Paper_Burst', 61, 'Toll_Paper_Torn', 1, .06)): d = far(P(rig, a, f), P(rig, c, g)); say(d < much, '%s frame %d meets %s frame %d: %.3f' % (a, f, c, g, d))
        o = next(q for q in B.children); G = {g.index: g.name for g in o.vertex_groups}; part = np.array([G[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]); low = 9; jump = 0; last = None
        for f in range(1, wake.WAKE + 1, 2):
            play(B, 'Toll_Wake', f); v = shape(o); low = min(low, v[np.char.startswith(part, 'foot')][:, 2].min() - DECK); h = v[part == 'head'].mean(0); last is not None and (jump := max(jump, np.linalg.norm(h - last))); last = h
        say(low > -.06, 'his feet: %.2f m from the boards at the lowest' % low); say(jump < 1.2, 'his head never moves more than %.2f m in two frames' % jump)
        play(Q, 'Toll_Paper', 1); o = next(q for q in Q.children); v = shape(o) - np.array(Q.location); D = json.load(open(HOME + '/toll-booth.json')); w = float(R.width(STATION)); say(barrier.HALF > w, 'the paper is %.1f m wide, the road %.1f m' % (2 * barrier.HALF, 2 * w)); lane = []
        for f in range(1, 62, 3): play(Q, 'Toll_Paper_Burst', f); v = shape(o) - np.array(Q.location); lane.append((f, int(((abs(v[:, 0]) < 2.5) & (v[:, 2] - v[:, 1] * barrier.SLOPE > .3) & (v[:, 2] - v[:, 1] * barrier.SLOPE < 5)).sum())))
        say(all(n < 40 for f, n in lane if f > 13), 'points of paper in front of the driver, by frame:', lane[:8])
        for r in rigs:
            for t in r.animation_data.nla_tracks: t.mute = False
    for r in rigs:
        for b in r.pose.bones: b.matrix_basis = Matrix()
    s.frame_set(1); bpy.ops.export_scene.gltf(filepath=HOME + '/work/%s.glb' % file, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/work/%s.glb' % file); rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
    for q in rigs:
        if q.animation_data:
            q.animation_data.action = None
            for t in q.animation_data.nla_tracks: t.name = max((c for c in ('Toll_Sleep', 'Toll_Wake', 'Toll_Paper', 'Toll_Paper_Burst', 'Toll_Paper_Torn') if t.strips[0].action.name.startswith(c)), key=len); t.strips[0].name = t.name
    C = survey(rigs); off = n = 0
    for k, v in A.items():
        if k[1] == 'mesh': k in C and v[0] * .92 - 1 <= C[k][0] <= v[0] and C[k][1] == v[1] or say(False, file, k, v, C.get(k))
        elif k in C: off = max(off, abs(C[k] - v).max()); n += 1
        else: say(False, file, 'no clip', k)
    say(off < .02, file, '.glb: %d poses, largest difference %.4f m' % (n, off))
# ---- in the race: does the booth stand clear of the road, and on the ground
bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE, 'race-canyon.blend'), load_ui=False); dg = bpy.context.evaluated_depsgraph_get(); p = D['booth']; M = Matrix.Translation((p['x'], p['y'], p['z'])) @ rot('Z', p['yaw']); A_ = np.arange(1800, 1860, .25); L = np.array([[float(q) for q in R.line(a)[:2]] for a in A_]); W = np.array([float(R.width(a)) for a in A_]); gap = []; feet = []
for x in (-3.6, 0, 3.6):
    for y in (-2.6, 2.6): q = M @ V((x, y, 0)); away = np.hypot(*(L - np.array(q[:2])).T); gap.append(away.min() - W[away.argmin()]); h = bpy.context.scene.ray_cast(dg, V((q.x, q.y, 90)), -Z); feet.append(h[1].z - q.z)
say(min(gap) > .6, 'the booth stands %.1f m beside the road' % min(gap)); say(max(feet) < DECK - .2 and min(feet) > DECK - 3.35, 'the ground under its corners is %.2f to %.2f m from its origin, its legs reach from %.2f to %.2f' % (min(feet), max(feet), DECK - 3.35, DECK))
for file in ('toll-booth', 'toll-booth-lods'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(HOME, file + '.blend')) as (a, b): b.objects = [n for n in a.objects if 'rig' not in n and n != 'Sun']
    for o in b.objects: much, who = backs(o); say(much < (4 if 'LOD' in o.name else 1.5), '%-24s %.1f%% of what you see is the back of a face' % (o.name, much), who)
print('OUT', len(bad), 'problems'); assert not bad
