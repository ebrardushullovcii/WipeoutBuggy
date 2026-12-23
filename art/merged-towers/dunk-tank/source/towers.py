"""Riptide and Big Phony themselves, built by their own scripts in water-cannon and decoy-tower. Nothing is written there.

Both stand 10% bigger than on their own. Riptide is cut into the pieces that move with the tools of the Slushie Machine. Big Phony already comes
in pieces: he leaves his legs and planks at home, because he sits here.
"""
import os
import sys
from math import radians

from mathutils import Matrix, Vector as V

import bpy

SIDE, GROW = 9.0, 1.10
SEAT = 11.8                                          # how high his old ground is when he sits on the plank
RIPTIDE = Matrix.Translation((-SIDE, 0, 0)) @ Matrix.Scale(GROW, 4)      # from the axes of the old tower to this one
PHONY = Matrix.Translation((SIDE, 0, SEAT)) @ Matrix.Scale(GROW, 4)
HIS = {                                              # his part: bone
    'BP_Body': 'phony', 'BP_Lifebuoy': 'phony', 'BP_Duck': 'phony_duck', 'BP_Mouth': 'phony_smile', 'BP_Mouth_Wow': 'phony_wow',
    **{'BP_%s_%s' % (p, s): 'phony_%s_%s' % (p.lower(), s) for p in ('Eye', 'Lid', 'Brow', 'Upper', 'Fore', 'Hand') for s in 'LR'}}
G = {}                                               # everything his script leaves behind: his places (WM), his arms (arm) and more


def riptide(tools, art, work, parts):
    tools.maps(art + '/water-cannon/water-cannon.blend', work + '/riptide')
    pieces, paint = tools.run(art + '/water-cannon/source/build.py', "print('TOTAL'", (
        ("os.path.join(SRC,'work/'+f+'.png')", repr(work + '/riptide/') + "+f+'.png'"),
        ('for z,r,h,c in [(1.48,1.88', "MARK('dock')\nfor z,r,h,c in [(1.48,1.88"),
        (' ball(q,(.353,.383,.124)', " MARK('pupil',side,q)\n ball(q,(.353,.383,.124)"),
        (' ball(p+W*.455', " MARK('brow',side,p+W*.455+n*.10)\n ball(p+W*.455"),
        (' # rear service roundel', " MARK('gun')")), 'riptide')
    tools.place(pieces, paint, RIPTIDE, {
        '01 • Dock and accumulator': ('RT_Feet', 'root'), 'dock': ('RT_Dock', 'root'), '02 • Slew carriage [Z]': ('RT_Carriage', 'riptide_turn'),
        '03 • Riptide nozzle [X]': ('RT_Bottle', 'riptide_tilt'), 'gun': ('RT_Barrel', 'riptide_tilt'),
        'pupil_L': ('RT_Pupil_L', 'riptide_pupil_L'), 'pupil_R': ('RT_Pupil_R', 'riptide_pupil_R'), 'brow_L': ('RT_Brow_L', 'riptide_brow_L'), 'brow_R': ('RT_Brow_R', 'riptide_brow_R')}, parts)


def moved(o, matrix, pivot, name, keep=None):
    """A copy of a finished part in its new place. keep: only the loose bits whose points all pass."""
    import bmesh
    me = o.data.copy()
    if keep:
        bm = bmesh.new()
        bm.from_mesh(me)
        seen, gone = set(), []
        for first in bm.verts:
            if first in seen: continue
            seen.add(first)
            bit = [first]
            for v in bit:
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w not in seen:
                        seen.add(w)
                        bit.append(w)
            if not all(keep(G['WM'][o.name] @ v.co) for v in bit): gone += bit
        bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bm.to_mesh(me)
        bm.free()
    me.transform(Matrix.Translation(-V(pivot)) @ matrix @ G['WM'][o.name])
    me.name = name
    n = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(n)
    n.location = pivot
    return n


def phony(art, parts):
    """His own script runs once from start to end. Then only what he needs here stays."""
    before = set(bpy.data.objects)
    source = art + '/decoy-tower/source'
    path = source + '/build.py'
    sys.path.insert(0, source)
    G.clear()
    G.update({'__name__': 'phony', '__file__': path})
    exec(compile(open(path, encoding='utf8').read(), path, 'exec'), G)
    sys.path.remove(source)
    bpy.context.view_layer.update()
    P, WM = G['P'], G['WM']
    for old, bone in HIS.items():
        parts[old] = (moved(P[old], PHONY, PHONY @ WM[old].translation, old), bone)
    front = Matrix.Translation((9, -5.42, 1.16)) @ Matrix.Scale(1.14, 4) @ Matrix.Translation((.05, 2.86, -2.0))      # his sign, now on the tank
    parts['BP_Sign'] = (moved(P['BP_Sign'], front, (9, -5.42, 2.2), 'BP_Sign'), 'root')
    plate = Matrix.Translation((15.6, -4.0, 0)) @ Matrix.Scale(GROW, 4) @ Matrix.Translation((-3.02, 3.5, 0))
    parts['BP_Plate'] = (moved(P['BP_Ground'], plate, (15.6, -4.0, 0), 'BP_Plate', lambda p: p.x > 1.9 and p.y < -3.25), 'root')
    for o in list(P.values()): bpy.data.objects.remove(o)
    for o in set(bpy.data.objects) - before - {o for o, _ in parts.values()}: bpy.data.objects.remove(o)
