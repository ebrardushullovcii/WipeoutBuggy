"""Builds alien-abduction.blend with the full and two lighter meshes, plus alien-abduction.glb, -lod1.glb and -lod2.glb.

python package.py          The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
for part in ('mothership', 'mumphone'):
    exec(open(HERE + '/%s.py' % part, encoding='utf8').read())

SET = 'alien-abduction'
LODS = {'Mothership_Mesh': (.32, .125), 'Mothership_Beam': (.60, .30), 'MumPhone_Mesh': (.35, .12), 'MumPhone_HitchArms': (.50, .25)}
KEEP = ('receiver',)
begin()
collection('01 Mothership'); mothership()
collection('02 Mum on the phone'); mumphone().location = (12, 0, 0)
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
# her eyes, hands and curlers are what makes her readable from far away, so the lightest version only drops what is smaller than 70 cm
assert 'else .075)' in steps
steps = steps.replace('else .075)', "else .040 if 'Mothership' in o.name else .075)")
exec(steps[steps.index('DEL=list'):].replace("LODS=globals().get('LODS',{})", '').replace("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"))
