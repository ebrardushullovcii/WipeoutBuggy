"""Big Phony's bag moves side by side, a close-up of his hand and the flight of the bag: python phony_pictures.py [hands gloves grip flight] [px] -> work/<name>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
sys.path.insert(0, HERE)
WANT = [a for a in sys.argv[1:] if not a.isdigit()] or ['hands', 'gloves', 'grip', 'flight']
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600); sys.argv = ['blender', '--']
import phony                                                            # noqa: E402
from stage import bpy, model, radians, shoot, simple, tower, V, Matrix, sin, cos    # noqa: E402  the stage of decoy-tower

g = model(); sc = bpy.context.scene; simple(sc)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.getenv('SPP', '32')); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 16
with bpy.data.libraries.load(HOME + '/nanas-handbag.blend') as (x, y): y.objects = [n for n in x.objects if n in phony.BAGS or n.endswith(('_Rig', '_Mesh'))]
for o in y.objects:
    sc.collection.objects.link(o); o.hide_render = True
    if o.name in phony.BAGS: o.location = (0, 0, 0)


def baked(bag, clip, frame):
    o, r = bpy.data.objects[bag + '_Mesh'], bpy.data.objects[bag + '_Rig']
    for t in r.animation_data.nla_tracks: t.mute = t.name != '%s_%s' % (bag, clip)
    sc.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); return me


def put(me, m): o = bpy.data.objects.new('piece', me); sc.collection.objects.link(o); o.matrix_world = m


def him(x, a, s, clip, t, bag, yaw=-20):
    p, show, hide = phony.pose(g, clip, t, 0, s >= 3); T = tower(g, a, s, (x, 0, 0), yaw, p, show, hide); bpy.context.view_layer.update(); m = phony.bag_at(g, clip, t, bag)
    if m: put(baked(bag, 'Held', 1), T[phony.on(clip)].matrix_world @ m)


def row(name, items, gap, look, height):
    n = len(items)
    for i, it in enumerate(items): him((i - (n - 1) / 2) * gap, *it)
    w = n * gap + 2; shoot(HOME + '/work/%s.png' % name, (0, -150, 10), (0, 0, look), 36 * 150 / w, (PX, int(PX * height / w)))


# superstar tier, stuntman tier, clip, time, bag
if 'hands' in WANT: row('phony-hands', [(5, 0, 'BagTake', .62, 'HandbagBig'), (5, 0, 'BagHold', 0, 'HandbagBig'), (5, 0, 'BagThrow', .62, 'HandbagBig'), (5, 0, 'BagThrow', 1.06, 'HandbagBig'), (5, 0, 'BagThrow', 1.38, 'HandbagBig')], 17.5, 13, 27.5)
elif 'gloves' in WANT: row('phony-gloves', [(0, 1, 'BagPunch', .72, 'Purse'), (0, 5, 'BagPunch', .5, 'HandbagBig'), (0, 5, 'BagPunch', .84, 'HandbagBig'), (0, 5, 'BagPunch', 1.05, 'HandbagBig'), (6, 0, 'BagShop', .62, 'HandbagBig')], 17, 13, 27.5)
elif 'grip' in WANT:
    him(0, 4, 0, 'BagHold', 0, 'HandbagSmall', 0) if 'small' in WANT else him(0, 5, 0, 'BagHold', 0, 'HandbagBig', 0)
    v = V((sin(radians(24)) * cos(radians(5)), -cos(radians(24)) * cos(radians(5)), sin(radians(5)))); tgt = V((2.4, -4.4, 7.0)); shoot(HOME + '/work/phony-grip.png', tgt + v * 60, tgt, 36 * 60 / 9.5, (PX, PX))
elif 'flight' in WANT:
    fly = [(-10.5, 8.6, 'Fly', 25), (-7.0, 9.4, 'Fly', 4), (-3.4, 9.0, 'Fly', 9), (.0, 7.4, 'Fly', 14), (3.0, 4.6, 'Fly', 19), (5.4, 0, 'Land', 3), (9.2, 0, 'Land', 8), (13.0, 0, 'Land', 14), (16.8, 0, 'Idle', 1)]
    for x_, z_, c_, f_ in fly: put(baked('HandbagBig', c_, f_), Matrix.Translation((x_, 0, z_)) @ Matrix.Rotation(radians(38), 4, 'Z'))
    shoot(HOME + '/work/handbag-flight.png', (3, -90, 9), (3, 0, 5.9), 36 * 90 / 33, (PX, PX // 2))
