"""Does the water, the concrete or anybody touch the car? python check.py
Follows the board from finale.json, 8 m to each side as the player can steer, with the car and its driver on it. From frame 82 of the burst on it would land in the water, but the picture has long been frozen by then."""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
ride = np.array(json.load(open(ROOT + '/../../finale.json'))['board']); STEER = 8.; HALF_WIDE, LONG_FRONT, LONG_BACK, TALL = 2.3, 6., 5.2, 4.3
bpy.ops.wm.open_mainfile(filepath=ROOT + '/dam-burst.blend'); s = bpy.context.scene; bad = 0


def gap(o, rig, clip, frame_, t):
    """Metres between the piece and the car, wherever it was steered. The board's own line is 0.9 m over the water."""
    s.frame_set(frame_); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); p = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); e.to_mesh_clear()
    c = np.array([np.interp(t, ride[:, 0], ride[:, k]) for k in (1, 2, 3)]) - np.array(ORIGIN); q = np.array([np.interp(t + .1, ride[:, 0], ride[:, k]) - np.interp(t - .1, ride[:, 0], ride[:, k]) for k in (1, 2, 3)]); q /= np.linalg.norm(q); up = np.cross(np.cross(q, (0, 0, 1)), q); up /= np.linalg.norm(up); side = np.cross(q, up); d = p - c
    if 'Leak' in clip:                         # the cracks lie flat on the wall under the board, so only count what stands higher than half a metre
        out = np.hypot(p[:, 0], p[:, 1] - RADIUS) - RADIUS; low = p[:, 2] - np.array([wall(x) for x in out]) < .5; d[low] += (0, 0, -99)
    a = np.maximum(0, abs(d @ side) - HALF_WIDE - STEER); b = d @ q; b = np.maximum(0, np.maximum(b - LONG_FRONT, -LONG_BACK - b)); h = d @ up; h = np.maximum(0, np.maximum(h - TALL, -.4 - h)); r = np.sqrt(a * a + b * b + h * h); i = int(r.argmin()); g = max(o.data.vertices[i].groups, key=lambda x: x.weight); return float(r[i]), o.vertex_groups[g.group].name


for clip, first, frames in (('DamLeak_Run', 35., range(40, 110, 3)), ('DamBurst_Break', 38.6, range(1, 82, 2))):
    o = bpy.data.objects[clip.split('_')[0] + '_Mesh']; rig = o.parent; out = []
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for f in frames: t = first + (f - 1) / FPS; out.append((*gap(o, rig, clip, f, t), f, round(t, 2)))
    out.sort(); print('OUT', clip, 'closest:', [(round(g, 2), n, 'frame %d' % f) for g, n, f, t in out[:6]]); least = .1 if 'Leak' in clip else 1.; n = sum(g < least for g, *_ in out); bad += n
    if n: print('OUT   too close in %d frames:' % n, [(round(g, 2), b, f) for g, b, f, _ in out if g < least])
print('OUT', 'NOTHING TOUCHES THE CAR' if not bad else 'PROBLEMS %d' % bad)
