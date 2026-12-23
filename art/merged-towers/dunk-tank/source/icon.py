"""The sticker: the moment he drops, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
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

begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/dunk-tank.blend') as (there, here): here.objects = ['DunkTank', 'DunkTank_Mesh', 'DunkTank_Splash']
rig, mesh_, water = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Dunk_Attack'
s.frame_set(40)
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


turn = lambda z, x=0: Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(x), 4, 'X')
back = lambda x, y, z: Matrix.Translation((-x, -y, -z))
where = turn(-8) @ back(9, 0, 13)
him = only(lambda b, bit: b.startswith(('phony', 'ring')) and 'shin' not in b, where)
aim = only(lambda b, bit: b == 'target', Matrix.Translation((-5.6, -5.5, 5.2)) @ turn(4) @ Matrix.Scale(1.25, 4) @ back(-.35, -1.8, 11.5))
s.frame_set(54)
crown = bpy.data.objects.new('icon', bpy.data.meshes.new_from_object(water.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()))
s.collection.objects.link(crown)
crown.matrix_world = Matrix.Translation((0, 0, -.4)) @ where
water.hide_render = True
mesh_.hide_render = True
snap('icon', view(4, 4), points([him, aim], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image, ImageChops, ImageDraw                                                               # noqa: E402
picture = Image.open(HOME + '/work/icon.png').convert('RGBA')
w, h = picture.size
bowl = Image.new('L', picture.size, 0)                                              # the water ends in a round bottom instead of a straight one
ImageDraw.Draw(bowl).rectangle((0, 0, w, h * .80), fill=255)
ImageDraw.Draw(bowl).ellipse((w * .10, h * .60, w * .90, h * .985), fill=255)
picture.putalpha(ImageChops.multiply(picture.getchannel('A'), bowl))
sticker = finish(picture)
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
