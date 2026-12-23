"""Outline check in plain colours. blender -b -P block.py -- [views]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kids, carrier, hunter, kite
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
Paint.flat = True; S = reset()
def load(path, names=None, loc=(0, 0, 0), ang=0, f=1):
    with bpy.data.libraries.load(os.path.join(ART, path)) as (x, y): y.objects = x.objects
    for o in y.objects: S.collection.objects.link(o)
    S.frame_set(f)
    for o in y.objects:
        if not o.parent: o.location = V(o.location) + V(loc); o.rotation_euler.z += ang
O = {'small': kids.small().build('small'), 'carrier': carrier.carrier().build('carrier'), 'hunter': hunter.hunter().build('hunter'), 'kite': kite.kite().build('kite')}
if 'alone' in a:
    for n, o in O.items():
        for q in O.values(): q.hide_render = q is not o
        h = max(v.co.z for v in o.data.vertices); w = max(v.co.length for v in o.data.vertices); d = w * 3.1
        for tag, ang in (('front', -25), ('back', 155), ('side', 80)): t = V((0, 0, h * .5)); look(WORK + '/block-%s-%s.png' % (n, tag), t + V((sin(radians(ang)) * -d, -cos(radians(ang)) * d, h * .22)), t, 50, (700, 700))
    sys.exit()
load('surfers/surfer.blend', loc=(-6.6, 0, 0)); load('surfers/tower-breaker.blend', loc=(-4.4, 0, 0))
for n, x, z in (('small', -8, 0), ('carrier', -1.2, 0), ('hunter', 2.1, 0), ('kite', 6, 1.5)): O[n].location = (x, 0, z)
look(WORK + '/block-line-front.png', (-1, -24, 4), (-1, 0, 2.6), 48, (1600, 700)); look(WORK + '/block-line-back.png', (-1, 24, 4), (-1, 0, 2.6), 48, (1600, 700)); look(WORK + '/block-line-60m.png', (-1, -60, 6), (-1, 0, 2.6), 60, (1100, 500))
