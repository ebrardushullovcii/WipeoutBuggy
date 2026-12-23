"""Close-ups on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png. LOD=1 or 2 shows the lighter versions."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/whirl.py', encoding='utf8').read())
import bmesh

FILE = os.getenv('BLEND', ROOT + '/plughole-whirlpool.blend'); PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600); WANT = [a for a in sys.argv[1:] if not a.isdigit()]; LOD = os.getenv('LOD')

# name: piece, frame of the loop, bones (beginnings of their names, None for all), azimuth from the front, height, width : height, zoom, middle of the picture if not the middle of the piece
VIEWS = {
    'whirlpool': ('PlugholeWhirl', 1, None, 20, 34, 1.6, .74, (0, 0, 0)),
    'throat': ('PlugholeWhirl', 1, None, 10, 52, 1.25, .26, (0, 0, -3)),
    'wave': ('PlugholeWhirl', 1, None, 35, 16, 1.25, .30, (13, -20, 4.)),
    'ferry': ('PlugholeToys', 0, ('ferry',), -52, 14, 1.25, 1.14, None),
    'propeller': ('PlugholeToys', 0, ('ferry',), 150, 10, 1.25, 1., None),
    'captain': ('PlugholeToys', 0, ('ferry',), -30, 18, 1.25, .46, (0, 35.2, 3.0)),
    'piano': ('PlugholeToys', 0, ('piano',), 134, 26, 1.25, 1., None),
    'pianist': ('PlugholeToys', 0, ('piano',), 60, 24, 1.25, 1., None),
    'boots': ('PlugholeToys', 0, ('boot',), -58, 12, 1.25, 1., None),
}


def ray(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = ray(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def studio(az, view, floor_z, target):
    s = bpy.context.scene; n = 24; prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(90, 260)]; g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m); o.rotation_euler.z = radians(az); k = max(.05, view / 18); o.scale = (k,) * 3; o.location = (target.x, target.y, floor_z)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '40')); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .3


for name in WANT or VIEWS:
    piece, f, only, az, el, aspect, zoom, middle = VIEWS[name]; bpy.ops.wm.open_mainfile(filepath=FILE); s = bpy.context.scene; o = bpy.data.objects[piece + ('_LOD' + LOD if LOD else '_Mesh')]
    for q in bpy.data.objects: q.hide_render = q.type == 'MESH'
    o.parent.data.pose_position = 'POSE' if f else 'REST'
    for t in o.parent.animation_data.nla_tracks: t.mute = not t.name.endswith('_Loop')
    s.frame_set(f + 1); s.frame_set(f); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); groups = [g.name for g in o.vertex_groups]
    if only:
        out = [v.index for v in o.data.vertices if not groups[max(v.groups, key=lambda g: g.weight).group].startswith(only)]; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in out], context='VERTS'); bm.to_mesh(me); bm.free()
    q = bpy.data.objects.new('shown', me); s.collection.objects.link(q); pts = [v.co.copy() for v in me.vertices]; v = ray(az, el); R = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = R @ X, R @ Y; a = [p.dot(right) for p in pts]; b = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts)
    target = V(middle) if middle else mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b) + max(b)) / 2 - mid.dot(up)); view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.08 * zoom
    studio(az, view, -1.0 if piece == 'PlugholeWhirl' and not zoom < .7 else min(p.z for p in pts) - .002 * view, target); big = view * 1.3; soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    if name == 'whirlpool': bpy.data.objects['floor'].hide_render = True
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 5000; c.data.clip_start = .01; c.location = target + v * view * 85 / 36 * 1.03; c.rotation_euler = R.to_euler(); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, '-lod' + LOD if LOD else ''); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
