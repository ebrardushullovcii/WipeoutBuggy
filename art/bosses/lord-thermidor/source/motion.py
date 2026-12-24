"""Contact sheets of the clips: python motion.py model.blend out.png view step clip:frame,frame,... [clip:...]   Frames count from 1."""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from base import *
import lord, moves
from PIL import Image, ImageDraw
SIZE = int(os.getenv('SIZE', 400)); bpy.ops.wm.open_mainfile(filepath=A[0]); s = bpy.context.scene; arm = D.objects.get('LT_Rig'); names = [a.split(':')[0] for a in A[4:]]
if not arm: obs = [o for o in D.objects if o.name.startswith('LT_S')]; arm = rig('LT_Rig', lord.BONES, obs); moves.clips(arm, names)
s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = os.getenv('COLOR', 'MATERIAL'); sh.show_cavity = True; s.view_settings.view_transform = 'Standard'; s.world = s.world or D.worlds.new('W'); s.world.color = (.62, .78, .9); sh.background_type = 'WORLD'; s.display.render_aa = 'FXAA'; sh.show_shadows = False
me = D.meshes.new('g'); r = 90; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); g = D.objects.new('g', me); s.collection.objects.link(g); m = D.materials.new('g'); m.diffuse_color = (.85, .72, .55, 1); me.materials.append(m)
VIEWS = {**lord.VIEWS, 'front': ((-10, -36, 9), (0, 0, 5.4), 66), 'side': ((36, -9, 9), (0, 0, 5), 62), 'car': ((-7, -22, 3.4), (0, 0, 4.8), 30), 'wide': ((-22, -44, 16), (0, 3, 6), 38), 'face': ((-3, -17, 10), (0, 0, 8), 50), 'back': ((14, 33, 12), (0, 0, 5), 42), 'top': ((-8, -26, 24), (0, 0, 3), 42), 'port': ((-34, -12, 8), (0, 0, 5), 42)}
q = D.objects.new('L', D.cameras.new('L')); s.collection.objects.link(q); s.camera = q; q.data.clip_end = 900; s.render.resolution_x = SIZE; s.render.resolution_y = int(SIZE * .9); s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; p, t, l = VIEWS[A[2]]; q.location = p; q.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); q.data.lens = l; T = []
for a in A[4:]:
    c, fr = a.split(':'); moves.anim.use(arm, c, 1)
    for f in fr.split(','):
        s.frame_set(int(f)); step = A[3] if c not in ('Wipeout', 'Bath_Loop') else '3' if c == 'Bath_Loop' or int(f) >= 70 else '2'
        for o in D.objects:
            if o.name.startswith('LT_S'): o.hide_render = step not in o.name.split('_')[1] or o.name[-5:-1] == '_LOD' and o.name[-1] != os.getenv('LOD', '0')
        s.render.filepath = WORK + '/m%d.png' % os.getpid(); bpy.ops.render.render(write_still=True); im = Image.open(WORK + '/m%d.png' % os.getpid()).convert('RGB'); ImageDraw.Draw(im).text((8, 6), '%s %s' % (c, f), fill=(0, 0, 0)); T.append(im)
n = int(os.getenv('COLS', 5)); w, h = T[0].size; S_ = Image.new('RGB', (w * n, h * -(-len(T) // n)))
for i, im in enumerate(T): S_.paste(im, (i % n * w, i // n * h))
S_.save(A[1])
