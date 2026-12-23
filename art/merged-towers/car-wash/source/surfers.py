"""What the Car Wash does to a surfer: one clip on the skeleton of the crowd, so all six looks can play it, and foam for his head.

python surfers.py               -> surfer-scrubbed.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look 1 5 9    -> work/surfers.png, those frames
"""
import os
import random
import sys
from math import cos, pi, radians, sin, tau

import bpy
import bmesh
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
LOOK = os.getenv('LOOK', 'kip')

# pose(), clip() and the other helpers of the clips that the weapons use
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False)
scene = bpy.context.scene
arm = bpy.data.objects['surfer-crowd']
kip = bpy.data.objects['surfer-%s_LOD0' % LOOK]
kip.hide_viewport = kip.hide_render = False
arm.animation_data_clear()
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.render.fps = 30
FEET = [v.index for v in kip.data.vertices if any(kip.vertex_groups[g.group].name in ('foot.L', 'foot.R') and g.weight > .5 for g in v.groups)]


def board(at=(0, 0, 0), turn=(0, 0, 0)):
    """Moves the surfboard: a shift from its place beside him and a turn about its middle."""
    p = arm.pose.bones['board']
    m = p.bone.matrix_local.to_3x3()
    p.rotation_mode = 'QUATERNION'
    p.location = m.transposed() @ V(at)
    p.rotation_quaternion = (m.transposed() @ poses['E3'](*turn) @ m).to_quaternion()


BOARD = [v.co.copy() for v in kip.data.vertices if any(kip.vertex_groups[g.group].name == 'board' and g.weight > .5 for g in v.groups)]
BOARD = V([(min(p[k] for p in BOARD) + max(p[k] for p in BOARD)) / 2 for k in range(3)])


def under(middle, turn):
    """Puts the middle of the board there."""
    head = arm.data.bones['board'].head_local
    board(V(middle) - head - poses['E3'](*turn) @ (BOARD - head), turn)


def stand(height=0.):
    """Puts his heels on the sand."""
    bpy.context.view_layer.update()
    e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    low = min(m.vertices[i].co.z for i in FEET)
    e.to_mesh_clear()
    p = arm.pose.bones['pelvis']
    p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, height - low))


SCRUBBED = 32


def scrubbed(f):
    """The brush pushes him along, backwards on his own surfboard. No use fighting it, so he washes his hair."""
    w = tau * (f - 1) / SCRUBBED
    rub, shake = sin(w * 4), sin(w * 8)
    wiggle = sin(w * 2)
    pose(arm, (-20 + 2.0 * shake, 3 * wiggle, 5 * sin(w)), (.03 * wiggle, .10, -.10), (-4, 5 * wiggle, 0), (6 + 2 * shake, -4 * wiggle, 6 * rub), (15 + 4 * rub, 9 * wiggle, 9 * rub),
         ua=((-.86, -.12, .62 + .10 * rub), (.86, -.12, .62 - .10 * rub)), fa=((.62, .10 + .30 * rub, .72), (-.62, .10 - .30 * rub, .72)),
         th=((-.26, -.84 + .06 * shake, -.52), (.26, -.80 - .06 * shake, -.58)), ca=((-.08, -.44, -.90), (.08, -.40, -.92)), foot=((-34 + 4 * shake, 0, -14), (-34 - 4 * shake, 0, 14)))
    under((.02 * wiggle, -.42, .09 + .03 * abs(shake)), (-90 + 2.5 * shake, 0, 180 + 4 * wiggle))
    stand(.165 + .03 * abs(shake))


CLIPS = {'Surfer_Scrubbed': (SCRUBBED + 1, scrubbed)}


def soap():
    """A heap of foam for his hair and a beard. Origin on the head bone, facing -Y, sized for all six."""
    head = arm.data.bones['head'].head_local
    names = [g.name for g in kip.vertex_groups]
    pts = [v.co for v in kip.data.vertices if any(names[g.group] == 'head' and g.weight > .5 for g in v.groups)]
    top, front = max(p.z for p in pts), min(p.y for p in pts)
    print('OUT head', [round(q, 3) for q in head], 'top', round(top, 3), 'front', round(front, 3), 'side', round(max(p.x for p in pts), 3), 'bottom', round(min(p.z for p in pts), 3))
    r = random.Random(2)
    bm = bmesh.new()
    lumps = []
    for i in range(13):                                          # hair
        a, k = i * 2.4, ((i + .4) / 13) ** .5
        lumps.append((V((.24 * k * cos(a), .02 + .24 * k * sin(a), top - .07 + .20 * (1 - k * k))), r.uniform(.10, .145)))
    lumps += [(V((.03, 0, top + .21)), .085), (V((.07, -.02, top + .30)), .05)]
    for i in range(9):                                           # beard, under the mouth and along the jaw
        a = radians(-74 + 148 * i / 8)
        lumps.append((V((.29 * sin(a), -.29 * cos(a) + .02, 1.29 + .13 * (1 - cos(a)) + r.uniform(-.01, .01))), r.uniform(.080, .096)))
    for x, y, z, q in ((-.08, -.33, 1.25, .085), (.08, -.33, 1.25, .085), (0, -.34, 1.235, .095), (.01, -.32, 1.15, .080), (.015, -.32, 1.07, .055), (.03, -.33, 1.0, .035)): lumps.append((V((x, y, z)), q))
    for p, q in lumps: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q, matrix=Matrix.Translation(p - head))
    me = bpy.data.meshes.new('SurferFoam')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('SurferFoam', me)
    scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode, m.voxel_size, m.use_smooth_shade = 'VOXEL', .028, True
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 1
    n = sum(len(p.vertices) - 2 for p in bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())).polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 900 / n
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = out
    out.name = 'SurferFoam'
    mat = bpy.data.materials.new('M_SurferFoam')                 # plain white, so it needs no picture
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (.93, .96, 1, 1), .85
    out.materials.clear()
    out.materials.append(mat)
    o.parent, o.parent_type, o.parent_bone = arm, 'BONE', 'head'
    bone = arm.data.bones['head']
    o.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    o.location = head
    return o


foam = soap()

if len(sys.argv) > 1 and sys.argv[1] == 'look':
    from PIL import Image
    s = scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 60
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 420, 500; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    sheet = Image.new('RGB', (420 * (len(sys.argv) - 2), 500))
    for k, f in enumerate(sys.argv[2:]):
        f, az = (f.split(':') + ['-24'])[:2]
        az = radians(float(az)); c.location = V((0, 0, 1.15)) + V((sin(az), -cos(az), .12)) * 5.2; c.rotation_euler = (V((0, 0, 1.15)) - c.location).to_track_quat('-Z', 'Y').to_euler()
        scrubbed(int(f))
        s.render.filepath = HOME + '/work/s_.png'; bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(s.render.filepath).convert('RGB'), (k * 420, 0))
    sheet.save(HOME + '/work/surfers.png')
    raise SystemExit

for name, (frames, fn) in CLIPS.items(): poses['clip'](arm, name, frames, fn, 1)
poses['rest'](arm)
for t in arm.animation_data.nla_tracks: t.mute = False
for a in bpy.data.actions: a.use_fake_user = True
for i in bpy.data.images:                       # he is only there to look at, so a small copy of the crowd's picture will do
    if i.size[0] > 1024:
        i.scale(1024, 1024)
        i.pack()
bpy.ops.object.select_all(action='DESELECT')
kip.name = kip.data.name = 'Kip'
arm.hide_viewport = False
for o in (arm, kip, foam): o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-scrubbed.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-scrubbed.blend')
print('OUT saved surfer-scrubbed')
