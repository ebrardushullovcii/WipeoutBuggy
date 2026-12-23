"""Plays every clip on the finished .blend and looks for jumps: do loops close, do clips that follow each other fit, do feet stay on the ground?

  blender -b --factory-startup --python-exit-code 1 -P source/check.py -- Vulture"""
import sys, json, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import numpy as np
from build import ALL
import studio


def skin(o, rig):
    """Points and weights, to place the mesh without Blender's slow modifier."""
    m = o.data
    co = np.ones((len(m.vertices), 4))
    a = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', a)
    co[:, :3] = a.reshape(-1, 3)
    names = [g.name for g in o.vertex_groups]
    w = np.zeros((len(names), len(co)))
    for v in m.vertices:
        for g in v.groups:
            w[g.group, v.index] = g.weight
    rest = [np.linalg.inv(np.array(rig.data.bones[n].matrix_local)) for n in names]
    return co, names, w, rest


def points(rig, parts):
    out = []
    for co, names, w, rest in parts:
        p = np.zeros((len(co), 3))
        for i, n in enumerate(names):
            m = np.array(rig.pose.bones[n].matrix) @ rest[i]
            p += w[i][:, None] * (co @ m.T)[:, :3]
        out.append(p)
    return np.concatenate(out)


bad = 0
for name in [a for a in sys.argv[1:] if a in ALL] or ALL:
    mod = importlib.import_module(name.lower())
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / (name + '.blend')))
    rig = bpy.data.objects[name]
    parts = [skin(o, rig) for o in rig.children if o.name.endswith('_LOD1')]
    for o in rig.children:
        o.hide_viewport = True
    ends = {}
    for c in json.loads(rig['clips']):
        rows, low, high, wide = [], 9, -9, 0
        for i in range(c['frames'] + 1):
            studio.pose(rig, c['clip'], i)
            rows.append(points(rig, parts))
        P = np.stack(rows)
        step = np.linalg.norm(np.diff(P, axis=0), axis=2).max(1)
        ends[c['clip']] = P[0], P[-1]
        gap = np.linalg.norm(P[0] - P[-1], axis=1).max()
        low = P[..., 2].min() - mod.FLOOR
        note = ''
        if c['loop'] and gap > .012:
            note += ' DOES NOT CLOSE'
        if c['clip'] in mod.STANDS and low < -.035:
            note += ' IN THE GROUND'
        bad += bool(note)
        print('%-11s %-9s %3d frames  loop gap %5.1f mm  lowest %6.1f mm  biggest step %5.0f mm at %d%s' % (name, c['clip'], c['frames'], gap * 1000 if c['loop'] else 0, low * 1000, step.max() * 1000, step.argmax(), note), flush=True)
    for a, b in mod.LINKS:
        d = np.linalg.norm(ends[a][1] - ends[b][0], axis=1).max()
        bad += d > .03
        print('%-11s %s > %s  %.0f mm%s' % (name, a, b, d * 1000, ' JUMPS' if d > .03 else ''))
print('PROBLEMS', bad)
