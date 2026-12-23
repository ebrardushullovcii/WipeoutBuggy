"""The sticker: a moth and what he fell for, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
import os
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(os.path.dirname(os.path.dirname(HOME)), 'icons', 'source')
sys.dont_write_bytecode = True
os.makedirs(HOME + '/work', exist_ok=True)

stage_ = {'__name__': 'common', '__file__': ICONS + '/common.py'}
exec(compile(open(ICONS + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), stage_)
globals().update({k: v for k, v in stage_.items() if not k.startswith('__')})
stage_['OUT'] = HOME + '/work'

MOTH = ('phony', 'wing_', 'feeler_', 'duck')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/bug-zapper.blend') as (there, here): here.objects = ['BugZapper', 'BugZapper_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'BugZapper_Attack'
s.frame_set(49)
names = [g.name for g in mesh_.vertex_groups]
bone = [names[v.groups[0].group] for v in mesh_.data.vertices]


def only(keep, matrix):
    """The loose bits that keep() wants, in the pose of the moment, moved to their place on the sticker."""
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
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('icon', me)
    s.collection.objects.link(o)
    o.matrix_world = matrix
    return o


def of_him(b, bit):
    """Big Phony without his legs."""
    return b.startswith(MOTH) and max(v.co.z for v in bit) > 4 and min(v.co.z for v in bit) > 1.5


def of_lamp(b, bit):
    """The lamp from its foot to the lid, without the drawer."""
    return b in ('lamp', 'heart', 'light_a', 'light_b', 'lid') and max(v.co.z for v in bit) > 8.3 and (min(v.co.y for v in bit) > -5.3 or min(v.co.z for v in bit) > 15) or b == 'lamp' and all(v.co.y > -4.45 for v in bit) and max(v.co.x for v in bit) - min(v.co.x for v in bit) > 7


turn = lambda z, x=0: Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(x), 4, 'X')
back = lambda x, y, z: Matrix.Translation((-x, -y, -z))
him = only(of_him, Matrix.Translation((2.4, -5.5, -1.6)) @ turn(-6) @ Matrix.Scale(.92, 4) @ back(9.7, 0, 9.5))
lamp = only(of_lamp, Matrix.Translation((-4.2, 0, .8)) @ turn(4) @ Matrix.Rotation(radians(-7), 4, 'Y') @ Matrix.Scale(.95, 4) @ back(0, 0, 14.5))
mesh_.hide_render = True
snap('icon', view(4, 4), points([him, lamp], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
