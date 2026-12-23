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

LIVEWIRE = ('live_head', 'live_jaw', 'live_eye', 'live_brow', 'hair_')
GUSTO = ('gusto_head', 'gusto_face', 'gusto_lid', 'gusto_brow', 'gusto_moustache', 'gusto_rotor', 'gusto_switch')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/bad-hair-day.blend') as (there, here): here.objects = ['BadHairDay', 'BadHairDay_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'BadHairDay_Idle'
s.frame_set(1)
names = [g.name for g in mesh_.vertex_groups]
bone = ['root' if any(names[g.group] == 'root' for g in v.groups) else names[max(v.groups, key=lambda g: g.weight).group] for v in mesh_.data.vertices]      # no loose end of the cable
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
gusto = only(GUSTO, Matrix.Translation((-5.0, 0, -.6)) @ turn(4) @ Matrix.Scale(.92, 4) @ back(-9, 0, 15.2))
livewire = only(LIVEWIRE, Matrix.Translation((4.9, -5, -1.6)) @ turn(-4) @ Matrix.Scale(.86, 4) @ back(9, 0, 18.6))
mesh_.hide_render = True
snap('icon', view(6, 3), points([gusto, livewire], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
