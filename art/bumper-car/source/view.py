"""Quick pictures of work/raw.blend, or of the finished file with 'done': view.py views... Pictures go to work/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=ROOT + ('/bumper-car.blend' if 'done' in a else '/work/raw.blend')); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
if 'nana' in a:
    with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = C
    for o in y.objects: o.hide_render = not (o == rig or o.type == 'MESH' and o.find_armature() == rig)
for k in a:
    if k in SHAPES: pose(O, ring={k: 1}, pole=(270 if k == 'Squash_Front' else 90, 12))
VIEW = dict(hero=((-3.7, -5.4, 2.2), (0, 0, 1.40), 44), front=((0, -7.4, 1.5), (0, 0, 1.3), 52), side=((7.4, 0, 1.5), (0, 0, 1.4), 50), chase=((0, 6.0, 3.2), (0, -2.0, 1.2), 24), rear=((-3.5, 5.2, 2.6), (0, .1, 1.4), 44), rear2=((3.4, 4.7, 2.5), (0, .1, 1.3), 48), top=((0, -.01, 9), (0, 0, 1), 60), face=((-1.2, -4.2, 1.5), (0, -.9, .9), 60), dash=((.12, .20, 1.62), (.14, -.5, .92), 20), hat=((2.2, -1.4, 1.75), (.5, .4, 2.3), 45), low=((-2.2, -3.2, .25), (0, 0, .55), 45), wheel=((-3.0, -1.6, .35), (-.5, -.6, .35), 60))
for v in a:
    if v in VIEW: quick(ROOT + '/work/look_%s.png' % v, *VIEW[v], size=(720, 480), samples=8); print('RESULT', v, flush=True)
