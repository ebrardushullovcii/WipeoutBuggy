"""The round saws on the hubs of the buggy, the motorcycle and Cannonball, tested on real triangles against the car, its driver and each other,
with the front wheels steered and every wheel moved up and down: python fit_hubs.py. Uses the cars of more-weapons/source/vehicles.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); MW = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'more-weapons', 'source')); __file__ = os.path.join(MW, 'vehicles.py'); sys.path.insert(0, MW)
code = open(__file__, encoding='utf8').read(); exec(code[:code.index('# the parts, swept through')])
SPLAY = {'buggy': 16, 'cannonball': 16, 'motorcycle': 0}; SIZE = {'motorcycle': .7}; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene


def swept(root, clips, shift=(0, 0, 0)):
    """All the shapes a piece takes in these clips, as one mesh around its origin"""
    with D.libraries.load(os.path.join(HERE, '..', 'loose-screws.blend')) as (a, b): b.objects = a.objects
    for o in b.objects: S.collection.objects.link(o)
    r = next(o for o in b.objects if o.name == root); rig = next(o for o in r.children_recursive if o.type == 'ARMATURE'); me = [o for o in r.children_recursive if o.type == 'MESH' and '_LOD' not in o.name]; P, F = [], []
    for c in clips:
        for t in rig.animation_data.nla_tracks: t.mute = t.name != c; n = int(t.strips[0].frame_end) if t.name == c else (n if t.name != clips[0] and 'n' in locals() else 1)
        for f in range(1, n + 1, 3):
            S.frame_set(f); v, g = world(me); inv = r.matrix_world.inverted(); k = len(P); P += [inv @ p + V(shift) for p in v]; F += [[k + i for i in x] for x in g]
    for o in list(b.objects): D.objects.remove(o)
    return P, F


HUB, SAW = swept('SawHub', ('Hub_Hold', 'Hub_Wait')), swept('RoundSaw', ('Round_Cut', 'Round_Rest'), (1.32, 0, 0))
for car, C in CARS.items():
    with D.libraries.load(ART + '/' + C['file']) as (a, b): b.objects = a.objects
    ob = [o for o in b.objects if o]; [S.collection.objects.link(o) for o in ob]; bpy.context.view_layer.update(); wheels = {w for _, w in C['wheels'].values()}
    away = {o.name for c in D.collections for o in c.objects if any(k in c.name for k in ('Shore', 'Studio'))}
    body = {o.name: tree(world([o])) for o in ob if o.type == 'MESH' and o.name not in away and o.name not in wheels and not o.name.startswith(('Backdrop', 'Beach', 'Islets', 'Palms', 'Sand', 'Sky', 'Tidal', 'Waves'))}; body = {n: t for n, t in body.items() if t}
    k_ = SIZE.get(car, 1); front, rear = C['hub']; T_ = {}
    for name, ((s, y, z), w) in C['wheels'].items():
        x = s * (front if name[0] == 'F' else rear); a = SPLAY[car] * (-1 if name[0] == 'F' else 1); a = a if s > 0 else 180 - a
        for st in ((-C['steer'], -C['steer'] / 2, 0, C['steer'] / 2, C['steer']) if name[0] == 'F' and C['steer'] else (0,)):
            for tr in ((C['travel'][0], 0, C['travel'][1]) if C['travel'][1] else (0,)):
                M = Matrix.Translation((0, 0, tr)) @ Matrix.Translation((s * abs(s), y, z)) @ Matrix.Rotation(radians(st), 4, 'Z') @ Matrix.Translation((x - s * abs(s), 0, 0)) @ Matrix.Rotation(radians(a), 4, 'Z') @ Matrix.Scale(k_, 4)
                for n, piece in (('hub', HUB), ('saw', SAW)): T_[name, st, tr, n] = tree(piece, M)
    hits = {}
    for key, t in T_.items():
        for n, q in body.items():
            h = len(t.overlap(q))
            if h: hits.setdefault((key[0], key[3], n), []).append((key[1], key[2], h))
    for (w, n, part), l in hits.items(): print('OUT', car, w, n, 'touches', part, l)
    for side in 'LR':
        for (w, st, tr, n), t in T_.items():
            if w == 'F' + side and n == 'saw':
                h = [(tr2, len(t.overlap(T_['R' + side, 0, tr2, 'saw']))) for tr2 in {q[2] for q in T_ if q[0] == 'R' + side}]; h = [x for x in h if x[1]]
                if h: print('OUT', car, side, 'front and rear saws touch at steering', st, 'height', tr, 'rear height, triangles', h)
    print('OUT', car, 'done')
    for o in ob: D.objects.remove(o)
