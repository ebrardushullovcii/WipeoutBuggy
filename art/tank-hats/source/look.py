"""Small check pictures straight from the build scripts: python look.py [name ...] -> ../work/look.png. LOD=1 or 2 shows the lighter versions."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for f in ('kit', 'hats'): exec(open(HERE + '/%s.py' % f, encoding='utf8').read())
from PIL import Image
want = sys.argv[1:] or list(HATS); px = int(os.getenv('PX', '420')); views = [tuple(float(a) for a in v.split(':')) for v in os.getenv('VIEWS', '-90:18,-35:32,140:12').split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.62, .78, 1, 1); w.inputs[1].default_value = .7
for e, c, r in ((4, (1, .94, .84), (46, 0, -34)), (1.4, (.75, .88, 1), (58, 0, 55)), (2.2, (.8, .95, 1), (-62, 0, 20))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .3; o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.rotation_euler = [radians(a) for a in r]
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '10')); S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.render.resolution_x = S.render.resolution_y = px; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 70; cam.data.clip_end = 500; os.makedirs(HOME + '/work', exist_ok=True); sheet = Image.new('RGB', (px * len(views), px * len(want)))
for j, name in enumerate(want):
    me = mesh_of(name, int(os.getenv('LOD', '0'))); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); c = np.array([v.co for v in me.vertices]); print('OUT', name, tris(me), 'triangles', 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % tuple(np.c_[c.min(0), c.max(0)].ravel()), flush=True)
    mid = V((c.min(0) + c.max(0)) / 2); size = float(np.linalg.norm(c - np.array(mid), axis=1).max()) * 2
    for i, (az, el) in enumerate(views):
        a, e = radians(az), radians(el); v = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); cam.location = mid + v * size * 1.95; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = HOME + '/work/_l.png'; bpy.ops.render.render(write_still=True); sheet.paste(Image.open(S.render.filepath).convert('RGB'), (i * px, j * px))
    bpy.data.objects.remove(o)
sheet.save(HOME + '/work/look.png')
