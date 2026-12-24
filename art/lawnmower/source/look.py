"""Quick look before baking: python look.py views... [SPP=8] Pictures go to work/."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
reset(); A, R = parts(); O = place(A, R); print('RESULT TRIS', sum(tri_count(o) for o in O.values())); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw.blend')
VIEW = dict(hero=((3.0, -4.9, 2.4), (0, -.05, .95), 55), side=((-7, 0, 1.3), (0, 0, .95), 60), left=((7, 0, 1.3), (0, 0, .95), 60), chase=((0, 5.4, 3.0), (0, -.2, .95), 45), rear=((-2.9, 4.6, 2.3), (0, .1, .95), 55), top=((0, -.01, 8), (0, 0, .9), 60), face=((.9, -3.6, 1.35), (0, -1.0, .80), 60), front=((0, -6, 1.4), (0, 0, 1.0), 60), low=((-2.4, -2.6, .25), (0, -.15, .35), 55), dash=((-.5, .9, 2.0), (-.05, -.6, 1.05), 40), gnome=((-.75, .9, 1.55), (-.265, -.6, 1.33), 95), full=((-2.9, 4.6, 2.3), (0, .1, .95), 55), deck=((-2.2, -.9, 1.3), (-.6, -.14, .3), 70), notch=((2.2, -.9, 1.5), (.6, -.14, .3), 70), trim=((-1.9, 2.4, 1.5), (-.85, .8, .85), 60), sign=((.4, 3.6, 1.6), (0, 1.3, 1.1), 65))
for v in ARGS:
    pose(O, full=v == 'full', flap=70 if v == 'deck' else 0, drop=0); quick(WORK + '/look_%s.png' % v, *VIEW[v], size=(960, 720), samples=int(os.environ.get('SPP', 10)))
print('RESULT done')
