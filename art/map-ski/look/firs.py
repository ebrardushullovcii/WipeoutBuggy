"""Snowy trees in the format of art/plants-dam: LOD0 to LOD3, Dye with the wind in its alpha, a trunk as UCX. Writes plants/Snow.blend.

  python firs.py

Snowfir_00 to 02 stand outside the valley and have a trunk. Youngfir_00 to 02 stand inside, up to your bumper, and stop nothing."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'map-redwater/look')]
import bpy, numpy as np
from math import *
from random import Random
from brush import *
GREEN, DARK, SNOW, SHADE, BARK = '2f7a5c', '1b4d45', 'f6f8fc', 'bcd3f1', '6e4530'
#        rings, points, steps of the snow, sides of the trunk
LEVELS = [(None, 11, True, 8), (None, 7, True, 5), (4, 6, False, 3), (3, 4, False, 0)]


def fir(name, h, wide, tiers, seed, level, load=1.):
    """Each tier is a star of drooping branches: green from below, thick snow on top with the green tips showing."""
    r = Random(seed); count, points, fine, sides = LEVELS[level]; count = min(tiers, count or tiers); b = Batch(seed); wind = []; foot = h * .13
    if sides: b.lathe([(.05 * h ** .9 * .75, -.5), (.032 * h, foot), (.02 * h, h * .55)], sides, BARK, None, True, (False, False))
    lean = [(r.uniform(-.05, .05), r.uniform(-.05, .05)) for _ in range(30)]; turn = [r.uniform(0, tau) for _ in range(30)]; size = [r.uniform(.9, 1.1) for _ in range(30)]; ragged = [[r.uniform(.84, 1.12) for _ in range(30)] for _ in range(30)]
    for k in range(count):
        t = k / count; z = foot + (h * .97 - foot) * t ** .92; R = wide / 2 * (1 - t) ** .82 * size[k] + .1 * wide * (1 - t) * .2; up = (h * .97 - foot) / count * (1.65 if k < count - 1 else 1.); cx, cy = lean[k][0] * R, lean[k][1] * R; n = points * 2; P = []
        def ring(f, dz, notch):
            for i in range(n): tip = i % 2 == 0; a = turn[k] + tau * i / n; q = R * f * (1. if tip else notch) * (ragged[k][i // 2] if tip else 1); P.append((cx + q * cos(a), cy + q * sin(a), z + dz - (.10 * R * f if tip else 0)))
        under, top = mix(DARK, GREEN, .25 + .5 * t), mix(GREEN, '58a07a', t * .5)
        ring(1., 0, .70)
        if fine: ring(.90, .17 * up, .70); ring(.52, .50 * up, .86); body = 3
        else: ring(.60, .42 * up, .84); body = 2
        P.append((cx * .3, cy * .3, z + up)); tip_ = len(P) - 1; P.append((cx, cy, z + .28 * up)); below = len(P) - 1; F = []; C = []
        for i in range(n):
            j = (i + 1) % n; F.append((j, i, below)); C.append(under)
            for q in range(body - 1): F.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i)); C.append(top if q == 0 else SNOW)
            F.append(((body - 1) * n + i, (body - 1) * n + j, tip_)); C.append(SNOW)
        def paint(p, q0=z, R0=R, up0=up): return mix(SHADE, SNOW, min(1, max(0, (p[2] - q0) / up0 * 1.5 + .25)))
        if not fine: C = [under if c is under else mix(top, SNOW, .72) if c is top else c for c in C]
        b.add(P, F, [paint if c is SNOW else c for c in C], fine and True, None, .04)
    me = b.save(name, bpy.data.materials['Plant'])
    c = np.empty(len(me.loops) * 4, 'f'); d = me.color_attributes['Dye'].data; d.foreach_get('color', c); c = c.reshape(-1, 4); at_ = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', at_); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[at_]
    c[:, 3] = np.clip(co[:, 2] / h, 0, 1) ** 1.5 * .16 + np.clip(np.hypot(co[:, 0], co[:, 1]) / wide, 0, 1) * .22; c[co[:, 2] < .1, 3] = 0; d.foreach_set('color', c.ravel()); return me


KINDS = {'Snowfir_00': (12.5, 6.6, 6, 11), 'Snowfir_01': (9.6, 5.8, 5, 27), 'Snowfir_02': (15.5, 6.8, 7, 5), 'Youngfir_00': (1.9, 1.35, 4, 8), 'Youngfir_01': (1.5, 1.2, 3, 14), 'Youngfir_02': (2.5, 1.6, 4, 21)}
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); m = painted('Plant', rough=.6); m.use_fake_user = True
    for i, (n, (h, w, t, seed)) in enumerate(KINDS.items()):
        tris = []
        for l in range(4): me = fir('%s_LOD%d' % (n, l), h, w, t, seed, l); me.calc_loop_triangles(); tris.append(len(me.loop_triangles)); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (i * 9, l * 9, 0)
        if n.startswith('Snowfir'):
            r = .034 * h; q = Batch(1); q.lathe([(r, -.5), (r * .8, h * .5)], 8, BARK, None, False); me = q.save('UCX_%s_00' % n, m); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (i * 9, -9, 0)
        print(n, h, 'm', tris)
    (HERE / 'plants').mkdir(exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'plants/Snow.blend'), compress=True)
