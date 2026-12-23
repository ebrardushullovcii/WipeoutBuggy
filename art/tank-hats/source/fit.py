"""Where the hats sit on art/water-tank, and does anything touch? python fit.py -> ../places.json and a table. The pictures are made by pictures.py.

The wave turns all the time and the duck rides on it, so both are swept once round the tank and compared with every hat, at the highest water of each look.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
if 'HATS' not in globals():
    for f in ('kit', 'hats'): exec(open(HERE + '/%s.py' % f, encoding='utf8').read())
from mathutils.bvhtree import BVHTree

around = lambda a: V((sin(radians(a)), -cos(radians(a)), 0))     # degrees from the tank's front, towards +X, as in water-tank/source


def pose(az, radius, height, tilt, turn_, roll=0):
    """A hat on the tank. tilt: how far it leans outwards. turn_: 0 is its +X side outwards, 90 its front."""
    d = around(az); t = Z.cross(d); m = Matrix((d, t, Z)).transposed().to_4x4(); m.translation = d * radius + Z * height
    return m @ Matrix.Rotation(radians(tilt), 4, 'Y') @ Matrix.Rotation(radians(roll), 4, 'X') @ Matrix.Rotation(radians(turn_), 4, 'Z')


PLACES = {'Hat_Up': pose(95, 13.2, 26.05, 26, 22), 'Hat_Down': pose(23, 13.75, 21.6, 58, 78, -6), 'Hat_Floor': pose(52, 37, .15, 6, 45, 3)}
YAW = (-75, 25)               # how far Hat_Down may turn with the goggles
WATER = {0: 19.7, 1: 18.0, 2: 15.2}


def tank():
    """Every part of the tank as (name, states, points, triangles), in the tank's own space."""
    with bpy.data.libraries.load(ART + '/water-tank/water-tank.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith('HT_')]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); out = []
    for o in b.objects:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    for o in b.objects:
        if o.type != 'MESH' or 'Blink' in o.name: continue
        me = o.data; me.calc_loop_triangles(); out.append((o.name, o.name.split('_')[1][1:], np.array([o.matrix_world @ v.co for v in me.vertices]), [tuple(t.vertices) for t in me.loop_triangles]))
    for o in b.objects: bpy.data.objects.remove(o, do_unlink=True)
    return out


def turned(p, a): c, s = cos(radians(a)), sin(radians(a)); return p @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); parts = tank()
    json.dump({'note': 'Metres and quaternions in the axes of art/water-tank: origin on the ground in its middle, Z up, front is -Y. They are x, y, z, w. Hat_Down turns with the goggles round the tank between yaw_min and yaw_max degrees.',
               'yaw_min': YAW[0], 'yaw_max': YAW[1], 'places': {n: {'location': [round(c, 4) for c in m.translation], 'rotation': [round(c, 5) for c in (m.to_quaternion().x, m.to_quaternion().y, m.to_quaternion().z, m.to_quaternion().w)]} for n, m in PLACES.items()}}, open(HOME + '/places.json', 'w'), indent=1)
    tree = lambda p, t: BVHTree.FromPolygons([tuple(q) for q in p], t)
    step = 4; soft = ('Lifebuoy',)
    for name in HATS if not os.getenv('ONLY') else os.environ['ONLY'].split():
        me = mesh_of(name); me.calc_loop_triangles(); hp = np.array([v.co for v in me.vertices]); ht = [tuple(t.vertices) for t in me.loop_triangles]; put = lambda m: hp @ np.array(m)[:3, :3].T + np.array(m)[:3, 3]; row = []
        for k, place in ((0, 'Hat_Up'), (1, 'Hat_Down'), (2, 'Hat_Down')):
            hat = tree(put(PLACES[place]), ht); lift = WATER[k] - 19.7; hit = {}
            for n, st, p, t in parts:
                if str(k) not in st or 'Leak' in n or 'Tears' in n: continue
                if 'Wave' in n or 'Duck' in n:
                    for a in range(0, 360, step):
                        c = len(set(i for i, j in hat.overlap(tree(turned(p, a) + [0, 0, lift + (.25 if k == 0 else 0)], t))))
                        if c: hit.setdefault(n[8:], []).append(a)
                else:
                    if place == 'Hat_Up' and any(q in n for q in ('Goggle', 'Eye', 'Mood', 'Sweat')):
                        c = any(hat.overlap(tree(turned(p, a), t)) for a in range(0, 360, 12))
                    else: c = len(hat.overlap(tree(p, t)))
                    if c: hit[n[4:]] = c
            if place == 'Hat_Down':
                fixed = [(n, tree(p, t)) for n, st, p, t in parts if str(k) in st and any(q in n for q in ('Pipe', 'HighBoard', 'Needle'))]; bad = [a for a in range(-110, 60, 5) if any(tree(turned(put(PLACES[place]), a), ht).overlap(b) for n, b in fixed)]
                free = [a for a in range(-110, 60, 5) if a not in bad]; row.append('free to turn %d..%d' % (min(a for a in free if all(q in free for q in range(a, 1, 5))), max(a for a in free if all(q in free for q in range(0, a + 1, 5)))) if 0 in free else 'blocked at 0')
            row.append('%d: %s' % (k, ', '.join('%s %s' % (n, ('%d..%d' % (min(c), max(c)) if isinstance(c, list) else c)) for n, c in hit.items()) or 'free'))
        f = put(PLACES['Hat_Floor']); print('OUT %-13s' % name, ' | '.join(row), '| floor z %.1f, nearest %.1f m' % (f[:, 2].min(), np.hypot(f[:, 0], f[:, 1]).min()), flush=True)
