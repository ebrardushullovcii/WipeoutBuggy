"""Max on his day off: bathrobe, belt, slippers. a: his own paint, b: the spa's paint. Runs inside towers.py."""
import bpy
from math import *
from mathutils import Vector as V

X, Y, Z, F = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, -1, 0)); WAIST = b.WAIST
base = bpy.data.objects.new('MV_Base', None); bpy.context.scene.collection.objects.link(base); base['pivot'] = (0, 0, 0); P['MV_Base'] = base

# ---- legs: two wooden pegs in slippers that are far too fluffy
b.rod((0, 0, 3.2), (0, 0, 4.1), 1.2, 'walnut', 18)
for s in (1, -1):
    c = V((s * 1.35, -.45, b.STAGE)); b.rod(c + V((-s * .25, .45, .5)), (s * .9, 0, 3.5), .52, 'walnut', 16)
    b.slab(c + Z * .13, X, Y, Z, [(cos(t) * .98, sin(t) * 1.72) for t in [tau * i / 24 for i in range(24)]], .26, 'towelblue', .05, True)
    b.soft([(c + V((0, -.72, .62)), (.98, 1.02, .58)), (c + V((0, .55, .42)), (.72, .8, .26))] + [(c + V((.62 * cos(q), -.75 + .62 * sin(q), .92)), (.34, .34, .30)) for q in [tau * i / 6 for i in range(6)]], 'towel', .16, 3, rep=2)
    b.ball(c + V((0, -1.35, 1.12)), (.34, .34, .34), 'towelblue', 12, 8)                                     # pompom
b.done('MV_Legs', V((0, 0, b.STAGE)), 'MV_Base')

# ---- the cabinet, seen where the robe is open, and a drawing of three hairs on his chest
a.cabinet(4.0, 10.2, k=10); a.rod((0, .1, 9.9), (0, .1, 10.35), .95, 'rub', 22)
for z in (10.12, 10.28): a.ring((0, .1, z), Z, .95, .09, 'rub', 22, 6)
for x in (-.22, 0, .22): a.pipe([V((x, -1.70, 8.75)), V((x + .10, -1.86, 8.92)), V((x + .02 + x * .6, -1.90, 9.12)), V((x * 2.2, -1.80, 9.20))], .035, 'rub', 5)
a.done('MV_Torso', WAIST, 'MV_Legs')

# ---- the robe
GAP = [(3.2, .12), (4.6, .12), (5.6, .12), (6.4, .55), (7.4, 1.10), (8.4, 1.42), (9.4, 1.30), (10.2, .72)]; tree = []
b.jacket('MV_Robe', 'towel', 'towelblue', lapels=False, pocket=False, gap=GAP); robe = P['MV_Robe']
from mathutils.bvhtree import BVHTree
t = BVHTree.FromPolygons([v.co + WAIST for v in robe.data.vertices], [p.vertices[:] for p in robe.data.polygons])
for s in (1, -1):                                             # a shawl collar as thick as a pool noodle
    pts = []
    for z in (5.45, 6.2, 7.0, 7.8, 8.6, 9.3, 9.9, 10.25): x = b.table(z, GAP)[0] + .30; q = t.ray_cast(V((s * x, -6, z)), Y)[0] or V((s * x, -1.2, z)); pts.append(q + V((0, -.02, 0)))
    pts += [V((s * 1.25, -.2, 10.55)), V((s * .75, 1.0, 10.62)), V((0, 1.25, 10.62))]; b.pipe(b.catmull(pts, 3), b.smooth1([.16, .30, .38, .42, .42, .40, .38, .34, .32, .30, .30], 3), 'towelblue', 11, flat=.6, vrep=4)
for sx in (-1.9,):                                            # a towelling flower on the chest, where the name tag was
    q = t.ray_cast(V((sx - .55, -6, 7.9)), Y)[0]
    for i in range(6): u = tau * i / 6; b.ball(q + V((.30 * cos(u), -.10, .30 * sin(u))), (.23, .13, .23), 'petal', 9, 6)
    b.ball(q + F * .16, (.18, .13, .18), 'duck', 10, 6)
rows = []; n = 40
for z, w, d in ((4.55, 2.05, 1.62), (4.1, 2.16, 1.74), (3.6, 2.30, 1.88), (3.1, 2.44, 2.0), (2.72, 2.54, 2.08)):    # the skirt overlaps in front
    rows.append([V((w * copysign(abs(cos(q)) ** .75, cos(q)) * (1 + (4.55 - z) * .018 * sin(q * 9)), d * copysign(abs(sin(q)) ** .75, sin(q)) * (1 + (4.55 - z) * .022 * sin(q * 9)), z)) for q in [tau * i / n for i in range(n)]])
b.join(rows, 'towel', n, True, False, rep=5, vrep=2); b.join([[p * 1 + (V((0, 0, .02)) if j == 0 else V((-p.x * .05, -p.y * .05, 0))) for p in r] for j, r in enumerate((rows[-1], rows[-2]))], 'towelblue', n, True, False)
b.pipe(rows[-1], .16, 'towelblue', 7, True); b.pipe([V((.35 + .16 * j, r[30].y - .10 - .03 * j, r[0].z)) for j, r in enumerate(rows)], .13, 'towelblue', 7)
belt = [V((2.42 * copysign(abs(cos(q)) ** .72, cos(q)), 1.92 * copysign(abs(sin(q)) ** .72, sin(q)), 4.78)) for q in [tau * i / 36 for i in range(36)]]; b.pipe(belt, .27, 'towelblue', 9, True, flat=1.25, up=Z)
b.done('MV_Skirt', WAIST, 'MV_Torso')
K = V((.35, -2.05, 4.78)); b.ball(K, (.42, .32, .40), 'towelblue', 14, 9)
for s in (1, -1):
    b.pipe(b.catmull([K + V((s * .2, 0, .05)), K + V((s * .75, -.18, .48)), K + V((s * 1.35, -.05, .18)), K + V((s * .85, -.10, -.18)), K + V((s * .15, 0, 0))], 4), .17, 'towelblue', 8)
    b.pipe(b.catmull([K + V((s * .12, -.05, -.2)), K + V((s * .38, -.28, -.9)), K + V((s * .50, -.24, -1.9))], 4), b.smooth1([.16, .19, .24], 4), 'towelblue', 9, flat=.55)
b.done('MV_Belt', K, 'MV_Skirt')

# ---- his own head, and the arms in towelling sleeves
a.head(); a.conepart('MV_Cone', a.MOUTH + F * .52, 1.0, 'cone', 'gold', 'MV_Head'); a.eyes('MV_', parent='MV_Head'); a.hair('MV_Hair')
b.arm('MV_', -1, b.mx(b.SHOULDER, -1), (-.74, -3.60, 10.60), (-6.4, -3.2, 4.8), 'towel', 'towelblue', fingers=(.12, .06, 1), palm=(.95, .30, 0), shapes=('point', 'open', 'thumb'))
b.arm('MV_', 1, b.SHOULDER, (5.35, -3.45, 6.45), (8.6, .6, 9.0), 'towel', 'towelblue', fingers=(.10, -.95, -.30), palm=(0, -.25, -1), shapes=('open', 'thumb'))
