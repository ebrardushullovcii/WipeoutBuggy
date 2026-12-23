"""Builds bouncy-whale.blend with the full and two lighter meshes, plus bouncy-whale.glb, -lod1.glb and -lod2.glb: python package.py

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/whale.py', encoding='utf8').read())

SET = 'bouncy-whale'
LODS = {'BouncyWhale_Mesh': (.32, .10), 'BouncyWhale_Bubble': (.45, .20)}
KEEP = ('mask', 'lid_L', 'lid_R')
begin()
collection('01 Bouncy whale'); build_whale()
s = bpy.context.scene
s.render.fps = 30
s.frame_start, s.frame_end = 1, 60
for t in bpy.data.objects['BouncyWhale_Rig'].animation_data.nla_tracks: t.mute = t.name != 'Bouncy_Nap_Loop'
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
exec(steps[steps.index('DEL=list'):].replace("LODS=globals().get('LODS',{})", '').replace("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"))
