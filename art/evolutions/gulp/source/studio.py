"""Large pictures of each piece on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''        # LOD=1 or 2 shows the lighter versions
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())

# name: file, meshes, clip, frame, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it), width : height
VIEWS = {
    'gulp-full': ('gulp', ('Gulp_Mesh', 'Gulp_Head_1', 'Gulp_Head_2', 'Gulp_Head_3'), 'Gulp_Idle_5', 1, 14, 9, None, None, .8),
    'gulp-empty': ('gulp', ('Gulp_Mesh', 'Gulp_Head_1', 'Gulp_Head_2', 'Gulp_Head_3'), 'Gulp_Idle_0', 5, -16, 9, None, None, .8),
    'gulp-back': ('gulp', ('Gulp_Mesh', 'Gulp_Head_1', 'Gulp_Head_2', 'Gulp_Head_3'), 'Gulp_Idle_5', 1, 142, 12, None, None, .8),
    'belly': ('gulp', ('Gulp_Mesh',), 'Gulp_Idle_5', 1, -14, 8, (0, 0, .74), 1.0, 1),
    'neck-swallow': ('gulp', ('GulpNeck_Mesh',), 'GulpNeck_Swallow', 9, -62, 12, (0, -4.0, -.55), 7.6, 1.9),
    'neck-lump': ('gulp', ('GulpNeck_Mesh',), 'GulpNeck_Swallow', 21, -48, 34, None, None, 1),
    'burp': ('gulp', ('BurpBlast_Mesh',), 'Burp_Blast', 13, -58, 14, (0, -3.5, .1), 8.8, 1.4),
    'word': ('gulp', ('BurpWord_Mesh',), 'Burp_Word', 15, 12, 6, None, None, 2),
}
GUESTS = {'neck-swallow': ('GulpNeck_Rig', 'gulp', 'Surfer_Gulped', 10)}


def guest(O, rig, bone, action, f):
    """Somebody in the beak"""
    with bpy.data.libraries.load(ROOT + '/surfer-gulped.blend') as (x, y): y.objects = list(x.objects)
    arm = next(o for o in y.objects if o.type == 'ARMATURE'); kids = [o for o in y.objects if o.type == 'MESH' and o.find_armature() == arm]
    for o in [arm] + kids: bpy.context.scene.collection.objects.link(o)
    for t in arm.animation_data.nla_tracks: t.mute = t.name != action
    r = O[rig]; h = r.data.bones[bone].matrix_local; s = bpy.context.scene; s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ms = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg), o.matrix_world.copy()) for o in kids]
    s.frame_set(VIEWS['neck-swallow'][3]); p = r.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[bone].matrix; M = r.matrix_world @ p @ h.inverted() @ Matrix.Translation(h.translation) @ frame(X, -Z, Y)
    for o in kids + [arm]: bpy.data.objects.remove(o)
    for m, w in ms: o = bpy.data.objects.new('guest', m); s.collection.objects.link(o); o.matrix_world = M @ w


def studio():
    s = bpy.context.scene
    g = bpy.data.meshes.new('floor'); n = 24; R_ = 60.
    # floor and wall in one sweep, so there is no horizon
    prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    return o


def P(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    file, meshes, action, frame_, az, el, target, view, aspect = VIEWS[name]; meshes = tuple(m.replace('_Mesh', '') + LOD for m in meshes) if LOD else meshes
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24
    path = ROOT + '/%s.blend' % file if '/' not in file else ART + '/' + file
    with bpy.data.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim')]
    for o in y.objects: s.collection.objects.link(o)
    O = {o.name: o for o in y.objects}
    for o in y.objects:
        if o.type == 'MESH': o.hide_render = o.name not in meshes
        if o.parent is None: o.location = (0, 0, 0)
    rig = O[meshes[0]].find_armature()
    for t in rig.animation_data.nla_tracks: t.mute = t.name != action
    if name in GUESTS: guest(O, *GUESTS[name])
    s.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for n in meshes: e = O[n].evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.to_mesh().vertices]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), max(b_) - min(b_)) * 1.07
    target = V(target); floor = studio(); floor.rotation_euler.z = radians(az); floor.location.z = min(0, min(p.z for p in pts)) - .002 * view
    big = view * 1.3
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100
    floor.scale = (max(.05, view / 18),) * 3
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, LOD.lower()); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
