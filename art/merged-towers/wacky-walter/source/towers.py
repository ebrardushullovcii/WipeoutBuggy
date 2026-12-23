"""Gusto and Big Phony themselves, out of their finished files. Nothing is written there.

borrow() takes their pieces apart where something has to move by itself, leaves out what the merge replaces and puts everything in its new place.
Gusto lies on his back now, so he blows straight up. Both keep their own paint.
"""
from math import pi

import bmesh
import bpy
from mathutils import Matrix, Vector as V

SIDE = 9.0                                          # each stands on the middle of its square
FAN = 7.55                                          # height of the middle of his fan, now that it looks up
HUB = V((0, 0, 9.68))                               # the same point in the old tower
GUSTO = Matrix.Translation((-SIDE, 0, 0))
UP = GUSTO @ Matrix.Translation((0, 0, FAN)) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Translation(-HUB)      # fan and motor: front turns to the sky
FACE = GUSTO @ Matrix.Translation((0, -2.62, FAN - HUB.z - 1.58))                                               # his face moves to the side of the drum
PHONY = Matrix.Translation((SIDE, 0, 0))


def fetch(file, names):
    with bpy.data.libraries.load(file) as (there, here): here.objects = list(names)
    got = {}
    for o in here.objects:
        bpy.context.scene.collection.objects.link(o)
        o.hide_viewport = o.hide_render = False
        got[o.name.split('.')[0]] = o
    bpy.context.view_layer.update()
    return got


def bits(o, matrix):
    """The loose bits of an object as (middle, size, vertex numbers), in the place of the old tower."""
    m = bmesh.new()
    m.from_mesh(o.data)
    seen, out = set(), []
    for first in m.verts:
        if first in seen: continue
        seen.add(first)
        group = [first]
        for v in group:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    group.append(w)
        p = [matrix @ v.co for v in group]
        low, high = [V([f(q[k] for q in p) for k in range(3)]) for f in (min, max)]
        out.append(((low + high) / 2, high - low, {v.index for v in group}))
    m.free()
    return out


def take(o, name, bone, matrix, parts, pivot=None, keep=None):
    """A copy of one finished piece with its own middle, in its new place. keep(middle, size) chooses loose bits."""
    old = o.matrix_world.copy()
    if name.startswith('BP_Mouth_Wow'): old = Matrix.Translation(MOUTH)      # it lies at the origin in the file
    me = o.data.copy()
    if keep:
        gone = set().union(*[g for middle, size, g in bits(o, old) if not keep(middle, size)], set())
        m = bmesh.new()
        m.from_mesh(me)
        bmesh.ops.delete(m, geom=[v for v in m.verts if v.index in gone], context='VERTS')
        m.to_mesh(me)
        m.free()
    at = matrix @ (V(pivot) if pivot else old.translation)
    me.transform(Matrix.Translation(-at) @ matrix @ old)
    new = bpy.data.objects.new(name, me)
    me.name = name
    bpy.context.scene.collection.objects.link(new)
    new.location = at
    parts[name] = (new, bone)
    return new


MOUTH = V((0, -3.21, 4.3))
EYE = {'L': V((-1.08, -.98, 13.66)), 'R': V((1.08, -.98, 13.66))}


def gusto(art, parts):
    names = ['GF_Base', 'GF_Pedestal', 'GF_Scarf', 'GF_ScarfTail', 'GF_Tilt', 'GF_Shroud', 'GF_Cage', 'GF_Rotor', 'GF_Face', 'GF_Moustache', 'GF_Brows']
    o = fetch(art + '/giant-fan/giant-fan.blend', names)
    take(o['GF_Base'], 'GF_Base', 'root', GUSTO, parts)
    take(o['GF_Pedestal'], 'GF_Pedestal', 'root', GUSTO, parts)
    lift = GUSTO @ Matrix.Translation((0, 0, -.16))
    take(o['GF_Scarf'], 'GF_Scarf', 'root', lift, parts)
    take(o['GF_ScarfTail'], 'GF_ScarfTail', 'gusto_scarf', GUSTO @ Matrix.Rotation(pi * .62, 4, 'Z') @ Matrix.Translation((0, 0, -.16)), parts)
    # without the hinge he used to nod on, and without the chain that would hang into his face
    take(o['GF_Tilt'], 'GF_Pod', 'gusto', UP, parts, HUB, lambda m, size: m.z > 6.5 and not (abs(m.x) < .2 and m.y > 1.9 and m.z < 9.2))
    take(o['GF_Shroud'], 'GF_Shroud', 'gusto', UP, parts, HUB)
    take(o['GF_Cage'], 'GF_Cage', 'gusto', UP, parts, HUB)
    take(o['GF_Rotor'], 'GF_Rotor', 'gusto_rotor', UP, parts)
    side = lambda s: (lambda m, size: (m.x < 0) == (s == 'L'))
    pupil = lambda m, size: size.x < 1.05 and m.y < -1.45
    # the goggles, without the strap that went round the old head
    take(o['GF_Face'], 'GF_Goggles', 'gusto_face', FACE, parts, HUB, lambda m, size: not pupil(m, size) and m.z > 13)
    for s in 'LR':
        # the light in his right eye sits a bit over the middle, so the size decides together with the side
        take(o['GF_Face'], 'GF_Pupil_' + s, 'gusto_pupil_' + s, FACE, parts, EYE[s], lambda m, size, s=s: pupil(m, size) and side(s)(m, size))
        take(o['GF_Brows'], 'GF_Lid_' + s, 'gusto_lid_' + s, FACE, parts, EYE[s], lambda m, size, s=s: size.y > .9 and side(s)(m, size))
        take(o['GF_Brows'], 'GF_Brow_' + s, 'gusto_brow_' + s, FACE, parts, EYE[s] + V((0, -.2, .9)), lambda m, size, s=s: size.y < .9 and side(s)(m, size))
    take(o['GF_Moustache'], 'GF_Moustache', 'gusto_moustache', FACE, parts)
    for q in o.values(): bpy.data.objects.remove(q)


def phony(art, parts):
    names = ['BP_Ground', 'BP_Body', 'BP_Legs', 'BP_Props', 'BP_Lifebuoy', 'BP_Duck', 'BP_Mouth', 'BP_Mouth_Wow'] + ['BP_%s_%s' % (n, s) for n in ('Eye', 'Lid', 'Brow', 'Upper', 'Fore', 'Hand') for s in 'LR']
    o = fetch(art + '/decoy-tower/decoy-tower.blend', names)
    for n in ('Ground', 'Legs', 'Props'): take(o['BP_' + n], 'BP_' + n, 'root', PHONY, parts)
    m = parts['BP_Ground'][0].data                              # paint and plywood share one height in the file, and that flickers
    floor = next(p for p in m.polygons if p.area > 30 and p.normal.z > .9)
    for i in floor.vertices: m.vertices[i].co.z += .008
    for n in ('Body', 'Lifebuoy'): take(o['BP_' + n], 'BP_' + n, 'phony', PHONY, parts, V((0, 0, 3.0)))
    take(o['BP_Mouth'], 'BP_Mouth', 'phony_mouth', PHONY, parts, MOUTH)
    take(o['BP_Mouth_Wow'], 'BP_Mouth_Wow', 'phony_wow', PHONY, parts, MOUTH)
    for n in ('Eye', 'Lid', 'Brow', 'Upper', 'Fore', 'Hand'):
        for s in 'LR': take(o['BP_%s_%s' % (n, s)], 'BP_%s_%s' % (n, s), 'phony_%s_%s' % (n.lower(), s), PHONY, parts)
    # Walter gets the same gloves, a lot bigger
    hands = {s: (o['BP_Hand_' + s].data.copy(), o['BP_Hand_' + s].matrix_world.copy()) for s in 'LR'}
    duck = o['BP_Duck'].data.copy()
    for q in o.values(): bpy.data.objects.remove(q)
    return hands, duck


def borrow(art, parts):
    gusto(art, parts)
    return phony(art, parts)
