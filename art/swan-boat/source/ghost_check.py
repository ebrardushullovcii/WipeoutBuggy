"""Checks the ghost: ghost_check.py. Loop closes, every corner is held by at most four bones, the GLBs come back whole, and nothing hangs below the ground."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
F = ROOT + '/swan-boat-ghost.blend'; CL = {'Ghost_Appear': 19, 'Ghost_Drift': 49, 'Ghost_Boo': 17, 'Ghost_Vanish': 21}; bad = 0


def say(ok, t):
    global bad; bad += not ok; print('RESULT', 'OK  ' if ok else 'BAD ', t)


def shape(names):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for n in names: e = bpy.data.objects[n].evaluated_get(dg); me = e.data; a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); M = np.array(e.matrix_world); out.append(a @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(out)


bpy.ops.wm.open_mainfile(filepath=F); s = bpy.context.scene; rig = bpy.data.objects['Ghost_SwanBoat_Rig']; ms = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Ghost') and 'LOD' not in o.name]; n0 = [o.name for o in ms]; tri = {o.name: tri_count(o) for o in ms}; print('RESULT', tri, sorted(o.name for o in bpy.data.objects if 'LOD' in o.name))
most = max(sum(g.weight > 1e-4 for g in v.groups) for o in ms for v in o.data.vertices); say(most <= 4, 'at most %d bones on a corner' % most); say(all(sum(g.weight for g in v.groups) > .99 for o in ms if o.vertex_groups for v in o.data.vertices), 'weights add up')
for c, last in CL.items():
    for t in rig.animation_data.nla_tracks: t.mute = t.name != c
    z = []; P = {}
    for f in range(1, last + 1):
        s.frame_set(f); a = shape(n0); z.append(a[:, 2].min())
        if f in (1, last): P[f] = a
    say(min(z) > -.02, '%s lowest corner %.3f m' % (c, min(z)))
    if c == 'Ghost_Drift': say(abs(P[1] - P[last]).max() < .001, 'the loop closes, largest jump %.5f m' % abs(P[1] - P[last]).max()); rest = P[1]
for f in ('', '-lod1', '-lod2'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ROOT + '/swan-boat-ghost%s.glb' % f); q = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Ghost')]; k = sum(tri_count(o) for o in q); say(len(q) == len(n0) and len(bpy.data.actions) >= 4, 'glb%s: %d meshes, %d triangles, clips %s' % (f, len(q), k, sorted(a.name for a in bpy.data.actions)))
print('RESULT ghost', 'PASSED' if not bad else 'FAILED')
