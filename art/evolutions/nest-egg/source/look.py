# Quick, small pictures while modelling: python look.py <script> <out.png> <object|clip|frame|azimuth|height> ...
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; __file__ = os.path.abspath(A[0]); exec(open(__file__, encoding='utf8').read())
begin(); build(False); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.cycles.transparent_max_bounces = 32; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1
s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.62, .78, 1, 1); w.inputs[1].default_value = .6
for r, e in (((46, 0, -34), 3.4), ((-60, 0, 20), 1.6), ((58, 0, 55), .9)): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.angle = .2; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.rotation_euler = [radians(a) for a in r]
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 70; PX = int(os.getenv('PX', '420')); s.render.resolution_x = s.render.resolution_y = PX; from PIL import Image; import tempfile; T_ = tempfile.mkdtemp(); out = []
for o in bpy.data.objects:
    if o.type == 'MESH': print('OUT', o.name, tris(o), [round(x, 2) for x in o.dimensions])
FIT = {}
for k, job in enumerate(A[2:]):
    n, c, f, az, el = job.split('|')[:5]; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent and (o.parent.name == n + '_Rig')]
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in obs
        if o.type == 'ARMATURE' and o.animation_data: [setattr(t, 'mute', t.name != c) for t in o.animation_data.nla_tracks]
    s.frame_set(int(f)); dg = bpy.context.evaluated_depsgraph_get(); P_ = [e.matrix_world @ v.co for o in obs for e in (o.evaluated_get(dg),) for v in e.to_mesh().vertices]; lo = V([min(p[i] for p in P_) for i in range(3)]); hi = V([max(p[i] for p in P_) for i in range(3)])
    if len(job.split('|')) > 5: z_ = float(job.split('|')[5]); lo = V((-z_, -z_, 0)); hi = V((z_, z_, 2 * z_))
    m = (lo + hi) / 2; v = P(float(az), float(el)); cam.location = m + v * (hi - lo).length * 1.55; cam.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); s.render.filepath = T_ + '/%d.png' % k; bpy.ops.render.render(write_still=True); out.append(Image.open(s.render.filepath).convert('RGB'))
c = min(len(out), int(os.getenv('COLS', '4'))); sheet = Image.new('RGB', (c * PX, -(-len(out) // c) * PX)); [sheet.paste(i, (k % c * PX, k // c * PX)) for k, i in enumerate(out)]; sheet.save(A[1])
