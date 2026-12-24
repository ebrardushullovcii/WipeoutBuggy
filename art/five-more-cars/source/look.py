"""Quick look before baking: look.py <car> views... [SPP=8]. Pictures go to work/."""
import importlib, sys
from base import *
car = importlib.import_module(sys.argv[1]); reset(); A = car.parts(); O = car.place(A)
print('RESULT triangles', {k: tri_count(o) for k, o in O.items()}, sum(tri_count(o) for o in O.values()))
VIEW = dict(hero=((3.4, -5.2, 2.5), (0, -.15, .95), 50), side=((-8, 0, 1.4), (0, 0, 1.0), 55), chase=((0, 7.4, 3.6), (0, -.5, .9), 45), rear=((-3.3, 5.0, 2.5), (0, .1, .95), 50), front=((0, -7.5, 1.6), (0, 0, 1.0), 55), top=((0, -.01, 9), (0, 0, .9), 55), face=((.9, -4.4, 1.7), (0, -1.0, 1.0), 55), dash=((.35, 1.7, 2.3), (0, -.3, 1.1), 35), low=((-2.6, -3.4, .3), (0, -.15, .5), 50))
if 'drv' in sys.argv:
    with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
    rig = next(o for o in y.objects if o.type == 'ARMATURE')
    for o in y.objects:
        if o == rig or o.type == 'MESH' and o.find_armature() == rig: bpy.context.scene.collection.objects.link(o)
    rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = car.C
bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw-%s.blend' % sys.argv[1])
for v in sys.argv[2:]:
    if v in VIEW: quick(WORK + '/%s_%s.png' % (sys.argv[1], v), *VIEW[v], size=(800, 600), samples=int(os.environ.get('SPP', 8)))
print('RESULT done')
