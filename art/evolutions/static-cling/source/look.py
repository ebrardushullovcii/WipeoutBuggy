"""Quick look at pieces, side by side in one picture.

python look.py <evolution> <columns> <piece>:<clip>:<frame>:<azimuth>:<height>:<x,y,z>:<size>[:<hide,hide>] ...   -> work/look.png
Azimuth 0 looks at the front. PX sets the width of one view, SPP the samples, OUT the file.
"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
load(MODEL); s = begin(); build(); out = []; n = int(ARGS[1])
for i, a in enumerate(ARGS[2:]):
    root, clip_, f, az, el, at, size, hide = (a.split(':') + [''])[:8]; r = bpy.data.objects[root]; play(clip_); [o.update_tag() for o in bpy.data.objects]; s.frame_set(0); s.frame_set(int(f)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    M = Matrix.Translation((i % n * 1.05, 0, -(i // n) * 1.05)) @ T(r=(float(el), 0, 0)) @ T(r=(0, 0, -float(az))) @ Matrix.Scale(1 / float(size), 4) @ Matrix.Translation(-V([float(x) for x in at.split(',')])) @ r.matrix_world.inverted()
    for o in r.children_recursive:
        if o.type == 'MESH' and not any(h and h in o.name for h in hide.split(',')): e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(M @ e.matrix_world); out.append(m)
print('OUT triangles', {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH'})
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
studio()
for m in out: s.collection.objects.link(bpy.data.objects.new('v', m))
rows = (len(ARGS) - 3) // n + 1; px = int(os.getenv('PX', '700')); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1.05 * max(n, rows); c.clip_end = 200
o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = ((n - 1) * .525, -30, -(rows - 1) * .525); o.rotation_euler = (pi / 2, 0, 0)
s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '16')); s.render.resolution_x, s.render.resolution_y = px * n, px * rows; s.render.filepath = os.getenv('OUT', WORK + '/look.png'); bpy.ops.render.render(write_still=True)
