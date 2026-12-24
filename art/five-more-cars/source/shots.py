"""Pictures of a car with its own driver in it: shots.py <car> out.png <view>... [raw] [SPP=24 SIZE=1000x750]. raw takes the car before its paint was baked."""
import sys
from base import *
import importlib
PAIR = dict(snow_cat='brrnard', popcorn_harvester='scaredy-crow', runaway_piano='bella-forte', lost_luggage='captain-jetlag', flying_saucer='auntie-gravity')
VIEW = dict(hero=((3.5, -5.3, 2.6), (0, -.15, 1.05), 50), side=((-8, 0, 1.4), (0, 0, 1.1), 55), chase=((0, 7.4, 3.6), (0, -.5, 1.0), 45), rear=((-3.3, 5.0, 2.7), (0, .1, 1.05), 50), face=((1.1, -4.2, 2.1), (0, -.1, 1.45), 60), front=((0, -7.5, 1.9), (0, 0, 1.1), 55))
which = sys.argv[1]; kebab = which.replace('_', '-'); raw = 'raw' in sys.argv; car = importlib.import_module(which)
bpy.ops.wm.open_mainfile(filepath=WORK + '/raw-%s.blend' % which if raw else ART + '/%s/%s.blend' % (kebab, kebab))
for c in bpy.context.scene.collection.children:
    if 'LOD' in c.name: c.hide_render = True
for o in [o for o in bpy.context.scene.objects if o.type == 'ARMATURE' or o.type == 'MESH' and o.find_armature()]: bpy.data.objects.remove(o)
d = PAIR[which]
with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
rig = next(o for o in y.objects if o.type == 'ARMATURE')
for o in y.objects: bpy.context.scene.collection.objects.link(o)
rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = car.C; bpy.context.scene.frame_set(int(os.environ.get('FRAME', 9)))
w, h = map(int, os.environ.get('SIZE', '1000x750').split('x'))
for v in sys.argv[3:]:
    if v in VIEW: quick(sys.argv[2].replace('%', v), *VIEW[v], size=(w, h), samples=int(os.environ.get('SPP', 20)))
print('RESULT done')
