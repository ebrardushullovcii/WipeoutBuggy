"""Quick checks. blender -b -P look.py -- build [parts]          models everything into work/raw.blend, processor only
blender -b work/raw.blend -P look.py -- view step[,step] [size]   small pictures on the graphics chip. views: front back left top three face"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:] + [None] * 3
if a[0] == 'build':
    from base import *
    import king
    king.make(None if not a[1] or a[1] == 'all' else a[1].split(','), True); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw.blend'); print('BUILT')
else:
    import bpy
    from mathutils import Vector as V
    W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work'); s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = False; sh.show_backface_culling = True; s.view_settings.view_transform = 'Standard'; s.world = s.world or bpy.data.worlds.new('W'); s.world.color = (.62, .78, .9); sh.background_type = 'WORLD'
    VIEWS = {'front': ((3, -46, 11), (0, 0, 8.6), 50), 'back': ((-6, 46, 13), (0, 0, 8.4), 50), 'left': ((46, -4, 11), (0, 0, 8.6), 50), 'three': ((-26, -36, 13), (0, 0, 8.4), 50), 'rear': ((9, 34, 3), (0, 3, 3), 50), 'top': ((0, -8, 58), (0, 0, 0), 50), 'face': ((2, -17, 14.6), (0, 0, 13.7), 60), 'mouth': ((2.2, -13, 13.4), (.1, 0, 13.0), 110), 'body': ((5, -26, 11), (0, 0, 10.4), 60)}
    c = bpy.data.objects.new('LOOK', bpy.data.cameras.new('LOOK')); s.collection.objects.link(c); s.camera = c; c.data.clip_end = 900; n = int(a[2] or 560); s.render.resolution_x = s.render.resolution_y = n; s.render.image_settings.file_format = 'PNG'
    for m in bpy.data.materials: m.use_backface_culling = True
    for step in (a[1] or '0').split(','):
        for o in bpy.data.objects:
            if o.name.startswith('KK_S'): o.hide_render = step not in o.name.split('_')[1]
        for v in a[0].split(','): p, t, l = VIEWS[v]; c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = l; s.render.filepath = '%s/l-%s-%s.png' % (W, v, step); bpy.ops.render.render(write_still=True)
