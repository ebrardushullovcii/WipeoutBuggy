"""Builds conga-line.blend with the full and two lighter meshes, plus conga-line.glb, -lod1.glb and -lod2.glb: python package.py

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'bandleader.py'), encoding='utf8').read())

LODS = {'Bandleader_Mesh': (.36, .13), 'CongaDrum_Mesh': (.40, .16), 'CongaDrum_RoofArms': (.50, .25), 'CongaDrum_BumperArms': (.50, .25), 'CongaPlume_Mesh': (.40, .16), 'CongaStage_Mesh': (.40, .16)}
KEEP = ('head',)                            # the face keeps more of its points
begin()
collection('Pieces'); bandleader(); plume().location = (3, 0, 0); stage().location = (8, 0, 0)
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
SET = 'conga-line'
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
for a, b in (("LODS=globals().get('LODS',{})", ''), ("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"), ('*4096', '*2048')):
    assert a in steps, a                                                        # this atlas is 2048, theirs is 4096
    steps = steps.replace(a, b)
exec(steps[steps.index('DEL=list'):])
