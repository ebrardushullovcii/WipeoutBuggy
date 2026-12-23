"""The sticker, with the light and the edge of art/icons: python icon.py -> ../icon.png

The penguin holds the globe up and looks in. Gusto watches.
"""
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

PENGUIN = ('penguin_head', 'penguin_beak', 'penguin_lid', 'penguin_eye')
GLOBE = ('globe', 'snow_')
FAN = ('gusto_head', 'gusto_rotor', 'gusto_eye', 'gusto_lid', 'gusto_brow', 'gusto_moustache')
begin()
stage()
s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/snow-globe.blend') as (there, here): here.objects = ['SnowGlobe', 'SnowGlobe_Mesh', 'SnowGlobe_Glass']
rig, body, glass = here.objects
for o in here.objects: s.collection.objects.link(o)
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'SnowGlobe_Attack'
s.frame_set(100)


def only(source, bones, matrix, without=()):
    """The parts on these bones, in the pose of the shaking, moved to their place on the sticker."""
    names = [g.name for g in source.vertex_groups]
    bone = [names[v.groups[0].group] for v in source.data.vertices]
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(source.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v, b in zip(list(bm.verts), bone) if not b.startswith(bones) or b.startswith(without or '-')], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('icon', me)
    s.collection.objects.link(o)
    o.matrix_world = matrix
    return o


turn = lambda z, x=0, y=0: Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(x), 4, 'X') @ Matrix.Rotation(radians(y), 4, 'Y')
at = lambda bone: Matrix.Translation(-(rig.matrix_world @ rig.pose.bones[bone].matrix.translation))
print('OUT', [(b, [round(x, 1) for x in rig.pose.bones[b].matrix.translation]) for b in ('globe', 'penguin_head', 'gusto_head')])
ball = [only(o, GLOBE, at('globe'), ('globe_tag', 'snow_storm')) for o in (body, glass)]
bird = only(body, PENGUIN, Matrix.Translation((-5.4, 4.2, 2.6)) @ turn(-4) @ Matrix.Scale(1.42, 4) @ at('penguin_head'))
fan = only(body, FAN, Matrix.Translation((6.0, 4.6, .2)) @ turn(8) @ Matrix.Scale(1.10, 4) @ at('gusto_head'))

# one tourist large enough to be seen at 58 pixels
with bpy.data.libraries.load(HOME + '/surfer-shaken.blend') as (there, here): here.objects = [n for n in there.objects if n in ('Kip', 'surfer-crowd')]
kip = {o.type: o for o in here.objects}
for o in here.objects: s.collection.objects.link(o)
for t in kip['ARMATURE'].animation_data.nla_tracks: t.mute = t.name != 'Surfer_Trapped'
kip['ARMATURE'].animation_data.action = None
s.frame_set(22)
dg = bpy.context.evaluated_depsgraph_get()
tourist = bpy.data.objects.new('tourist', bpy.data.meshes.new_from_object(kip['MESH'].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
s.collection.objects.link(tourist)
m = tourist.data.materials[0] = tourist.data.materials[0].copy()                      # screaming, see faces.py
next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.name).image = bpy.data.images.load(HOME + '/work/crowd-screaming.png')
tourist.matrix_world = Matrix.Translation((.3, -1.4, -9.0)) @ turn(4, 0, 4) @ Matrix.Scale(5.8, 4)
for o in kip.values(): o.hide_render = True

for m in bpy.data.materials:                                                        # clearer glass than on the tower, for a small picture
    if m.name.startswith('M_SnowGlobe_Glass'):
        for n in m.node_tree.nodes:
            if n.type == 'MAP_RANGE': n.inputs['To Min'].default_value, n.inputs['To Max'].default_value = .02, .55

# a pale back in the glass, or the dark edge of the sticker shines through it
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=6.6)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < .5], context='VERTS')
me = bpy.data.meshes.new('pale')
bm.to_mesh(me)
bm.free()
m = bpy.data.materials.new('pale')
m.use_nodes = True
n = m.node_tree.nodes
e = n.new('ShaderNodeEmission')
e.inputs[0].default_value, e.inputs[1].default_value = (.36, .66, .88, 1), 1
m.node_tree.links.new(e.outputs[0], n['Material Output'].inputs[0])
me.materials.append(m)
s.collection.objects.link(bpy.data.objects.new('pale', me))
body.hide_render = glass.hide_render = True
snap('icon', view(0, 4), points(ball + [bird, fan], 4), pad=1.06)

sys.path.insert(0, ICONS)
from finish import finish                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
