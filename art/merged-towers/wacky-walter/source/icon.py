"""The sticker: Walter says hi with both hands, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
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
with bpy.data.libraries.load(HOME + '/wacky-walter.blend') as (there, here): here.objects = ['WackyWalter', 'WackyWalter_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Walter_Attack'
s.frame_set(20)
names = [g.name for g in mesh_.vertex_groups]
bone = [names[max(v.groups, key=lambda g: g.weight).group] for v in mesh_.data.vertices]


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


def upright(name, at, turn, size):
    """Moves a bone to a place on the sticker and turns what hangs on it straight."""
    b = rig.pose.bones[name]
    now = b.matrix @ b.bone.matrix_local.inverted()
    straight = Matrix.Translation(b.bone.head_local) @ now.to_quaternion().to_matrix().to_4x4().inverted() @ Matrix.Translation(-b.head)
    return Matrix.Translation(at) @ turn @ Matrix.Scale(size, 4) @ Matrix.Translation(-b.bone.head_local) @ straight


spin = lambda axis, a: Matrix.Rotation(radians(a), 4, axis)
face_ = ('walter_head', 'walter_mouth', 'walter_pupil', 'walter_brow', 'hair_')
head = only(lambda b, bit: b.startswith(face_), upright('walter_head', (0, 0, 0), spin('Y', 6) @ spin('Z', -8), 1))
left = only(lambda b, bit: b == 'walter_hand_L', upright('walter_hand_L', (-3.1, -1.2, 1.0), spin('Y', 62), 1.02))
right = only(lambda b, bit: b == 'walter_hand_R', upright('walter_hand_R', (3.5, -1.2, 1.6), spin('Y', -66), 1.02))
mesh_.hide_render = True
snap('icon', view(4, 4), points([head, left, right], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
