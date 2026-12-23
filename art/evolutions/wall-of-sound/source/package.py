"""Builds wall-of-sound.blend with the full and two lighter meshes, plus wall-of-sound.glb, -lod1.glb and -lod2.glb: python package.py

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'tower.py'), encoding='utf8').read())

LODS = {'SpeakerTower_A_Mesh': (.36, .13), 'SpeakerTower_B_Mesh': (.36, .13)}
KEEP = ('molehead',)                            # the face keeps more of its points
begin()
collection('Pieces'); tower('A'); tower('B').location = (6, 0, 0)
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
SET = 'wall-of-sound'
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
for a, b in (("LODS=globals().get('LODS',{})", ''), ("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"), ('*4096', '*2048')):
    assert a in steps, a                                                        # this atlas is 2048, theirs is 4096
    steps = steps.replace(a, b)
exec(steps[steps.index('DEL=list'):])
