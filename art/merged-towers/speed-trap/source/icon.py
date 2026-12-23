"""The sticker with both faces, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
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

HER = ('glare_head', 'glare_eye', 'glare_pupil', 'glare_lid', 'glare_brow', 'glare_shutter', 'glare_bulb', 'glare_vane')
HIM = ('whistler_head', 'whistler_cap', 'whistler_eye', 'whistler_lid', 'whistler_brow', 'whistler_pad')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/speed-trap.blend') as (there, here): here.objects = ['SpeedTrap', 'SpeedTrap_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'SpeedTrap_Idle'
s.frame_set(1)
names = [g.name for g in mesh_.vertex_groups]
bone = [names[v.groups[0].group] for v in mesh_.data.vertices]
posed = mesh_.evaluated_get(bpy.context.evaluated_depsgraph_get())


def only(bones, matrix):
    """The parts on these bones, in the pose of the idle, moved to their place on the sticker."""
    me = bpy.data.meshes.new_from_object(posed, preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v, b in zip(list(bm.verts), bone) if not b.startswith(bones)], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('icon', me)
    s.collection.objects.link(o)
    o.matrix_world = matrix
    return o


turn = lambda z, x=0: Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(x), 4, 'X')
back = lambda x, y, z: Matrix.Translation((-x, -y, -z))
her = only(HER, turn(-4) @ back(-9, 0, 16))
him = only(HIM, Matrix.Translation((4.1, -4.4, -1.6)) @ turn(-12) @ Matrix.Scale(1.42, 4) @ back(4.6, -.4, 14.8))
mesh_.hide_render = True
snap('icon', view(6, 3), points([her, him], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
