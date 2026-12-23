"""Compares a finished desert enemy with its coast version, then loads its GLB files fresh and compares those too. blender -b -P check.py -- small-surfer
The game swaps these for the coast's, so skeleton, clips, mesh names and limits have to be the same."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coast
from kit import *
n = sys.argv[sys.argv.index('--') + 1]; big = n == 'tower-breaker'; bad = []; old = os.path.join(coast.ART, 'surfers', 'animated', n + '.blend') if big else os.path.join(coast.COAST, n + '.blend')
def need(ok, *what):
    print('ok ' if ok else 'BAD', *what, flush=True)
    if not ok: bad.append(what)
def play(arm, clip, f):
    if arm.animation_data.nla_tracks: use(arm, clip, f); return
    a = next(a for a in bpy.data.actions if a.name.split('_' + n)[0] == clip); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(round(a.frame_range[0]) + f - 1); bpy.context.view_layer.update()
def box(ob): ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(ev.data.vertices) * 3, np.float32); ev.data.vertices.foreach_get('co', a); m = np.array(ev.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; return np.r_[a.min(0), a.max(0)]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=path); arm = bpy.data.objects[n]; L = sorted((o for o in bpy.data.objects if '_LOD' in o.name), key=lambda o: o.name); t = arm.animation_data.nla_tracks; clips = {q.name: int(q.strips[0].frame_end) for q in t} if len(t) else {a.name: int(a.frame_range[1]) for a in bpy.data.actions}
    for o in L: o.hide_set(False)
    d = dict(bones={b.name: (b.parent.name if b.parent else '', np.array(b.matrix_local)) for b in arm.data.bones}, clips=clips, tris=[tri_count(o) for o in L], names=[o.name for o in L], pose={}, sizes=sorted(tuple(i.size) for i in bpy.data.images if i.packed_file and i.size[0]))
    for c, e in clips.items():
        for b in arm.pose.bones: b.matrix_basis.identity()
        for f in range(1, e + 1): play(arm, c, f); d['pose'][c, f] = np.array([b.matrix for b in arm.pose.bones])
    return d, arm, L
was, *_ = read(old); now, A, L = read(os.path.join(ROOT, n + '-desert.blend'))
need(list(was['bones']) == list(now['bones']) and all(was['bones'][b][0] == now['bones'][b][0] and np.abs(was['bones'][b][1] - now['bones'][b][1]).max() < 1e-6 for b in was['bones']), len(now['bones']), 'bones, same names, parents and places')
need(was['clips'] == now['clips'], 'clips', {c: e - 1 for c, e in now['clips'].items()}); need(was['names'] == now['names'], 'mesh names', now['names']); need(all(a <= b for a, b in zip(now['tris'], was['tris'])), 'triangles', now['tris'], 'coast', was['tris'])
need(max(np.abs(was['pose'][k] - now['pose'][k]).max() for k in was['pose']) < 1e-5, len(was['pose']), 'frames, every bone where it is on the coast')
W = [[g.weight for g in v.groups if g.weight > 0] for o in L for v in o.data.vertices]; need(max(map(len, W)) <= 4 and min(map(sum, W)) > .99, 'at most', max(map(len, W)), 'bones per vertex'); need(len({m.name for o in L for m in o.data.materials}) == 1, 'one material')
im = [i for i in bpy.data.images if i.type == 'IMAGE' and i.size[0]]; need(all(i.packed_file for i in im), 'pictures packed', [(i.name, tuple(i.size), i.filepath) for i in im]); U = [t.uv for o in L for t in o.data.uv_layers.active.data]; need(all(-.001 <= q <= 1.001 for u in U for q in u), 'UVs inside the picture')
ref = {}; T = now['tris']; bones = sorted(now['bones'])
for c, e in now['clips'].items():
    for b in A.pose.bones: b.matrix_basis.identity()
    for f in sorted({1, 1 + e // 3, 1 + 2 * e // 3, e}): play(A, c, f); ref[c, f] = box(L[0])
for i in range(1 if big else 3):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; p = os.path.join(ROOT, n + '-desert' + ('' if not i else '-lod%d' % i) + '.glb'); bpy.ops.import_scene.gltf(filepath=p); A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); M = sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()), key=lambda o: o.name); F = os.path.basename(p)
    need([tri_count(o) for o in M] == (T if big else [T[i]]) and sorted(b.name for b in A.data.bones) == bones and len({m.name for o in M for m in o.data.materials}) == 1, F, 'triangles, bones and material', os.path.getsize(p) // 1024, 'KB', [tuple(q.size) for q in bpy.data.images if q.type == 'IMAGE' and q.size[0]])
    if i: continue
    if big: A.animation_data.use_nla = False; [A.animation_data.nla_tracks.remove(t) for t in list(A.animation_data.nla_tracks)]; got = {a.name.split('_' + n)[0] for a in bpy.data.actions}
    else: A.animation_data.action = None; got = {t.name for t in A.animation_data.nla_tracks}; start = {t.name: t.strips[0].frame_start for t in A.animation_data.nla_tracks}
    need(got == set(now['clips']), F, 'has every clip'); worst = 0
    for (c, f), r in ref.items(): play(A, c, f if big else f - 1 + start[c]); worst = max(worst, float(np.abs(box(M[0]) - r).max()))
    need(worst < .01, F, 'poses, worst difference %.4f m' % worst)
print('CHECK', n, 'FAILED' if bad else 'PASSED')
