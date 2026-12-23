"""Builds grabby-water.blend with the full and two lighter meshes, plus grabby-water.glb, -lod1.glb and -lod2.glb: python package.py

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/hands.py', encoding='utf8').read())

SET = 'grabby-water'
LODS = {'GrabbyWater_Mesh': (.32, .105), 'DizzyRing_Mesh': (.40, .18)}
begin()
collection('01 Water hands'); build_hands()
collection('02 Dizzy ring'); dizzy().location = (8, 0, 2)
s = bpy.context.scene
s.render.fps = 30
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
exec(steps[steps.index('DEL=list'):].replace("LODS=globals().get('LODS',{})", '').replace("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"))
