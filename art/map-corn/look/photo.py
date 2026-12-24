"""Pictures of the finished map, with the same car, camera and corn rules as source/photo.py, which this borrows.

  python look/photo.py [view ...]          from art/map-corn. PCT, SPP and OUT are optional"""
import os, sys
sys.argv = [sys.argv[0], '--', *sys.argv[1:]]
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS', 'corn-look.blend')))
code = open('source/photo.py').read()
for a, b in (("'Corn patch'", "'Corn_LOD0'"), ("'Corn patch • middle'", "'Corn_LOD1'"), ("'Corn patch • far'", "'Corn_LOD2'"), ("'Corn patch • flat'", "'CornFlat_LOD0'"), ("db.materials['Corn field • plain']", "db.materials['County enamel']"), ("'work/photo'", "'work/look'")): assert a in code; code = code.replace(a, b)
MORE_CAR = """
CAR |= {'gate-ship': (-216, 40, 172, 4.5, [], H, []), 'gate-bus': (-15, 222, 96, 4.5, [], H, []), 'gate-fair': (216, 100, 25, 4.5, [], H, []), 'gate-barn': (188, -128, -38, 4.5, [], H, []), 'race-gate': (0, 0, 0, 4, [], H, []), 'scarecrow': (0, 0, 0, 9, [], H, []), 'silo': (0, 0, 0, 7, [], H, []), 'ufo': (-112, 150, 113, 13, [], H, []), 'pies': (0, 0, 0, 1.2, [], H, [])}
def at_(n, x, y, d, deg, up): q = radians(deg); CAR[n] = (x - d * cos(q), y - d * sin(q), deg, up, [], H, [])
for i, n in enumerate(('gate-ship', 'gate-bus', 'gate-fair', 'gate-barn')): x, y, t, z = plan['gates'][i]; at_(n, x, y, 22, t + 180, 5)
x, y, t, z = plan['race_out']; at_('race-gate', x, y, 30, t, 5); at_('scarecrow', *plan['scarecrow'][:2], 34, 140 + 180, 13); at_('silo', *plan['silo'][:2], 34, 60, 11); at_('pies', *plan['kickers'][3][:2], 15, degrees(atan2(plan['kickers'][3][1], plan['kickers'][3][0])) + 160, 1.)
AIR |= {'high': ((-150, -470, 210), (0, 0, 0), 26, [], H), 'west': ((330, -60, 120), (0, 20, 0), 22, [], H)}
"""
i = code.index('want = sys.argv'); exec(compile(code[:i] + MORE_CAR + code[i:], 'source/photo.py', 'exec'))
