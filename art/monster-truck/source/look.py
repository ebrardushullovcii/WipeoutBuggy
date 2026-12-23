"""Quick look before baking: look.py views... Pictures go to work/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; reset(); A, R = parts(); O = place(A, R)
print('RESULT TRIS', sum(tri_count(o) for o in O.values()))
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/raw.blend')
VIEW = dict(hero=((5.6, -8.2, 3.3), (0, -.1, 1.45), 50), front=((0, -10.5, 2.2), (0, 0, 1.5), 55), side=((11, 0, 2.0), (0, 0, 1.45), 52), chase=((0, 9.4, 5.0), (0, -.6, 1.5), 42), rear=((-5.4, 7.6, 3.4), (0, 0, 1.5), 50), low=((1.5, -7.5, .35), (0, 0, 1.5), 38), top=((0, -.01, 13), (0, 0, 1), 45), face=((1.6, -6.0, 2.1), (0, -2.2, 1.7), 55))
for v in a:
    if v == 'none': continue
    if v == 'low': [setattr(o, 'location', o.location + V((0, 0, 1.4))) for o in O.values()]
    quick(ROOT + '/work/look_%s.png' % v, *VIEW[v], size=(960, 640), samples=20)
    if v == 'low': [setattr(o, 'location', o.location - V((0, 0, 1.4))) for o in O.values()]
print('RESULT done')
