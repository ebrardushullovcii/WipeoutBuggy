"""Checks the finished files: python check.py
Every file goes through a GLB and is compared with itself. Then: do the clips join without a jump, does the tub fit through the pipe, is there anything on the road, does he sit in the tub, do you only see front faces."""
import json
from base import *
sys.path.insert(0, os.path.dirname(HOME)); from faces import backs
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0)
import tub, rider

bad = []
def say(ok, *t): print('OUT', 'ok ' if ok else 'BAD', *t); ok or bad.append(t)
def shape(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def box(v): return np.r_[v.min(0), v.max(0)]
def load(f): bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, f), load_ui=False)
def survey(rig):
    out = {}; kids = [o for o in rig.children if o.type == 'MESH']; name = lambda o: o.name.split('.')[0]
    for o in kids: out[name(o), 'mesh'] = (tris(o), len(rig.data.bones))
    for t in list(rig.animation_data.nla_tracks) if rig.animation_data else []:
        n = int(t.strips[0].action.frame_range[1])
        for f in range(1, n + 1, 10): play(rig, t.name, f); [out.__setitem__((name(o), t.name, f), box(shape(o))) for o in kids]; out['bones', t.name, f] = np.concatenate([b.matrix.translation[:] for b in rig.pose.bones])
    return out


for file in ('bathtub', 'bathtub-lods', 'surfer-bathtub'):
    load(file + '.blend'); s = bpy.context.scene; rig = next(o for o in s.objects if o.type == 'ARMATURE'); say(len(bpy.data.fonts) + len(bpy.data.libraries) == 0 and not any(HOME in str(i.filepath) for i in bpy.data.images), file, 'no fonts, no links, no private paths')
    for o in s.objects: o.hide_set(False); o.hide_viewport = False
    A = survey(rig); tracks = [t.name for t in rig.animation_data.nla_tracks] if rig.animation_data else []
    if tracks:
        a, b = sorted(tracks)[::-1]; P = lambda c, f: (play(rig, c, f), {q.name: q.matrix.copy() for q in rig.pose.bones})[1]; far = lambda x, y: max((x[k].translation - y[k].translation).length + (x[k].to_quaternion().rotation_difference(y[k].to_quaternion()).angle if x[k].to_scale().length > .1 else 0) for k in x if x[k].to_scale().length > .1 or y[k].to_scale().length > .1)
        say(far(P(b, 1), P(b, 61)) < .003, file, b, 'closes'); say(far(P(a, END), P(b, 1)) < .06, file, a, 'goes over into', b, 'within %.3f' % far(P(a, END), P(b, 1)))
        for t in rig.animation_data.nla_tracks: t.mute = False
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    s.frame_set(1); bpy.ops.export_scene.gltf(filepath=HOME + '/work/%s.glb' % file, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/work/%s.glb' % file); rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
    if rig.animation_data:
        rig.animation_data.action = None
        for t in rig.animation_data.nla_tracks: t.name = next(q for q in tracks if t.strips[0].action.name.startswith(q)); t.strips[0].name = t.name
    C = survey(rig); off = 0; n = 0
    for k, v in A.items():
        if k[1] == 'mesh': k in C and v[0] * .95 - 1 <= C[k][0] <= v[0] and C[k][1] == v[1] or say(False, file, k, v, C.get(k))
        elif k[0] == 'bones' or k not in C: k[0] == 'bones' or say(False, file, 'no clip', k)
        else: off = max(off, abs(C[k] - v).max()); n += 1
    say(off < .02, file, '.glb: %d poses, largest difference %.4f m' % (n, off))

# ---- in the race: the way out of the pipe, the road and the river
load('bathtub.blend'); rig, o = bpy.data.objects['Pipe Tub rig'], bpy.data.objects['Pipe Tub']; G = {g.index: g.name for g in o.vertex_groups}; part = np.array([G[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]); D = json.load(open(HOME + '/bathtub.json')); M = np.array(Matrix.Translation([D['place'][k] for k in 'xyz']) @ rot('Z', D['place']['yaw'])); lip = R.J[2]; t = float(R.line(lip)[2]); e = np.array([cos(t), sin(t)]); O = np.array([float(q) for q in R.line(lip)[:2]])
near, cut = 99., 0.
for f in range(1, END + 1, 2):
    play(rig, 'Tub_Launch', f); v = shape(o); w = v @ M[:3, :3].T + M[:3, 3]; q = w[:, :2] - O; side = q @ [e[1], -e[0]]; body = np.isin(part, ('tub', 'suds', 'duck', 'bundle', 'chute')); near = min(near, -side[w[:, 2] > 30].max())
    b = body & (v[:, 1] > .05) & (np.hypot(v[:, 0], v[:, 2]) > 1.84)
    if f < TOP and tub.flight(f)[4] > .01 and b.any(): cut = max(cut, (np.hypot(v[b, 0], v[b, 2]) - 1.84).max())
say(near > 13, 'nothing comes closer to the middle of the road than %.1f m' % near); say(cut < .02, 'nothing sticks out of the pipe before the mouth (%.2f m)' % cut)
# ---- does he sit in the tub, and not in the taps or the bottom
def inside(clip, f):
    play(rig, 'Tub_' + clip, f); play(arm, 'Tub_Rider_' + clip, f); play(rig, 'Tub_' + clip, f); I = np.array((rig.matrix_world @ rig.pose.bones['tub'].matrix @ rig.data.bones['tub'].matrix_local.inverted()).inverted()); p = shape(kip) @ I[:3, :3].T + I[:3, 3]; return p / SIZE
with bpy.data.libraries.load(HOME + '/surfer-bathtub.blend') as (a, b): b.objects = ['surfer-desert', 'surfer-kip_LOD0']
for q in b.objects: bpy.context.scene.collection.objects.link(q)
arm, kip = b.objects; rider.sit(arm, rig); low = out = 0; walls = np.array([(.22, .52), (.46, .80), (.80, .92), (1.10, .985), (1.24, 1.115)])
for c, f in (('Launch', 30), ('Launch', 50), ('Launch', 70), ('Launch', 97), ('Launch', 120), ('Launch', 151), ('Float', 9), ('Float', 40)):
    p = inside(c, f); low = max(low, (.22 - p[:, 2]).max()); k = np.hypot(p[:, 0] / .95, p[:, 1] / 1.75) - np.interp(p[:, 2], walls[:, 0], walls[:, 1]); b_ = p[:, 2] < 1.1; out = max(out, (k[b_].max() if b_.any() else 0))
say(low < .02 and out < .06, 'he stays inside the tub: %.2f through the bottom, %.2f through the side' % (low, out))
for file in ('bathtub', 'bathtub-lods'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.join(HOME, file + '.blend')) as (a, b): b.objects = [n for n in a.objects if 'rig' not in n and n != 'Sun']
    for o in b.objects: much, who = backs(o); say(much < (4 if 'LOD' in o.name else 1.5), '%-24s %.1f%% of what you see is the back of a face' % (o.name, much), who)
print('OUT', len(bad), 'problems'); assert not bad
