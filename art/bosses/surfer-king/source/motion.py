"""Clip sheets on the graphics chip. blender -b work/raw-rig.blend -P motion.py -- clip first last pictures [view] [size]"""
import bpy, os, sys
from math import *
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:] + [None] * 4; W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work'); s = bpy.context.scene; A = bpy.data.objects.get('KK_Rig') or bpy.data.objects['KW_Rig']; c, f0, f1, n = a[0], int(a[1]), int(a[2]), int(a[3]); size = int(a[5] or 300)
s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = False; s.view_settings.view_transform = 'Standard'; s.world = s.world or bpy.data.worlds.new('W'); s.world.color = (.62, .78, .9); sh.background_type = 'WORLD'; s.display.render_aa = 'FXAA'
me = bpy.data.meshes.new('g'); r = 70; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); s.collection.objects.link(g); m = bpy.data.materials.new('g'); m.diffuse_color = (.6, .42, .25, 1); me.materials.append(m)
VIEWS = {'front': ((-9, -44, 13), (0, -1, 8)), 'back': ((-14, 44, 16), (0, 1, 7)), 'side': ((-46, -10, 11), (0, 0, 7.5)), 'low': ((-9, -26, 6), (0, -1, 4))}; p, t = VIEWS[a[4] or 'front']; q = bpy.data.objects.new('L', bpy.data.cameras.new('L')); s.collection.objects.link(q); s.camera = q; q.location = p; q.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); q.data.lens = 50; q.data.clip_end = 900; s.render.resolution_x = s.render.resolution_y = size; s.render.image_settings.file_format = 'PNG'
for x in A.animation_data.nla_tracks: x.mute = x.name != c
A.animation_data.action = None
for i in range(n):
    f = round(f0 + (f1 - f0) * i / max(1, n - 1)); s.frame_set(f); step = '3' if c in ('Float', 'Puddle_Wave') else '0' if c != 'Wipeout' else '2' if f < 93 else '3'
    for o in bpy.data.objects:
        if o.name.startswith('KK_S'): o.hide_render = step not in o.name.split('_')[1]
    s.render.filepath = '%s/m-%s-%03d.png' % (W, c, f); bpy.ops.render.render(write_still=True)
