"""All six in one picture, for size and idea. blender -b -P rough.py -- duck,wheel,... [percent] [samples]"""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import base, duck, gnome, wheel, castle, leap, cart
a = sys.argv[sys.argv.index('--') + 1:] + ['']; want = a[0].split(','); SPP = int(a[1] or 16)
def move(f, at, turn=0):
    e = bpy.data.objects.new(f.name, None); bpy.context.scene.collection.objects.link(e); [setattr(p['ob'], 'parent', e) for p in f.parts.values() if not p['ob'].parent]; e.location = at; e.rotation_euler = (0, 0, radians(turn)); return e
def go(n):
    reset(); forget(); t = time.time()
    if n == 'duck':
        p = duck.pond(); d = duck.duck().nest(); d.pose(Head=(-10, 0, 12)); move(p, (3.2, 2.4, 0)); move(d, (3.75, 4.3, .2), -10); ne = duck.nest(); move(ne, (-4.6, .6, 0)); d2 = duck.duck().nest(); move(d2, (-4.6, .6, .30), 10); th = duck.throne().nest(); move(th, (-.55, -2.3, 2.06), 35); d3 = duck.duck().nest(); d3.pose(Head=(-8, 0, 25)); move(d3, (-.55, -2.3, 2.06 + 1.42), 35); buggy((-.8, -2.7, 0), 35); T = p.tris(), d.tris(), ne.tris(), th.tris(); cam = ((1.5, -19, 6.0), (-.2, 0, 1.5), 50)
    if n == 'wheel': f = wheel.wheel().nest(); f.pose(Wheel=(0, 11, 0)); move(f, (0, 0, 0)); buggy((0, -.4, .3), 180 - 22); T = f.tris(),; cam = ((-7.5, -21, 5.2), (0, 2, 4.2), 45)
    if n == 'castle': f = castle.castle().nest(); move(f, (0, 0, 0), 0); buggy((0, 0, 2.72), 28); surfer(('surfer-coco_LOD0',), (-7.4, -10.0, castle.height(12.4)), 150); T = f.tris(),; cam = ((-9, -34, 13), (0, 0, 2.6), 48)
    if n == 'leap':
        T = 0; buggy((-9.3, 0, 9.0), -80).rotation_euler = (radians(8), 0, radians(-100))
        for i in range(5):
            h = leap.hoop(i + 1).nest(); q = V((-3.0 + i * 5.2, 0, 8.6 - .30 * i - .62 * i * i)); e = move(h, q, 0); e.rotation_euler = (radians(8 + 11 * i), 0, radians(-78)); T += h.tris()
            for s in (1, -1): g = leap.gull('G%d%s' % (i, 'ab'[s > 0])).nest(); g.pose(Wing_L=(0, -28 + 20 * i, 0), Wing_R=(0, 28 - 20 * i, 0), Head=(0, 0, 12 * s)); k = move(g, e.location + e.rotation_euler.to_matrix() @ V((s * 1.55, 0, 6.35)), 100); k.scale = (1.7,) * 3; T += g.tris()
        b = kit.Mesh(); b.box((-13.4, 0, 2.0), (4.6, 6, 6.6), M('stone'), .8); b.box((-13.4, 0, 8.7), (4.8, 6.2, .22), M('moss'), .2); b.build('cliff'); s = leap.sign(); move(s, (-11.6, -4.2, 8.9), 20); j = leap.jury(); move(j, (4.5, -9.5, 0), -8)
        for i, x in enumerate((-1.2, 0, 1.2)): g = leap.gull('J%d' % i).nest(); g.pose(Head=(-28 + 14 * i, 0, 0), Beak=(24, 0, 0), Wing_L=(0, 62, -40), Wing_R=(0, -62, 40)); q = move(g, (4.5 + x * .99, -9.15 - x * .14, 1.75), -8); q.scale = (1.5,) * 3
        T = T, s.tris(), j.tris(); cam = ((3.5, -39, 7.5), (1.6, 0, 6.0), 45)
    if n == 'cart':
        f = cart.cart().nest(); move(f, (0, 0, 0), 32); T = f.tris(), tri_count(f.parts['Cockpit']['ob']); surfer(('surfer-coco_LOD0',), (-3.0, .6, 0), 15)
        o = cart.wheel().build('find'); o.location = (3.0, -1.5, .62); o.rotation_euler = (0, radians(-12), radians(60)); b = cart.bricks().build('b'); b.location = (3.0, -1.5, -.36); cam = ((1.2, -11.5, 3.0), (.1, 0, 1.15), 62)
    if n == 'gnome': f = gnome.gnome().nest(); move(f, (0, 0, .06), 0); T = f.tris(),; buggy((3.0, 4.4, 0), 40); cam = ((.75, -3.5, 1.0), (-.12, 0, .58), 55)
    print('RESULT', n, 'tris', T, round(time.time() - t, 1), 's', flush=True); quick(ROOT + '/work/rough-%s.png' % n, *cam, size=(960, 640), samples=SPP); print('RESULT shot', n, round(time.time() - t, 1), 's', flush=True)
for n in want: go(n)
