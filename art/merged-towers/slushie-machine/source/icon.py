"""The sticker: the brain freeze and what caused it, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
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

PENGUIN = ('penguin_head', 'penguin_cap', 'penguin_eye', 'penguin_pupil', 'penguin_lid', 'beak', 'tongue', 'brain_ice', 'penguin_mitten')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/slushie-machine.blend') as (there, here): here.objects = ['SlushieMachine', 'SlushieMachine_Mesh']
rig, mesh_ = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Slushie_Attack'
s.frame_set(50)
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


def of_cup(b, bit):
    """The cup without its dome and the signs in front of it."""
    low = min(v.co.z for v in bit)
    if b not in ('root', 'peak') or low < 8.9 or b == 'root' and low > 20.7: return False
    return all(hypot(v.co.x, v.co.y) < (5.7 if v.co.z > 12.3 else 3.6 + (v.co.z - 8.95) * .14) for v in bit)


turn = lambda z, x=0: Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(x), 4, 'X')
back = lambda x, y, z: Matrix.Translation((-x, -y, -z))
him = only(lambda b, bit: b.startswith(PENGUIN), Matrix.Translation((2.0, 0, .9)) @ turn(-8) @ Matrix.Scale(1.22, 4) @ back(9, 0, 13))
where = Matrix.Translation((-2.9, -6.2, .1)) @ turn(6) @ Matrix.Rotation(radians(-8), 4, 'Y') @ Matrix.Scale(.50, 4) @ back(0, 0, 16.5)
cup = only(of_cup, where)
mesh_.hide_render = True
snap('icon', view(4, 4), points([him, cup], 4), pad=1.08)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
