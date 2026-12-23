"""Large pictures of each piece alone, on a plain background: python portraits.py [px] [samples] [folder] [name ...]     needs props.py first"""
from kit import *
import studio

PX, SPP, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; WANT = sys.argv[4:]
# name: [(prop, x, y, turn)], azimuth, height, target, width of the view in metres, height : width
VIEWS = {
    'ring': ([('Ride Ring|Ring_Bob|7', 0, 0, 0)], -16, 5, (0, 0, 4.6), 15, 1),
    'ring-back': ([('Ride Ring|Ring_Bob|21', 0, 0, 0)], 160, 7, (0, 0, 4.6), 15, 1),
    'ring-face': ([('Ride Ring|Ring_Bob|7', 0, 0, 0)], 22, 2, (0, -.4, 8.75), 5.6, 1),
    'ring-water-wing': ([('Ride Ring|Ring_Bob|7', 0, 0, 0)], -34, 14, (-3.6, -.3, .55), 5.4, 1),
}
for _n, _k in (('Jetty', -20), ('Sofa', -20), ('Bathtub', -20), ('Fridge', -20), ('Washer', -20), ('Roof', -20)): VIEWS['lift-' + _n.lower()] = ([('Lift %s|Lift_Bob|7' % _n, 0, 0, 0)], _k, 9, None, None, 1)
VIEWS.update({
    'face-cat': ([('Lift Sofa|Lift_Bob|7', 0, 0, 0)], -18, 8, (-1.35, -.4, 1.35), 2.3, 1), 'face-fish': ([('Lift Fridge|Lift_Bob|7', 0, 0, 0)], -12, 10, (-.75, -.5, 1.05), 2.5, 1), 'face-goldfish': ([('Lift Washer|Lift_Bob|7', 0, 0, 0)], -8, 6, (-.1, -.9, .95), 2.5, 1),
    'face-duck': ([('Lift Roof|Lift_Bob|7', 0, 0, 0)], -16, 10, (-.85, -1.2, .75), 2.3, 1), 'face-bath-duck': ([('Lift Bathtub|Lift_Bob|7', 0, 0, 0)], -22, 12, (-.75, -.8, 1.25), 2.3, 1), 'thumb': ([('Lift Jetty|Lift_Bob|7', 0, 0, 0)], -14, 4, (-.25, .9, 5.0), 3.9, 1)})
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(HOME + '/work/props.blend') as (a, b): b.meshes = a.meshes
PROP = {m.name: m for m in b.meshes}


VIEWS['next-to-the-king'] = ([('king', 0, 0, 0), ('Ride Ring|Ring_Bob|7', -14, 0, 0), ('Lift Sofa|Lift_Bob|7', 12.6, -3, 0)], 2, 6, None, None, .62)


def put(prop, M):
    if prop == 'king': return [o for n in PROP if n.startswith('king|') for o in put(n, M)]
    o = bpy.data.objects.new(prop, PROP[prop]); s.collection.objects.link(o); o.matrix_world = M; r = [o]; m = PROP[prop]
    if 'seat' in m: q = m['seat']; r += put('%s|Lift_Wait|17' % m['who'], M @ Matrix([q[i * 4:i * 4 + 4] for i in range(4)]))
    return r


if __name__ == '__main__':
    for n in WANT or VIEWS:
        what, az, el, mid, wide, tall = VIEWS[n]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; O = [o for p, x, y, t in what for o in put(p, at(x, y) @ rot('Z', t))]; bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in O for v in o.data.vertices]
        if mid is None:
            q = (-studio.away(az, el)).to_track_quat('-Z', 'Y').to_matrix(); r, u = q @ X, q @ Y; a, c = [p.dot(r) for p in P], [p.dot(u) for p in P]; mean = sum(P, V()) / len(P); mid = mean + r * ((min(a) + max(a)) / 2 - mean.dot(r)) + u * ((min(c) + max(c)) / 2 - mean.dot(u)); wide = max(max(a) - min(a), max(c) - min(c)) * 1.07
        studio.light(V(mid), wide * 1.25, SPP, min(p.z for p in P) - .01); studio.aim(V(mid), az, el, wide)
        s.render.resolution_x, s.render.resolution_y = PX, int(PX * tall); os.makedirs(os.path.join(HOME, OUT), exist_ok=True); s.render.filepath = os.path.join(HOME, OUT, n + '.png'); bpy.ops.render.render(write_still=True); print('OUT', n, flush=True)
