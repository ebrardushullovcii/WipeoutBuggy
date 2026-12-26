"""A model with a few bones and its own clips. Every part belongs to exactly one bone, so nothing bends, like a puppet."""
import sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Euler, Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'look'))
from pieces import Piece


def model(name, parts, bones, clips=(), objects=None, detail=1., lods=(), at=(0, 0, 0)):
    """parts: (bone, Shape) or (bone, Shape, paint). bones: name: (place, parent). clips: name: (frames, function), where the function gives (moved, turned in degrees, scale) for each bone at a time from 0 to 1.
    lods: parts for the lighter versions. Gives the rig."""
    a = bpy.data.armatures.new(name + '_Rig'); rig = bpy.data.objects.new(name + '_Rig', a); S = bpy.context.scene; S.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for b, (p, up) in bones.items():
        e = a.edit_bones.new(b); e.head = p; e.tail = V(p) + V((0, 0, 1))
        if up: e.parent = a.edit_bones[up]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, these in enumerate((parts, *lods)):
        p = Piece(name + ('_LOD%d' % i if i else '')); sizes = []
        for b, s, *m in these: p.add(s, mat=m[0] if m else None); sizes.append((b, len(s.v)))
        me = p.mesh(); o = bpy.data.objects.new(p.name, me); S.collection.objects.link(o); o.parent = rig; o['detail'] = detail if not i else .02; k = 0
        for b, n in sizes: g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b); g.add(range(k, k + n), 1, 'REPLACE'); k += n
        o.modifiers.new('Rig', 'ARMATURE').object = rig
        if objects is not None: objects.append(o)
    rig.animation_data_create()
    for c, (frames, move) in dict(clips).items():
        act = bpy.data.actions.new(name + '_' + c); rig.animation_data.action = act
        for f in range(1, frames + 1):
            now = move((f - 1) / (frames - 1))
            for b in bones:
                p, r, z = (*now.get(b, ()), *((0, 0, 0), (0, 0, 0), 1)[len(now.get(b, ())):]); q = rig.pose.bones[b]; q.rotation_mode = 'QUATERNION'; rest = q.bone.matrix_local.to_3x3()
                q.location = rest.inverted() @ V(p); q.rotation_quaternion = rest.to_quaternion().inverted() @ Euler([radians(k) for k in r]).to_quaternion() @ rest.to_quaternion(); q.scale = (z,) * 3 if not hasattr(z, '__len__') else V(z)
                for path in ('location', 'rotation_quaternion', 'scale'): q.keyframe_insert(path, frame=f)
        t = rig.animation_data.nla_tracks.new(); t.name = c; s = t.strips.new(c, 1, act); s.action_slot = act.slots[0]; rig.animation_data.action = None
    for q in rig.pose.bones: q.matrix_basis.identity()
    rig.location = at; return rig
