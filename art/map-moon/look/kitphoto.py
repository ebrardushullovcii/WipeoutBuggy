"""Pictures of single pieces on a plain background, to judge them close up.

  python look/kitphoto.py -- [name ...]        PCT, SPP and OUT are optional. Prints how many triangles each one has"""
import os, sys
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('look').resolve()))
import bpy
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True); import pieces as P
ALL = dict(swan=(P.swan, -62), swan_side=(P.swan, 20), lever=(P.lever, -14), arm=(P.lever_arm, -14), jumper=(P.jumper, -18), arch=(P.race_arch, 62), peak1=(lambda: P.peak(0), -20), peak2=(lambda: P.peak(1), -20), peak3=(lambda: P.peak(2), -20), grater=(P.grater, -28), bucket=(P.bucket, -12), throne=(P.fishbowl, -18), knife=(P.knife, -20), puff=(lambda: P.puff(0), -20), earth=(P.earth, 0), milk=(P.milk, -30),
           cracker=(lambda: P.cracker(1), -30), pad=(P.pad, 0), burp=(P.burp, 0), crumbs=(lambda: P.crumbs(0), 0), popcorn=(lambda: P.popcorn(0), 0), beach=(P.beach, -25), chair=(P.chair, 40), flag=(P.flag, -15), meter=(P.meter, -15), mouse=(P.mouse, -35), car=(P.moon_buggy, -35), sign=(lambda: P.sign('no sea', ['SEA OF TRANQUILITY', 'NO SWIMMING.', 'NO SEA.'], (5.6, 2.9)), -10))
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = int(os.getenv('SPP', '24')); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = s.render.resolution_y = 900; s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .24, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1; l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3.4; l.data.angle = .06; l.rotation_euler = (.85, -.35, -.5); s.collection.objects.link(l); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 60; c.data.clip_end = 9000
for n in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) or ALL:
    make, a = ALL[n]; me = make(); me.calc_loop_triangles(); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); q = [V(k) for k in o.bound_box]; lo, hi = V([min(k[i] for k in q) for i in range(3)]), V([max(k[i] for k in q) for i in range(3)]); lo.z = max(lo.z, -.35 * hi.z) if n not in ('earth', 'milk', 'puff') else lo.z; m = (lo + hi) / 2; r = (hi - lo).length / 2
    a = radians(a); d = V((-sin(a), -cos(a), .32 if n not in ('pad', 'burp', 'cracker', 'earth') else (.9 if n != 'earth' else 0))).normalized(); c.location = m + d * r * 3.6; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); print('PIECE %-10s %6d triangles  %s m' % (n, len(me.loop_triangles), ' x '.join('%.1f' % k for k in hi - lo)), flush=True)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/kit'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
