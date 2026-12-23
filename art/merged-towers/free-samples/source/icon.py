"""The sticker: Big Phony the moment he freezes, with the wig that fools everybody, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
import os
import sys
from math import hypot

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(os.path.dirname(os.path.dirname(HOME)), 'icons', 'source')
sys.dont_write_bytecode = True
os.makedirs(HOME + '/work', exist_ok=True)

stage_ = {'__name__': 'common', '__file__': ICONS + '/common.py'}
exec(compile(open(ICONS + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), stage_)
globals().update({k: v for k, v in stage_.items() if not k.startswith('__')})
stage_['OUT'] = HOME + '/work'

ME = ('phony_', 'ice_top')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/free-samples.blend') as (there, here): here.objects = ['FreeSamples', 'FreeSamples_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'FreeSamples_Attack'
s.frame_set(48)
names = [g.name for g in mesh_.vertex_groups]
bone = [names[v.groups[0].group] for v in mesh_.data.vertices]


def only(keep, matrix, floor=-9):
    """The loose bits that keep() wants, in the pose of the moment, cut off at the floor and moved to their place on the sticker."""
    me = bpy.data.meshes.new_from_object(mesh_.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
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
        if not keep(bone[bit[0].index], bit): gone += bit
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, floor), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('icon', me)
    s.collection.objects.link(o)
    o.matrix_world = matrix
    return o


def his_collar(b, bit):
    """The top of the cone and what runs over it, but not the signs and what stands on the ground."""
    if b != 'root': return False
    r, z = [hypot(v.co.x + 9, v.co.y) for v in bit], [v.co.z for v in bit]
    return max(r) < 6.4 and min(v.co.x + 9 for v in bit) < 4.7 and max(z) < 10 and (min(z) > 5.6 or max(z) > 5.6 and max(z) - min(z) > 3)


turn = lambda z: Matrix.Rotation(radians(z), 4, 'Z')
place = turn(9) @ Matrix.Scale(.42, 4) @ Matrix.Translation((9, 0, -16))
him = only(lambda b, bit: b.startswith(ME), place)
cup = only(his_collar, place, 5.0)
mesh_.hide_render = True
snap('icon', view(4, 4), points([him, cup], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
