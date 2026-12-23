"""sheet(): several views of the open scene in one small picture, only for checking"""


def sheet(columns, views, path, px=int(os.getenv('PX', '420')), samples=10):
    scene = bpy.context.scene
    out = []
    for i, q in enumerate(views):
        c, f, az, el, target, size, *names = q.split(':')
        play(c); scene.frame_set(int(f)); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        M = Matrix.Translation(((i % columns) * 1.04, 0, -(i // columns) * 1.04)) @ T(r=(float(el), 0, 0)) @ T(r=(0, 0, -float(az))) @ Matrix.Scale(1 / float(size), 4) @ Matrix.Translation(-V([float(x) for x in target.split(',')]))
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.hide_render or 'Arms' in o.name or (names and not any(n in o.name for n in names[0].split('+'))): continue
            e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(M @ e.matrix_world); out.append(m)
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render: print('OUT', o.name, tris(o))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    studio()
    for m in out: scene.collection.objects.link(bpy.data.objects.new('v', m))
    rows = (len(views) - 1) // columns + 1
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(columns, rows) * 1.04; c.clip_end = 200
    o = bpy.data.objects.new('c', c); scene.collection.objects.link(o); scene.camera = o
    o.location = ((columns - 1) * .52, -40, -(rows - 1) * .52); o.rotation_euler = (pi / 2, 0, 0)
    scene.cycles.device = 'CPU'; scene.cycles.samples = samples; scene.cycles.denoiser = 'OPENIMAGEDENOISE'; scene.cycles.max_bounces = 3
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = columns * px, rows * px, 100
    scene.render.filepath = path; bpy.ops.render.render(write_still=True)
