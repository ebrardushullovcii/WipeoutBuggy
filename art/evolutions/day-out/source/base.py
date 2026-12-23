"""The tools of the last four weapons, used from here: mesh builder, skeletons, clips, colours. Both Day Out and Spare Sheets load this file.

It reads art/last-weapons and never writes there. HERE and HOME have to be set by the script that loads it.
"""
import os
import sys

import numpy as np

ART = os.path.normpath(os.path.join(HOME, '..', '..'))
LAST = os.path.join(ART, 'last-weapons', 'source')
_file = __file__
__file__ = os.path.join(LAST, 'kit.py')
_code = open(__file__, encoding='utf8').read()
_code = _code.replace("os.makedirs(WORK,exist_ok=True)", "0")          # its work folder is not needed
exec(_code)
__file__ = _file
ROOT = HOME
WORK = os.path.join(HOME, 'work')
os.makedirs(WORK, exist_ok=True)
ARGS = sys.argv[1:]

# One more material: the small signs of this evolution, on a picture of their own
if 'sign' not in MATS:
    MATS.append('sign')
_materials = materials


def materials():
    _materials()
    picture = os.path.join(HERE, 'maps', 'Signs.png')
    if os.path.exists(picture):
        image = bpy.data.images.load(picture, check_existing=True)
        image.pack()
        m = bpy.data.materials.new('M_%s_Signs' % NAME)
        m.use_nodes = True
        t = m.node_tree
        n = t.nodes.new('ShaderNodeTexImage')
        n.image = image
        n.location = (-400, 200)
        t.links.new(n.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
        t.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5
        MAT['sign'] = m


def fields(*names):
    """Where each sign sits on the picture: side by side, in the units of the big colour map."""
    w = 2048 // len(names)
    return {n: (w * i, 0, w, 2048) for i, n in enumerate(names)}


def sign(b, points, thick, field, edge, M, reach):
    """A flat sign, painted on both sides and never in mirror writing."""
    old, b.mat = b.mat, 'sign'
    first = len(b.f)
    b.prism(points, thick, field, field, .003, M, art=(field, -reach, -reach, reach, reach))
    for f, uv in zip(b.f[first:], b.uv[first:]):
        if len(f) == 4: uv[1] = [(.02, .02)] * 4                 # no letters on the edge
    b.mat = old


def cpu():
    """Cycles on the processor, for machines without a graphics card."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
gpu = cpu if not os.getenv('GPU') else gpu


def frozen_points(obs):
    """All corners of some posed meshes, as they are in this frame."""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in obs:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        a = np.empty(len(m.vertices) * 3, 'f')
        m.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)
        M = np.array(e.matrix_world)
        out.append(a @ M[:3, :3].T + M[:3, 3])
        e.to_mesh_clear()
    return np.concatenate(out)
