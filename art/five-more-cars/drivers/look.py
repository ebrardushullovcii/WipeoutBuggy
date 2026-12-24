"""Pictures of the drivers: look.py out.png <name>... [clip=Garage] [az=20] [face]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import people
from people import *
names = [a for a in sys.argv[2:] if '=' not in a and a != 'face']; opt = dict(a.split('=') for a in sys.argv[2:] if '=' in a); face = 'face' in sys.argv; az = radians(float(opt.get('az', 18))); clip = opt.get('clip', 'Garage'); fr = int(opt.get('frame', 9)); drv = clip in ('Drive', 'Seated')
rows = []
for i, n in enumerate(names):
    rig, o, A = build(n); a = A[clip]; rig.animation_data.action = a; bpy.context.scene.frame_set(fr if drv or clip == 'Ride' else 1); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.render.resolution_x, sc.render.resolution_y = (620, 700); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .68, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = 4; l.data.angle = .1; l.rotation_euler = (.8, .15, -.5 + az); sc.collection.objects.link(l)
    t = V((-.299, 0, 1.5)) if drv else V((0, -.02, .95 if face else .62)); D = 3.6; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); c.location = t + V((sin(az) * D, -cos(az) * D, .35)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 120 if face or drv else 80; sc.camera = c; f = os.path.join(WORK, 'drv-%d.png' % i); sc.render.filepath = f; bpy.ops.render.render(write_still=True); rows.append(f)
from PIL import Image
ims = [Image.open(f).convert('RGB') for f in rows]; s_ = Image.new('RGB', (620 * len(ims), 700)); [s_.paste(im, (620 * i, 0)) for i, im in enumerate(ims)]; s_.save(sys.argv[1])
