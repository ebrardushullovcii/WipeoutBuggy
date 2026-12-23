"""The sticker with the eel and his wheel, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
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
with bpy.data.libraries.load(HOME + '/eel-of-fortune.blend') as (there, here): here.objects = ['EelOfFortune', 'EelOfFortune_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'EelOfFortune_Idle'
s.frame_set(1)
names = [g.name for g in mesh_.vertex_groups]
bone = [names[v.groups[0].group] for v in mesh_.data.vertices]
posed = mesh_.evaluated_get(bpy.context.evaluated_depsgraph_get())


def only(bones, matrix, keep=lambda p: True):
    """The parts on these bones, in the pose of the idle, moved to their place on the sticker."""
    me = bpy.data.meshes.new_from_object(posed, preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v, b in zip(list(bm.verts), bone) if not (b.startswith(bones) and keep(v.co))], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('icon', me)
    s.collection.objects.link(o)
    o.matrix_world = matrix
    return o


# the head, and the top of the wheel it sits on, a little smaller so the face stays the point
TOP = Matrix.Translation((0, 0, 1.5)) @ Matrix.Scale(1.45, 4) @ Matrix.Translation((0, 1.2, -33.35))
face_ = only(('eel_',), TOP)
wheel = only(('wheel',), Matrix.Translation((0, 6, -4.9)) @ Matrix.Scale(.60, 4) @ Matrix.Translation((0, 0, -24.6)))
mesh_.hide_render = True
snap('icon', view(6, 3), points([face_, wheel], 4), pad=1.06)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
