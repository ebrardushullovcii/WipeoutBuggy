import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import buggy, lib

args = sys.argv[sys.argv.index('--') + 1:]
opt = dict(a.split('=') for a in args)
SHOTS = dict(
    hero=((5.3, 3.7, 1.55), (-.02, 0, .93), 50),
    rear=((-5.6, 3.5, 2.2), (-.15, 0, .98), 50),
    side=((-.1, 7.4, 1.35), (-.1, 0, 1.08), 50),
    detail=((3.15, 1.45, 1.25), (1.25, .12, .74), 60),
    chase=((-6.4, 0, 3.0), (.4, 0, .9), 40),
    top=((2.2, 2.6, 4.6), (-.1, 0, .8), 50),
)

t0 = time.time()
reset()
buggy.build()
print('built', round(time.time() - t0, 1))
sc = bpy.context.scene
if opt.get('scene') == 'beach':
    import beach
    beach.build()
else:
    collection('Studio')
    MATS['floor'] = NT('Floor').set(color=(.55, .50, .44), rough=.9).m
    mesh('Floor', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], 'floor')
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .68, 1, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .75
    s = bpy.data.lights.new('Sun', 'SUN')
    s.energy, s.angle, s.color = 4.2, .03, (1, .90, .74)
    so = bpy.data.objects.new('Sun', s)
    lib.COL.objects.link(so)
    so.rotation_euler = (math.radians(48), 0, math.radians(68))

sc.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'METAL'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'METAL'
sc.cycles.device = 'GPU'
sc.cycles.samples = int(opt.get('spp', 48))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = opt.get('look', 'AgX - Medium High Contrast')
sc.view_settings.exposure = float(opt.get('ev', 0))
sc.render.resolution_x, sc.render.resolution_y = (1600, 1000)
sc.render.resolution_percentage = int(opt.get('pct', 60))
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 2000
out = opt.get('out', 'preview')
os.makedirs(out, exist_ok=True)
dg = bpy.context.evaluated_depsgraph_get()
tris = 0
by = {}
for o in bpy.data.collections['Buggy'].all_objects:
    if o.type in ('MESH', 'CURVE'):
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        k = o.name.split('.')[0]
        by[k] = by.get(k, 0) + len(me.loop_triangles)
print(sorted(by.items(), key=lambda q: -q[1])[:26])
print('BUGGY TRIS', tris, 'OBJECTS', len(bpy.data.collections['Buggy'].all_objects))
for s in opt.get('shots', 'hero').split(','):
    loc, tgt, lens = SHOTS[s]
    cam.location = loc
    cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    if 'scene' in opt:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length - .9
        cam.data.dof.aperture_fstop = 5.6
    sc.render.filepath = os.path.abspath(f'{out}/{s}.png')
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print('rendered', s, round(time.time() - t1, 1))
if 'save' in opt:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt['save']))
