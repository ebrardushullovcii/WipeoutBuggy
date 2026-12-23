"""Plain studio for studio.py: add() places a frozen piece, car() the buggy with Nana, crowd_member() one of the six looks, run_views() takes the pictures"""
CROWD = ART + '/surfers/crowd/surfer-crowd.blend'
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
HAIR = {'kip': (.02, 1.82), 'coco': (.02, 2.05), 'finn': (.0, 2.065), 'luna': (.0, 1.835), 'bo': (.02, 1.965), 'june': (.02, 2.07)}
_lib, _mesh, _act, PTS = {}, {}, {}, []


def lib(path):
    if path not in _lib:
        with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
        c = bpy.data.collections.new('lib'); LAB.collection.children.link(c)
        for o in b.objects: c.objects.link(o)
        _lib[path] = {o.name.split('.')[0]: o for o in b.objects}
        for o in b.objects:
            if o.parent is None and o.type == 'EMPTY': o.location = (0, 0, 0)
    return _lib[path]


def place(me, M, measure=True):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = M
    if measure: PTS.extend(M @ v.co for v in me.vertices)
    return o


def add(path, name, clip_, frame_, M, measure=True):
    key = path, name, clip_, frame_
    if key not in _mesh:
        L = lib(path); o = L[name]; top = o
        while top.parent: top = top.parent
        q = o
        while q:
            if q.animation_data:
                for t in q.animation_data.nla_tracks: t.mute = t.name != clip_
            q = q.parent
        LAB.frame_set(frame_); dg = LAB.view_layers[0].depsgraph
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(top.evaluated_get(dg).matrix_world.inverted() @ o.evaluated_get(dg).matrix_world); _mesh[key] = me
    return place(_mesh[key], M, measure)


def crowd_member(name, clips, action, frame_, M, extra=None, lod=0):
    """One of the looks in a clip of another file, without the board. extra: (file, mesh) stuck into the hair"""
    key = name, action, frame_
    L = lib(CROWD); o = L['surfer-%s_LOD%d' % (name, lod)]; a = o.find_armature()
    if key not in _mesh:
        if clips not in _act:
            with bpy.data.libraries.load(clips) as (x, y): y.actions = x.actions
            _act[clips] = {q.name.split('.')[0]: q for q in y.actions}
        act = _act[clips][action]
        if not a.animation_data: a.animation_data_create()
        a.animation_data.use_nla = False; a.animation_data.action = act; a.animation_data.action_slot = act.slots[0]
        for b in a.pose.bones: b.matrix_basis = Matrix()
        LAB.frame_set(frame_); dg = LAB.view_layers[0].depsgraph
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free()
        e = a.evaluated_get(dg); _mesh[key] = me, e.pose.bones['head'].matrix @ e.data.bones['head'].matrix_local.inverted()
    me, head = _mesh[key]
    place(me, M)
    if extra: add(extra[0], extra[1], None, 1, M @ head @ Matrix.Translation((0, *HAIR[name])))


def follow(points, clips, first, rest_, frame_, extra, gap=.70):
    """A line of dancers along a path on the floor, the first one at its start"""
    path = catmull([V((*p, 0)) for p in points], 12); run = [0]
    for a, b in zip(path, path[1:]): run.append(run[-1] + (b - a).length)
    def at(d):
        i = next((k for k in range(1, len(run)) if run[k] >= d), len(run) - 1); t = (d - run[i - 1]) / (run[i] - run[i - 1]); return path[i - 1].lerp(path[i], t)
    d = k = 0
    while d < run[-1] - .4:
        w = at(max(0, d - .3)) - at(d + .3)
        crowd_member(LOOKS[(k * 5 + 1) % 6], clips, rest_ if k else first, frame_, Matrix.Translation(at(d)) @ Matrix.Rotation(atan2(w.y, w.x) + pi / 2, 4, 'Z'), extra); d += gap; k += 1


def car(M):
    if 'car' not in _mesh:
        with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
        with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b2): b2.objects = a.objects; b2.actions = [n for n in a.actions if 'Seated' in n]
        c = b.collections[0]; c.hide_render = False
        t = bpy.data.collections.new('nana'); LAB.collection.children.link(t)
        for o in b2.objects: t.objects.link(o)
        r = next(o for o in b2.objects if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = b2.actions[0]; r.animation_data.action_slot = b2.actions[0].slots[0]
        LAB.frame_set(1); dg = LAB.view_layers[0].depsgraph; ms = []
        for o in b2.objects:
            if o.type == 'MESH': m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); m.transform(o.evaluated_get(dg).matrix_world); ms.append(m)
        _mesh['car'] = c, ms
    c, ms = _mesh['car']
    e = bpy.data.objects.new('car', None); bpy.context.scene.collection.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.matrix_world = M
    for m in ms: place(m, M)
    PTS.extend(M @ V(p) for p in ((-1.5, -2.4, 0), (1.5, 2.4, 0), (0, 0, 2.4)))


def eye_dir(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = eye_dir(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def run_views(scope, names):
    global LAB
    want = [a for a in sys.argv[1:] if not a.isdigit()] or names; px = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
    for name in want:
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; LAB = bpy.data.scenes.new('lab'); LAB.render.fps = 24
        for k in (_lib, _mesh, _act): k.clear()
        PTS.clear()
        az, el, target, view, aspect = scope[name]()
        v = eye_dir(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
        if target is None:
            a = [p.dot(right) for p in PTS]; b = [p.dot(up) for p in PTS]; mid = sum(PTS, V((0, 0, 0))) / len(PTS)
            target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b) + max(b)) / 2 - mid.dot(up)); view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.09
        target = V(target); low = min(p.z for p in PTS)
        # floor and wall in one sweep, so there is no horizon
        g = bpy.data.meshes.new('floor'); n = 24; prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(90, 260)]
        g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
        o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); o.rotation_euler.z = radians(az); o.location.z = min(0, low) - .002 * view; o.scale = (max(.05, view / 18),) * 3
        m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
        s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
        s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
        s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
        big = view / max(1, aspect * .8) * 1.3
        soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
        cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, int(px / aspect), 100
        s.render.filepath = WORK + '/studio-%s%s.png' % (name, ('-lod' + os.environ['LOD']) if os.getenv('LOD') else ''); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
