"""Builds <weapon>.blend with the full and two lighter meshes, plus <weapon>.glb, -lod1.glb and -lod2.glb: python package.py joyride|walkabout

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WEAPON = sys.argv[1]
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(SRC + '/%s.py' % WEAPON, encoding='utf8').read())

SET = WEAPON
begin(); collection(NAME); globals()[WEAPON]()
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read().replace('4096', str(SHEET_SIZE))
# small bits that make the piece readable from far away stay in, see SMALL in the model script
steps = steps.replace('else .075)', 'else globals().get("SMALL", .075))').replace("('eye','eyemad','dropit','walkies','news2')", ' KEEP_ART')
exec(steps[steps.index('DEL=list'):].replace("LODS=globals().get('LODS',{})", '').replace("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"))
