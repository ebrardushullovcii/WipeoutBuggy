"""The hats on the finished tank, in the tank's own stage: python pictures.py <view> [hat ...]      PCT=50 SPP=16 for a quick look. -> ../work/

Views: pair (healthy and badly hurt, one picture each), driver (80 m away), far (200 m), floor (burst), back
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); VIEW = sys.argv[1]; WANT = sys.argv[2:]; sys.argv = ['x']
mine = {'__file__': HERE + '/fit.py', '__name__': 'fit'}
os.environ.setdefault('PCT', '100'); os.environ.setdefault('SPP', '48')
# the tank and its stage, exactly as in water-tank/source/shoot.py, but on the processor
TANK = os.path.normpath(HERE + '/../../water-tank/source'); G = {'__file__': TANK + '/shoot.py', '__name__': 'stage'}
exec(open(TANK + '/build.py', encoding='utf8').read(), G)
G['__file__'] = TANK + '/shoot.py'
stage = open(TANK + '/stage.py', encoding='utf8').read().replace("pr.compute_device_type='METAL'", "pr.compute_device_type='NONE'").replace("S.cycles.device='GPU'", "S.cycles.device='CPU'")
exec(stage, G)
exec(compile(open(HERE + '/fit.py', encoding='utf8').read(), 'fit.py', 'exec'), mine)
import bpy
from math import radians
from mathutils import Matrix, Vector as V
S = bpy.context.scene; WANT = WANT or list(mine['HATS']); os.makedirs(HERE + '/../work', exist_ok=True); shown = {}
S.render.use_persistent_data = True; S.render.threads_mode = 'AUTO'


def hat(name, place, level=0, yaw=0):
    key = (name, level); o = shown.get(key)
    if o is None: o = shown[key] = bpy.data.objects.new('hat', mine['mesh_of'](name, level)); S.collection.objects.link(o)
    for q in shown.values(): q.hide_render = q is not o
    o.matrix_world = Matrix.Rotation(radians(yaw), 4, 'Z') @ mine['PLACES'][place]; return o


def look(yaw):
    """The face turns, as it does in the game."""
    G['gog'].rotation_euler.z = radians(yaw)


def shoot(name, at_, to, lens, w=1600, h=1000):
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.resolution_percentage = int(os.environ['PCT']); G['camera'](at_, to, lens); S.render.image_settings.file_format = 'PNG'
    S.render.filepath = os.path.abspath(HERE + '/../work/%s.png' % name); bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)


if VIEW == 'pair':
    G['show'](0); G['baylights'](); G['CAMS'].extend([(30, -80, 0, 0, 24)]); G['plant'](900, (10, -40, 70))
    for n in WANT:
        for k, place in ((0, 'Hat_Up'), (2, 'Hat_Down')):
            G['show'](k); look(16); hat(n, place, yaw=16 if k else 0); shoot('pair-%s-%d' % (n, k), (34, -66, 31), (2.2, 0, 19.0), 50, 1000, 1000)
if VIEW in ('driver', 'far'):
    G['show'](0); G['baylights'](); d = 80 if VIEW == 'driver' else 200; p = V((.5, -.866, 0)).normalized() * d; G['CAMS'].extend([(p.x * 1.2, p.y * 1.2, 0, 0, 10)]); G['plant'](1500, (p.x * .7, p.y * .7, 60)); look(28)
    if VIEW == 'driver': G['buggy'](p.x, p.y, 180 + 30, G['H1'](p.x, p.y) + .05)
    for n in WANT:
        hat(n, 'Hat_Up'); q = p * (1.125 if d == 80 else 1); shoot('%s-%s' % (VIEW, n), (q.x, q.y, 4.4 + max(0, G['H1'](q.x, q.y))), (0, 0, 13 if d == 80 else 9), 30 if d == 80 else 40)
if VIEW == 'floor':
    G['show'](3); G['CAMS'].extend([(40, -86, 0, 0, 30)]); G['plant'](900, (10, -50, 70))
    for n in WANT: hat(n, 'Hat_Floor'); shoot('floor-%s' % n, (30, -96, 24), (13, 0, 11), 36)
if VIEW == 'back':
    G['show'](0); G['CAMS'].extend([(50, 60, 0, 0, 24)]); G['plant'](900, (30, 40, 70))
    for n in WANT: hat(n, 'Hat_Up'); shoot('back-%s' % n, (54, 48, 16), (2, 2, 17), 40, 1000, 1000)
