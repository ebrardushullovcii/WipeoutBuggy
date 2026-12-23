"""Every whole frame of every clip against the motorcycle, on the drivers' released meshes.

Hands must touch the bars, both feet the boards. Nothing else may touch the bike, except the seat of the pants and the thighs on the saddle."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from collections import Counter
from mathutils.bvhtree import BVHTree
import numpy as np

STANDS = {'Floats'}   # rises out of the saddle on purpose
HAND = ('hand', 'thumb', 'index', 'crusher', 'nipper', 'fit_palm')
FOOT = ('fit_foot', 'toe', 'fit_toe')
SEAT = ('fit_pelvis', 'fit_front_pelvis', 'pelvis')
THIGH = ('fit_thigh', 'thigh', 'fit_merus', 'merus')
LIMIT = float(os.getenv('POP', 90))   # mm per frame. More would look like a jump

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(os.path.join(ART, 'motorcycle', 'motorcycle.blend')) as (src, dst): dst.objects = src.objects[:]
for ob in dst.objects: s.collection.objects.link(ob)
bpy.context.view_layer.update()
bike = {o.name: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [q.vertices[:] for q in o.data.polygons])
        for o in dst.objects if o.type == 'MESH'}
with bpy.data.libraries.load(os.getenv('CLIPS') or os.path.join(HERE, 'riding-actions.blend')) as (src, dst): dst.actions = src.actions[:]
only = os.getenv('ONLY'); names = only.split(',') if only else list(RIDERS)
bad = 0
for nick in names:
    rig, me = load(nick)
    polys = [q.vertices[:] for q in me.data.polygons]
    owner = [me.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in me.data.vertices]
    for clip in ('Saddle', 'Ride'):
        act = bpy.data.actions[nick + '_' + clip]
        rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
        last = int(act.frame_range.y); gone, wrong, seated, fastest = Counter(), Counter(), 0, (0, '', 0); before = None
        for f in range(1, last + 1):
            s.frame_set(f)
            ob = me.evaluated_get(bpy.context.evaluated_depsgraph_get())
            co = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', co)
            m = np.array(ob.matrix_world); co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            if f == 1: first = co
            if before is not None:
                step = np.linalg.norm(co - before, axis=1); i = int(step.argmax())
                if step[i] * 1000 > fastest[0]: fastest = (round(float(step[i]) * 1000), owner[i], f)
            before = co
            tree = BVHTree.FromPolygons([V(c) for c in co.tolist()], polys)
            hit = set()
            for part, t in bike.items():
                for i, _ in tree.overlap(t):
                    b = owner[polys[i][0]]; side = b[-1]
                    if part == 'Steer' and b.startswith(HAND): hit.add('hand ' + side)
                    elif part == 'Scorchfin_Lean' and b.startswith(FOOT): hit.add('foot ' + side)
                    elif part == 'Scorchfin_Lean' and b.startswith(SEAT): hit.add('seat')
                    elif part == 'Scorchfin_Lean' and b.startswith(THIGH): pass
                    else: wrong[(b, part)] += 1
            seated += 'seat' in hit
            for k in ('hand L', 'hand R', 'foot L', 'foot R') + (() if nick in STANDS else ('seat',)):
                if k not in hit: gone[k] += 1
        seam = float(np.linalg.norm(co - first, axis=1).max()) * 1000
        ok = not gone and not wrong and seam < .01 and fastest[0] <= LIMIT; bad += not ok
        print('ok ' if ok else 'BAD', nick + '_' + clip, 'frames', last, 'not touching', dict(gone), 'hits the bike', dict(wrong),
              'seated in', seated, 'seam mm %.4f' % seam, 'fastest mm/frame', fastest, flush=True)
    for ob in (me, rig): bpy.data.objects.remove(ob)
assert not bad, '%d clips need work' % bad
print('all clips fine')
