"""Contact sheet of a clip. python motion.py file.blend clip first last pictures out.png [view] [size] [lod]"""
import bpy, os, sys, tempfile
from math import *
from mathutils import Vector as V
from PIL import Image
a = sys.argv[1:] + [None] * 4; bpy.ops.wm.open_mainfile(filepath=a[0]); s = bpy.context.scene; A = bpy.data.objects['CK_Rig']; c, f0, f1, n = a[1], int(a[2]), int(a[3]), int(a[4]); px = int(a[7] or 320); lod = a[8] or '0'
s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE' if 'raw' not in a[0] else 'MATERIAL'; sh.show_cavity = True; s.view_settings.view_transform = 'Standard'; s.world = s.world or bpy.data.worlds.new('W'); s.world.color = (.62, .78, .9); sh.background_type = 'WORLD'; s.display.render_aa = '5'
me = bpy.data.meshes.new('g'); r = 70; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); s.collection.objects.link(g); m = bpy.data.materials.new('g'); m.diffuse_color = (.75, .82, .9, 1); me.materials.append(m)
VIEWS = {'front': ((-9, -40, 10), (0, -1, 7.5), 72), 'back': ((-14, 40, 12), (0, 1, 7.5), 72), 'side': ((-42, -6, 9), (0, -1, 7.5), 72), 'face': ((-3, -20, 9), (0, -2.5, 9.6), 85), 'wide': ((-46, -18, 12), (0, -8, 7), 42), 'end': ((-6, -24, 8), (0, -.6, 2.6), 60), 'low': ((-5, -18, 4), (0, -1, 3.4), 55), 'top': ((-6, -24, 14), (0, -2, 11.5), 70)}
p, t, lens = VIEWS[a[6] or 'front']; q = bpy.data.objects.new('L', bpy.data.cameras.new('L')); s.collection.objects.link(q); s.camera = q; q.location = p; q.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); q.data.lens = lens; q.data.clip_end = 900; s.render.resolution_x = s.render.resolution_y = px
for o in bpy.data.objects:
    if o.name.startswith('Klaus_'): o.hide_render = True
A.animation_data.action = None
for x in A.animation_data.nla_tracks: x.mute = x.name != c
cols = min(n, 6); out = Image.new('RGB', (cols * px, ((n + cols - 1) // cols) * px)); tmp = tempfile.mkdtemp()
for i in range(n):
    f = round(f0 + (f1 - f0) * i / max(1, n - 1)); s.frame_set(f); step = '0' if c != 'Wipeout' else '2' if f < 96 else '3'
    for o in bpy.data.objects:
        if o.name.startswith('CK_S'): o.hide_render = o.name != 'CK_S%s_Body_LOD%s' % (step, lod); o.hide_set(False)
    s.render.filepath = tmp + '/x.png'; bpy.ops.render.render(write_still=True); im = Image.open(tmp + '/x.png').convert('RGB'); from PIL import ImageDraw; ImageDraw.Draw(im).text((6, 4), '%s %d' % (c, f), (0, 0, 0)); out.paste(im, (i % cols * px, i // cols * px))
out.save(a[5])
