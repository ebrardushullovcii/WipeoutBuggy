"""Builds springboard.blend or aim.blend with the full and two lighter versions, and the .glb files: python package.py springboard|aim

The lighter versions are built, not thinned out, so the board keeps bending in one curve. The save without private paths comes from super-weapons.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SET = sys.argv[-1]
__file__ = os.path.join(HERE, 'kit.py')
exec(open(__file__, encoding='utf8').read())
exec(open(os.path.join(HERE, SET + '.py'), encoding='utf8').read())
begin()
collection('01 Springboard' if SET == 'springboard' else '01 Aim')
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
if SET == 'springboard':
    LODS = springboard()
    for t in bpy.data.objects['Springboard_Rig'].animation_data.nla_tracks: t.mute = t.name != 'Board_Hold'
else: LODS = aim_marks()
s.frame_set(1)
own = list(COL.objects)
for detail, objects in LODS.items():
    for o in objects:
        o.data.validate()
        if detail: o.hide_render = True; o.hide_set(True)
        print('OUT', o.name, tris(o), 'triangles', len(o.find_armature().data.bones) if o.find_armature() else 0, 'bones', [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
for a in bpy.data.actions: a.use_fake_user = True
collection('Studio (not exported)')
for name, angle, energy, colour in (('Key', (46, 0, -34), 3.6, (1, .94, .84)), ('Rim', (-60, 0, 20), 2, (.8, .95, 1))):
    l = bpy.data.lights.new(name, 'SUN'); l.energy, l.color, l.angle = energy, colour, .2
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.rotation_euler = [radians(a) for a in angle]
s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
for m in list(bpy.data.materials):
    if not m.users: bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
tidy['tidy_save'](os.path.join(HOME, SET + '.blend'))

for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = False
for detail, objects in LODS.items():
    for o in own: o.hide_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    for o in own: o.select_set(o.type != 'MESH' or o in objects)
    name = SET + ('' if detail == 0 else '-lod%d' % detail)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HOME, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=detail == 0, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_extras=True, export_image_format='AUTO')
print('OUT saved', SET)
