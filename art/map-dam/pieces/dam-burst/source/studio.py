"""Close-ups on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600); WANT = [a for a in sys.argv[1:] if not a.isdigit()]; LOD = os.getenv('LOD')

# name: piece, clip, frame, bones (beginnings of their names, None for all), azimuth from the front, height, width : height, zoom
VIEWS = {
    'burst': ('DamBurst', 'DamBurst_Break', 31, None, -24, 24, 1.6, 1.),
    'guard': ('DamBurst', 'DamBurst_Break', 31, ('bed',), 16, 26, 1.25, 1.),
    'guard-face': ('DamBurst', 'DamBurst_Break', 31, ('bed',), 36, 36, 1.25, .46),
    'fish': ('DamBurst', 'DamBurst_Break', 31, ('fish_1', 'fishtail_1'), -8, 4, 1.25, 1.),
    'chunk': ('DamBurst', 'DamBurst_Break', 31, ('chunk_2',), -14, 8, 1.25, 1.),
    'water': ('DamBurst', 'DamBurst_Break', 31, ('sheet_c2', 'sheet_d2', 'sheet_e2'), -30, 10, 1.25, 1.),
    'plaster': ('DamLeak', 'DamLeak_Run', 30, ('plaster',), 192, 48, 1.6, 1.),
    'jets': ('DamLeak', 'DamLeak_Loop', 10, ('jet07', 'jet05', 'jet03'), 118, 12, 1.6, 1.),
    'jet': ('DamLeak', 'DamLeak_Loop', 10, ('jet05_1', 'jet05_2', 'jet05_3', 'jet05_4', 'jet05_drops'), 118, 12, 1.25, .9),
    'splash': ('DamLeak', 'DamLeak_Loop', 10, ('jet05_splash', 'jet05_4'), 150, 22, 1.25, .8),
    'cracks': ('DamLeak', 'DamLeak_Run', 109, ('crack',), 172, 48, 1.6, .8),
}


def studio(az, view, floor_z, target):
    s = bpy.context.scene; n = 24; prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(90, 260)]; g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m); o.rotation_euler.z = radians(az); k = max(.05, view / 18); o.scale = (k,) * 3; o.location = (target.x, target.y, floor_z)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '40')); s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 32; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .3


def ray(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = ray(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    piece, clip, f, only, az, el, aspect, zoom = VIEWS[name]; bpy.ops.wm.open_mainfile(filepath=ROOT + '/dam-burst.blend'); s = bpy.context.scene; o = bpy.data.objects[piece + ('_LOD' + LOD if LOD else '_Mesh')]
    for q in bpy.data.objects: q.hide_render = q.type == 'MESH'
    for t in o.parent.animation_data.nla_tracks: t.mute = t.name != clip
    s.frame_set(f); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); groups = [g.name for g in o.vertex_groups]
    if only:
        import bmesh
        out = [v.index for v in o.data.vertices if not groups[max(v.groups, key=lambda g: g.weight).group].startswith(only)]; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in out], context='VERTS'); bm.to_mesh(me); bm.free()
    q = bpy.data.objects.new('shown', me); s.collection.objects.link(q); pts = [v.co.copy() for v in me.vertices]; v = ray(az, el); R = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = R @ X, R @ Y; a = [p.dot(right) for p in pts]; b = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts)
    target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b) + max(b)) / 2 - mid.dot(up)); view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.08 * zoom
    if name == 'guard-face': target = sum((o.parent.pose.bones[k].matrix.translation for k in ('bed_head',)), V((0, 0, 0))) + V((.3, 0, .25))
    studio(az, view, min(p.z for p in pts) - .002 * view, target); big = view * 1.3; soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 5000; c.data.clip_start = .01; c.location = target + v * view * 85 / 36 * 1.03; c.rotation_euler = R.to_euler(); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, '-lod' + LOD if LOD else ''); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
