"""Drops a bed sheet on all six surfers at once, so that one sheet fits every haircut: python drape.py  -> work/drape.blend

The surfers stand in the still ghost pose. Their legs are in several places at the same time, which leaves room for running.
"""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
from mathutils.bvhtree import BVHTree

S = begin()
arm, meshes = surfer(LOOKS, 1)
points, faces = [], []
for k in range(9):
    set_pose(arm, **(STILL if k == 8 else dict(STILL, **legs(tau * k / 8))))
    ground(arm, 0)
    for o in meshes:
        m = frozen(o)
        m.calc_loop_triangles()
        n = len(points)
        points += [v.co.copy() for v in m.vertices]
        faces += [[n + i for i in t.vertices] for t in m.loop_triangles]
        bpy.data.meshes.remove(m)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
tree = BVHTree.FromPolygons(points, faces)
low, high = [V([f(p[i] for p in points) for i in range(3)]) for f in (min, max)]
print('OUT surfers', [round(x, 2) for x in (*low, *high)])

# a simple solid stand-in: how high the surfers are, on a 2.5 cm grid
st = .025
nx, ny = int((high.x - low.x) / st) + 8, int((high.y - low.y) / st) + 8
x0, y0 = low.x - 3.5 * st, low.y - 3.5 * st
H = [[0.] * nx for _ in range(ny)]
for j in range(ny):
    for i in range(nx):
        p = tree.ray_cast(V((x0 + i * st, y0 + j * st, 5)), V((0, 0, -1)))[0]
        if p: H[j][i] = p.z
for _ in range(1): H = [[max(H[b_][a] for b_ in range(max(0, j - 1), min(ny, j + 2)) for a in range(max(0, i - 1), min(nx, i + 2))) for i in range(nx)] for j in range(ny)]
bm = bmesh.new()
g = [[bm.verts.new((x0 + i * st, y0 + j * st, max(.01, H[j][i]))) for i in range(nx)] for j in range(ny)]
for j in range(ny - 1):
    for i in range(nx - 1): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
me = bpy.data.meshes.new('solid')
bm.to_mesh(me)
solid = bpy.data.objects.new('solid', me)
S.collection.objects.link(solid)
solid.modifiers.new('c', 'COLLISION')
solid.collision.thickness_outer = .012
solid.collision.cloth_friction = 12

# the cloth, with round corners
top = high.z
wide, deep = 3.95, 3.6
cell = .05
mx, my = int(wide / cell), int(deep / cell)
cy = (low.y + high.y) / 2
pts, uv = [], []
for j in range(my + 1):
    for i in range(mx + 1):
        u, v = 2 * i / mx - 1, 2 * j / my - 1
        ax, ay = abs(u) * wide / 2, abs(v) * deep / 2
        R = 1.45
        ex, ey = wide / 2 - ax, deep / 2 - ay
        if ex < R and ey < R:
            d, q = hypot(R - ex, R - ey), max(R - ex, R - ey)
            k = q / d if d else 1
            ax, ay = wide / 2 - R + (R - ex) * k, deep / 2 - R + (R - ey) * k
        x, y = copysign(ax, u), copysign(ay, v)
        pts.append((x, cy + y, top + .04))
        uv.append((x / 1.6 + .5, y / 1.6 + .5))
quads = [(j * (mx + 1) + i, j * (mx + 1) + i + 1, (j + 1) * (mx + 1) + i + 1, (j + 1) * (mx + 1) + i) for j in range(my) for i in range(mx)]
me = bpy.data.meshes.new('Sheet')
me.from_pydata(pts, [], quads)
layer = me.uv_layers.new(name='UVMap')
layer.data.foreach_set('uv', [x for p in me.polygons for v in p.vertices for x in uv[v]])
sheet = bpy.data.objects.new('Sheet', me)
S.collection.objects.link(sheet)
m = sheet.modifiers.new('cloth', 'CLOTH')
q = m.settings
q.quality, q.mass, q.tension_stiffness, q.compression_stiffness, q.shear_stiffness, q.bending_stiffness, q.air_damping = 8, .3, 8, 8, 1.5, .05, 1
q.effector_weights.gravity = 1.6
m.collision_settings.collision_quality = 3
m.collision_settings.distance_min = .012
frames = 60
m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
S.frame_end = frames
for f in range(1, frames + 1): S.frame_set(f)
out = bpy.data.meshes.new_from_object(sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(sheet)
bpy.data.objects.remove(solid)
o = bpy.data.objects.new('Drape', out)
z = [v.co.z for v in out.vertices]
print('OUT hem %.2f, top %.2f, %d triangles' % (min(z), max(z), 2 * len(out.polygons)))
bpy.data.libraries.write(WORK + '/drape.blend', {o}, fake_user=True)
