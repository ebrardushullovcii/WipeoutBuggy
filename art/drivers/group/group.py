"""All ten drivers around the buggy, for the title and the driver screen. Reads the driver files and the buggy, changes nothing.
blender -b -P group.py -- [percent] [samples] [CPU|GPU] [wide|clean]"""
import bpy, os, sys
from math import *
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE); a = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) + [None] * 4
PCT, SPP, DEV, VIEW = int(a[0] or 40), int(a[1] or 8), a[2] or 'CPU', a[3] or 'wide'
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, '../hero-buggy/buggy.blend'), load_ui=False); s = bpy.context.scene
# who, x, y, turn (degrees, positive looks to their left). 'roof' stands on whatever is there
CAST = [('sir-floats', -3.24, -1.95, 17, 0), ('tina-torque', -2.17, -2.45, 12, 0), ('big-tuna', -1.93, -.85, 8, 0), ('nana-nitro', -.98, -2.7, 5, 0), ('captain-crumbs', .12, .42, -3, 'roof'),
        ('kevin-the-intern', 1.08, -2.75, -2, 0), ('professor-puddle', 2.12, -.95, -8, 0), ('pinchy', 2.3, -2.45, -10, 0), ('lucky-lou', 3.42, -.95, -13, 0), ('dj-coconut', 3.55, -2.15, -16, 0)]
FRAME = {}
def top(x, y):
    bpy.context.view_layer.update(); z = 0
    for dx in (-.09, 0, .09):
        for dy in (-.12, 0, .06): ok, q, *_ = s.ray_cast(bpy.context.evaluated_depsgraph_get(), V((x + dx, y + dy, 6)), V((0, 0, -1))); z = max(z, q.z if ok else 0)
    return z
for who, x, y, turn, z in CAST:
    if z == 'roof': z = top(x, y); print('ROOF', round(z, 3))
    f = os.path.join(D, who, who + '.blend')
    if not os.path.exists(f): print('MISSING', who); continue
    with bpy.data.libraries.load(f) as (src, dst): dst.objects = src.objects; dst.actions = [n for n in src.actions if 'Garage' in n]
    rig = next(o for o in dst.objects if o.type == 'ARMATURE'); act = dst.actions[0]; tmp = bpy.data.collections.new(who); s.collection.children.link(tmp)
    for o in dst.objects: tmp.objects.link(o)
    rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; s.frame_set(FRAME.get(who, 1)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); made = []
    for o in dst.objects:
        if o.type == 'MESH' and o.find_armature() == rig: made.append(bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); made[-1].transform(o.matrix_world)
    for o in list(dst.objects): bpy.data.objects.remove(o, do_unlink=True)
    low = min(v.co.z for m in made for v in m.vertices)
    for m in made: q = bpy.data.objects.new(who, m); tmp.objects.link(q); q.location = (x, y, z - low); q.rotation_euler.z = radians(turn)
    print('PLACED', who, act.name, round(max(v.co.z for m in made for v in m.vertices) - low, 2), 'm', flush=True)
B = bpy.data.objects; B['Shoreline • turntable'].rotation_euler.z = 0; B['Palms'].scale.x = 1.9; B['Islets'].scale.x = 1.4
c = s.camera; loc, tgt = V((0, -11.0, 2.35)), V((-.03, -.6, 1.36)); c.location = loc; c.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 37.4; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 8; c.data.dof.focus_distance = 8.8
p = bpy.context.preferences.addons['cycles'].preferences
if DEV == 'GPU':
    for kind in (('METAL',) if sys.platform == 'darwin' else ('OPTIX', 'CUDA', 'HIP')):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); [setattr(d, 'use', d.type == kind) for d in p.devices]
s.render.engine = 'CYCLES'; s.cycles.device = DEV; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, PCT; s.render.use_motion_blur = False; s.render.filepath = os.path.join(HERE, 'renders' if PCT >= 100 else 'work', 'all-drivers.png'); bpy.ops.render.render(write_still=True); print('SHOT', s.render.filepath.split('/')[-1])
