"""Measures him in every move: python check.py [gate] [size] [ground] [loops] [slam]. Nothing named: all of it."""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
WANT = sys.argv[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
from build import *  # noqa: E402,F403
import moves  # noqa: E402
import tiers  # noqa: E402

VERTS = {}
for n, o in P.items():
    if o.type == 'MESH':
        a = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get('co', a)
        VERTS[n] = a.reshape(-1, 3)
moves.setup(P)
BASE = {n: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for n, o in P.items()}


def set_to(name, t, prop, move):
    for n, o in P.items(): o.location, o.rotation_quaternion, o.scale = BASE[n]
    moves.settle(P, tiers.house(prop, move))
    if name: moves.apply(P, name, t, tiers.mode(prop, move), tiers.house(prop, move))
    bpy.context.view_layer.update()


def points(names):
    out = []
    for n in names:
        if n in VERTS:
            m = np.array(P[n].matrix_world)
            if abs(np.linalg.det(m[:3, :3])) > 1e-6: out.append(VERTS[n] @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(out)


def frames(name, step=.05):
    m = moves.TABLE[name]
    return [round(i * step, 3) for i in range(int(m['seconds'] / step) + 1)]


MIXES = {'base': (0, 0), 'knocker, shoes, rope': (2, 2), 'villa': (3, 2), 'extension': (5, 2), 'hotel': (6, 2), 'van': (2, 5), 'parcel': (2, 6)}
if not WANT or 'size' in WANT:
    for k, (a, b) in MIXES.items():
        for name in ('home', None):
            set_to(name, 0, a, b)
            q = points(tiers.visible(a, b))
            low = q[q[:, 2] < 4]
            print('OUT %-22s %-9s height %.1f  x %.1f to %.1f  y %.1f to %.1f   below 4 m: x %.1f to %.1f  y %.1f to %.1f   farthest %.1f' % (k, name or 'standing', q[:, 2].max(), q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), low[:, 0].min(), low[:, 0].max(), low[:, 1].min(), low[:, 1].max(), np.hypot(q[:, 0], q[:, 1]).max()))
if not WANT or 'gate' in WANT:
    for k, (a, b) in MIXES.items():
        for name in ('walk', 'run', 'follow', 'idle') if tiers.mode(a, b) != 'van' else ('drive', 'follow_drive', 'idle'):
            wide, high = 9, 99
            for t in frames(name, .05):
                set_to(name, t, a, b)
                q = points(tiers.visible(a, b))
                low = q[q[:, 2] < 4.5]
                wide = min(wide, np.abs(low[:, 0]).min())
                high = min(high, q[np.abs(q[:, 0]) < 3][:, 2].min())
            print('OUT gate %-22s %-12s %.2f m wide, %.2f m high' % (k, name, 2 * wide, high))
if not WANT or 'ground' in WANT:
    for k, (a, b) in MIXES.items():
        for name, m in moves.TABLE.items():
            if tiers.mode(a, b) not in m['modes'] or m.get('layer') or name in ('ship', 'follow', 'revive'): continue
            worst = (9, '', 0)
            for t in frames(name, .05):
                set_to(name, t, a, b)
                for n in tiers.visible(a, b):
                    if n in VERTS and abs(P[n].matrix_world.determinant()) > 1e-6:
                        z = points([n])[:, 2].min()
                        if z < worst[0]: worst = (z, n, t)
            if worst[0] < -.12: print('OUT below the ground: %-22s %-12s %.2f %s at %.2f s' % (k, name, *worst))
if not WANT or 'loops' in WANT:
    for name, m in moves.TABLE.items():
        for mode in m['modes']:
            a, b = moves.pose(name, 0, mode), moves.pose(name, m['seconds'] - 1e-6, mode)
            rest = moves.pose('idle', 0, mode)
            far = lambda x, y: max([(p[0] - q[0]).length if p[0] else 0 for p, q in ((x[n], y[n]) for n in x if n in y and x[n] and y[n])] + [min(p[1].rotation_difference(q[1]).angle, 6.2832 - p[1].rotation_difference(q[1]).angle) for p, q in ((x[n], y[n]) for n in x if n in y) if p[1] is not None and q[1] is not None])
            if m.get('loop') and far(a, b) > .03: print('OUT loop does not close', name, mode, round(far(a, b), 3))
            if name in ('slam', 'sit', 'ship', 'check_in'): print('OUT', name, mode, 'starts %.3f and ends %.3f away from the first pose of idle' % (far(a, rest), far(b, rest)))
