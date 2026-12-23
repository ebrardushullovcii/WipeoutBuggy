"""Quick look before baking: look.py views... Pictures go to work/. A view can carry a pose: face:blower=28"""
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = [q for q in sys.argv[1:] if q != '--']; reset()
if a and a[0] == 'again':                       # the last build, only other pictures
    a = a[1:]; bpy.ops.wm.open_mainfile(filepath=ROOT + '/work/raw.blend'); O = {o.name: o for o in bpy.data.objects if not o.name.startswith(('PROJ', 'QL'))}
else: A, R = parts(); print('RESULT shock lengths', eye('F'), eye('R')); O = place(A, R); keys(O['Umbrella'])
print('RESULT TRIS', sum(tri_count(o) for o in O.values() if o.type == 'MESH')); os.makedirs(ROOT + '/work', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/raw.blend')
VIEW = dict(hero=((-5.2, -7.0, 2.7), (0, -.15, .85), 50), side=((9.5, 0, 1.3), (0, -.05, 1.0), 50), chase=((0, 7.4, 3.8), (0, -.6, .9), 42), rear=((4.2, 5.6, 2.6), (0, .7, 1.0), 48), face=((-1.7, -5.2, 1.7), (0, -1.6, .85), 50), top=((0, -.01, 9), (0, 0, .5), 45), motor=((2.6, -1.5, 2.4), (0, .7, 1.35), 50), low=((2.2, -5.5, .45), (0, -.4, .9), 40), engine=((-1.3, -2.6, 2.2), (0, .5, 1.6), 50), tail=((.9, 5.4, 1.6), (0, 1.8, .95), 50), seat=((-1.0, -2.3, 2.3), (0, -.5, .9), 45), front=((-1.7, -4.3, 1.1), (-.35, -2.5, .5), 55), wheel=((4.3, 2.6, 1.3), (1.0, 1.55, .85), 60))
for v in a:
    n, *q = v.split(':'); [o.__setattr__('hide_render', 'rack' not in q) for k, o in O.items() if k.startswith('Rack_')]; q = [x for x in q if x != 'rack']; pose(O, **{k: eval(x) for k, x in (s.split('=') for s in q)}); quick(ROOT + '/work/look_%s.png' % n, *VIEW[n.rstrip('0123456789')], size=(960, 640), samples=16); print('RESULT', n, flush=True)
