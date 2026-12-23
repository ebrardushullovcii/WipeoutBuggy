"""Do the moving parts bump into anything? Looks at every frame of every clip, and at how far Riptide can turn when the game aims her.

python clearance.py     about two minutes. Prints which groups touch, in how many triangles. Frame 1 is what touches on purpose.
"""
import os

import bpy
import numpy as np
from math import radians
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=HOME + '/eel-of-fortune.blend', load_ui=False)
s = bpy.context.scene
o, rig = bpy.data.objects['EelOfFortune_Mesh_LOD1'], next(x for x in bpy.data.objects if x.type == 'ARMATURE')
for c in bpy.data.collections: c.hide_viewport = False
GROUPS = {'wheel': ('wheel', 'eel_'), 'arrow': ('arrow',), 'applause': ('applause',), 'gun': ('riptide_',), 'livewire': ('livewire_',), 'still': ('root',)}
names = [g.name for g in o.vertex_groups]
of = [names[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]
which = {}
for p in o.data.polygons:
    b = of[p.vertices[0]]
    which.setdefault(next(g for g, k in GROUPS.items() if b.startswith(k)), []).append(tuple(p.vertices))
PAIRS = [('wheel', 'gun'), ('wheel', 'livewire'), ('wheel', 'still'), ('gun', 'still'), ('applause', 'gun'), ('applause', 'still'), ('livewire', 'still'), ('gun', 'livewire')]


def posed():
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    p = [v.co.copy() for v in m.vertices]
    e.to_mesh_clear()
    return p


def touching(p, pairs):
    trees = {g: BVHTree.FromPolygons(p, which[g]) for g in {x for q in pairs for x in q}}
    out = {}
    for a, b in pairs:
        hit = trees[a].overlap(trees[b])
        bones = sorted({(of[which[a][i][0]], of[which[b][j][0]]) for i, j in hit})
        out[a, b] = len(hit), bones, [round(x, 1) for x in p[which[a][hit[0][0]][0]]] if hit else None
    return out


for t in rig.animation_data.nla_tracks: t.mute = True
for t in rig.animation_data.nla_tracks:
    t.mute = False
    worst = {}
    for f in range(1, int(t.strips[0].frame_end) + 1):
        s.frame_set(f)
        for k, v in touching(posed(), PAIRS).items():
            worst.setdefault(k, []).append((v[0], f, v[1], v[2]))
    for k, v in worst.items():
        big = max(v, key=lambda x: x[0])
        if big[0]: print('OUT', t.name, k, 'first', v[0][0], 'most', big[0], 'in frame', big[1], 'near', big[3], big[2][:6], flush=True)
    t.mute = True
for b in rig.pose.bones: b.matrix_basis = Matrix()                  # every bone at 0, all clips are muted
s.frame_set(1)
p = posed()
turn, gun = rig.pose.bones['riptide_turn'].head, rig.pose.bones['riptide_gun'].head
for pitch in (-20, 0, 12):
    row = []
    for yaw in range(-180, 181, 10):
        m = Matrix.Translation(turn) @ Matrix.Rotation(radians(yaw), 4, 'Z') @ Matrix.Translation(-turn)
        n = m @ Matrix.Translation(gun) @ Matrix.Rotation(radians(pitch), 4, 'X') @ Matrix.Translation(-gun)
        q = [(n @ v if b != 'riptide_turn' else m @ v) if b.startswith('riptide_') else v for v, b in zip(p, of)]
        t = touching(q, [('wheel', 'gun'), ('gun', 'still'), ('applause', 'gun')])
        row.append((yaw, [v[0] for v in t.values()]))
    print('OUT aim, pitch', pitch, '[wheel, still, applause]', row, flush=True)
