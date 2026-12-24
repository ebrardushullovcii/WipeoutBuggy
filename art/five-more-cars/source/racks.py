"""Gives the Runaway Piano its two shelves for weapons, Rack_Back and Rack_Side. The game only shows one while a weapon stands on it.   racks.py [picture.png]

They're added to the finished file and borrow their paint from clean spots of the car's own picture, so nothing has to be baked again."""
import sys
from base import *
FILE = os.path.join(ART, 'runaway-piano', 'runaway-piano.blend'); reset(); bpy.ops.wm.open_mainfile(filepath=FILE); bpy.context.preferences.filepaths.save_version = 0
O = bpy.data.objects; root, look = O['RunawayPiano'], O['Body'].data.materials[0]
for o in [o for o in O if o.name.startswith('Rack_')]: O.remove(o)
PAINT = dict(black=(.10, .075, .13), gold=(.88, .60, .16), velvet=(.72, .06, .17))
paint('black', '1b1622'); paint('gold', 'f2b233'); paint('velvet', 'c21237')


def patches():
    """The middle of the biggest face in each colour that's even all the way across, and how much room there is around it."""
    im = next(n.image for n in look.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name == 'sRGB'); s = im.size[0]; px = np.empty(s * s * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(s, s, 4)[:, :, :3]; best = {}
    for o in (O['Body'], O['Lid'], O['Wheel_FL']):
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            q = np.array([uv[i].uv for i in p.loop_indices]); c = q.mean(0); r = min(abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]) / max(1e-9, np.linalg.norm(b - a)) for a, b in zip(q, np.roll(q, -1, 0)))
            if r * s < 4: continue
            i, j = (c * s).astype(int); d = max(2, int(r * s * .6)); a = px[max(0, j - d):j + d, max(0, i - d):i + d].reshape(-1, 3)
            for k, want in PAINT.items():
                if np.abs(a.mean(0) - want).max() < .13 and a.std(0).max() < .05 and r > best.get(k, (0,))[0]: best[k] = r, c, a.mean(0)
    print('RESULT patches', {k: (round(r * s, 1), c.round(3).tolist(), a.round(2).tolist()) for k, (r, c, a) in best.items()}); return best


def shelf(g, pts, z, rail, legs):
    """A tray with a gold rail along the outer edges. pts goes round the tray and starts and ends at the piano."""
    n = len(pts); area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])); pts = pts if area > 0 else pts[::-1]; v = len(g.v)
    for h in (z - .035, z): g.v += [V((x, y, h)) for x, y in pts]
    g.face([v + n + i for i in range(n)], m('velvet')); g.face([v + i for i in range(n)][::-1], m('black'))
    for i in range(n): j = (i + 1) % n; g.face([v + i, v + j, v + n + j, v + n + i], m('gold'))
    g.tube([(x, y, z - .012) for x, y in rail], .024, m('gold'), 8)
    for a, b in legs: g.tube([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, min(a[2], b[2]) + abs(a[2] - b[2]) * .25), b], .020, m('gold'), 8)


back, side = Mesh(), Mesh()
q = [(-.64, 1.84), (-.64, 2.38), (-.54, 2.46), (.36, 2.46), (.46, 2.38), (.46, 1.84)]; shelf(back, q, .835, q, [((x, 1.72, .72), (x, 2.30, .80)) for x in (-.50, .10)])
q = [(.56, .72), (1.02, .72), (1.12, .82), (1.12, 1.38), (1.02, 1.48), (.42, 1.48), (.46, 1.05)]; shelf(side, q, 1.0, q[:6], [((.50, .82, .80), (.70, .80, .97)), ((.40, 1.36, .80), (.66, 1.36, .97))])
P = patches(); home = O['Body'].users_collection[0]
for name, g in (('Rack_Back', back), ('Rack_Side', side)):
    o = g.build(name); names = [q.name for q in o.data.materials]; me = o.data; uv = me.uv_layers.new(name=O['Body'].data.uv_layers.active.name).data; v = np.array([v.co for v in me.vertices]); low, high = v.min(0), v.max(0)
    for p in me.polygons:
        r, c, _ = P[names[p.material_index].split(' ')[0]]; a = [i for i in range(3) if i != int(np.abs(np.array(p.normal)).argmax())]
        for i in p.loop_indices: t = (np.array(me.vertices[me.loops[i].vertex_index].co) - low) / (high - low); uv[i].uv = c + (t[a] - .5) * r
        p.material_index = 0
    me.materials.clear(); me.materials.append(look); o.name = name; o.parent = root
    for k in list(o.users_collection): k.objects.unlink(o)
    home.objects.link(o); pivot(o, (np.array(low) + high) / 2)
    for n in (1, 2): f = bpy.data.objects.new('%s_LOD%d' % (name, n), me); O['Body_LOD%d' % n].users_collection[0].objects.link(f); f.parent = root; f.location = o.location
    print('RESULT', name, tri_count(o), 'triangles', [q.name for q in o.data.uv_layers])
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
assert len(bpy.data.materials) == 1, [q.name for q in bpy.data.materials]
if len(sys.argv) > 1: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], compress=True)
else: bpy.ops.wm.save_as_mainfile(filepath=FILE, compress=True)
