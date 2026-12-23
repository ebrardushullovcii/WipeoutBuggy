"""Livewire and Big Phony themselves, taken out of their finished .blend files. Nothing is written there.

borrow() leaves out what the merge replaces, moves both to their new place, a bit bigger, and keeps the pivots. Both keep their own paint.
"""
import bmesh
import bpy
from mathutils import Matrix, Vector as V

GROW = 1.08
LIVEWIRE = Matrix.Translation((-9, 0, 0)) @ Matrix.Scale(GROW, 4)        # from the axes of the old tower to this one
PHONY = Matrix.Translation((9.7, 0, 0)) @ Matrix.Scale(GROW, 4)

# part of the finished tower: bone it follows here
FROM_LIVEWIRE = {
    'LW_Body': 'root', 'LW_Neck': 'root', 'LW_Lever': 'livewire_switch', 'LW_Head': 'livewire_head', 'LW_Jaw': 'livewire_jaw', 'LW_FX_Mouth': 'livewire_head', 'S1_Hair': 'livewire_hair',
    'LW_Eye_L': 'livewire_eye_L', 'LW_Eye_R': 'livewire_eye_R', 'LW_Brow_L': 'livewire_brow_L', 'LW_Brow_R': 'livewire_brow_R', 'S2_Arms': None}
FROM_PHONY = {
    'BP_Ground': 'root', 'BP_Body': 'phony', 'BP_Legs': 'phony', 'BP_Props': 'phony', 'BP_Lifebuoy': 'phony', 'BP_Mouth': 'phony_mouth', 'BP_Mouth_Wow': 'phony_wow', 'BP_Duck': 'duck',
    **{'BP_%s_%s' % (n, s): 'phony_%s_%s' % (n.lower(), s) for n in ('Eye', 'Lid', 'Brow', 'Upper', 'Fore', 'Hand') for s in 'LR'}}
EARS = {'L': V((-3.0, .1, 11.35)), 'R': V((3.0, .1, 11.35))}
AXES = {}                       # part: its own X, Y and Z at rest, for lids and eyes that turn about them


def placed(o):
    """Where a part really is. Hidden parts have no matrix_world until somebody looks at them."""
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m
        o = o.parent
    return m


def split(o, left):
    """A copy with only the half at -X (left) or +X."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x > 0) == left], context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    return c


def tidy(o):
    """Two small things that only show in this pose: hair in front of the badge on his cap, and two faces in the same place on Big Phony's floor."""
    if o.name not in ('S1_Hair', 'BP_Ground'): return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if o.name == 'BP_Ground':
        big = [f for f in bm.faces if f.normal.z > .9 and f.calc_area() > 30]
        for v in max(big, key=lambda f: f.index).verts: v.co.z += .012
    else:
        seen = set()
        for first in list(bm.verts):
            if first in seen: continue
            seen.add(first)
            bit = [first]
            for v in bit:
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w not in seen:
                        seen.add(w)
                        bit.append(w)
            x, y = (sum(v.co[k] for v in bit) / len(bit) for k in (0, 1))
            if abs(x) < 1.5 and y < -.2: bmesh.ops.delete(bm, geom=bit, context='VERTS')
    bm.to_mesh(o.data)
    bm.free()


def borrow(art, parts):
    for file, names, place in (('/lightning-tower/lightning-tower.blend', FROM_LIVEWIRE, LIVEWIRE), ('/decoy-tower/decoy-tower.blend', FROM_PHONY, PHONY)):
        with bpy.data.libraries.load(art + file) as (there, here): here.objects = list(names)
        where = {o.name: placed(o) for o in here.objects}
        for o in here.objects:
            bpy.context.scene.collection.objects.link(o)
            o.hide_viewport = o.hide_render = False
            m = place @ where[o.name]
            AXES[o.name] = [m.col[k].xyz.normalized() for k in range(3)]
            o.parent = None
            o.data = o.data.copy()
            tidy(o)
            pivot = m.translation.copy()
            o.data.transform(Matrix.Translation(-pivot) @ m)
            o.matrix_basis = Matrix.Translation(pivot)
            bone = names[o.name]
            if bone: parts[o.name] = o, bone
            else:                                                       # Livewire's arms: each one moves by itself
                for s in 'LR':
                    c, ear = split(o, s == 'L'), place @ EARS[s]
                    c.data.transform(Matrix.Translation(pivot - ear))
                    c.matrix_basis = Matrix.Translation(ear)
                    c.name = o.name + '_' + s
                    parts[c.name] = c, 'livewire_arm_' + s
                bpy.data.objects.remove(o)
        for o in [o for o in bpy.data.objects if o.users_scene == () and o not in here.objects]: bpy.data.objects.remove(o)
