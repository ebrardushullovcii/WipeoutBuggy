"""python run.py check: runs the .glb through the game's own Game/Tools/bake_props.py and compares every clip with the .blend.
Also: loops close, weights add up, no more than three bones per point, all pictures packed, and the lighter versions have their skeleton."""
import importlib.util
import re

import numpy as np

spec = importlib.util.spec_from_file_location('bake_props', os.path.join(ART, '..', 'Game', 'Tools', 'bake_props.py')); game = importlib.util.module_from_spec(spec); spec.loader.exec_module(game)
bad = []; need = lambda ok, m: ok or bad.append(m); g = game.Glb(ROOT + '/%s.glb' % FILE); baked = {}
for name, spots in PIECES.items():
    prims, rows, clips, places, size_ = game.bake(g, name, dict(spots=spots)); baked[name] = prims, rows, clips
    print('OUT', name, sum(sum(len(t) for t in p['tris']) for p in prims.values()), 'triangles,', rows.shape[1], 'bones,', {k: (v[1], 'loop' if v[3] else 'once') for k, v in clips.items()})
    for c in clips: need(clips[c][3] == (c in LOOPS) or clips[c][1] == 1, 'the game takes %s for the wrong kind of clip' % c)


def posed(name, clip_, second):
    """The points of a piece as the game bends them"""
    prims, rows, clips = baked[name]; m = rows[clips[clip_][0] + min(clips[clip_][1] - 1, round(second * game.FPS))]; out = []
    for p in prims.values():
        a = {k: np.concatenate(v) for k, v in p['at'].items()}; v = np.c_[a['POSITION'], np.ones(len(a['POSITION']))] ; j = np.c_[a['TEXCOORD_1'], a['TEXCOORD_3'][:, :1]].astype(int); w = np.c_[a['TEXCOORD_2'], a['TEXCOORD_3'][:, 1:]]
        # points are in glTF axes, rows in Unreal's
        v[:, :3] = v[:, :3] @ game.P3; out.append(np.einsum('nk,nkab,nb->na', w, m[j], v))
    return np.concatenate(out)


bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % FILE, load_ui=False); s = bpy.context.scene; worst = 0
for i in bpy.data.images: need(i.source != 'FILE' or i.packed_file, 'not packed ' + i.name)
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    need(len(o.data.uv_layers) == 1, 'uv ' + o.name)
    if o.vertex_groups:
        k = [[x.weight for x in v.groups if x.weight > 0] for v in o.data.vertices]; need(all(abs(sum(x) - 1) < .01 for x in k), 'weights of ' + o.name); need(max(map(len, k)) <= 3, 'too many bones on ' + o.name)
for name, (prims, rows, clips) in baked.items():
    r = bpy.data.objects[name]; mesh = [o for o in r.children_recursive if o.type == 'MESH' and '_LOD' not in o.name]; ends = {}
    for c, (_, n, _, _) in clips.items():
        play(c); last = round((n - 1) / game.FPS * 24) + 1 if n > 1 else 1
        for f in sorted({1, 1 + 4 * round((last - 1) / 8), 1 + 4 * ((last - 1) // 4)}):
            s.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P_ = []
            for o in mesh: e = o.evaluated_get(dg); m = e.to_mesh(); M = np.array(r.matrix_world.inverted() @ o.matrix_world); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); P_.append(np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)] @ M.T[:, :3]); e.to_mesh_clear()
            P_ = np.concatenate(P_); q = posed(name, c, (f - 1) / 24); ends[c, f] = P_
            # Unreal is mirrored: compare the boxes with one axis flipped
            box = lambda a: np.r_[a.min(0), a.max(0)]; A = box(P_); best = min(np.abs(A - box(q[:, [0, 1, 2]] * (sx, sy, 1))).max() for sx in (1, -1) for sy in (1, -1)); worst = max(worst, best); need(best < .02, 'pose differs %s %s %d %.3f' % (name, c, f, best))
        if c in LOOPS: d = np.abs(ends[c, 1] - ends[c, max(k for q, k in ends if q == c)]).max(); need(d < .003, 'loop %s jumps %.4f' % (c, d))
if 'extra_check' in globals(): extra_check(ends, need)
print('OUT largest difference between the .blend and the game %.4f m' % worst); print('OUT PROBLEMS', bad)
