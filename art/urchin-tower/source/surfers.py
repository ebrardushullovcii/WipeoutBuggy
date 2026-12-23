"""Hopping on one foot: the clip that every surfer needs who stepped on a small urchin. On the skeleton of the crowd, so all six looks can play it.

python surfers.py               -> surfer-hop.blend and .glb. The surfer in the file is only there to look at.
python surfers.py look 1 5 9    -> work/surfers.png, those frames. AZ turns the camera, LOOK picks another of the crowd
"""
import os
import sys
from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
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
BODY = [v.index for v in kip.data.vertices if not any(kip.vertex_groups[g.group].name == 'board' and g.weight > .5 for g in v.groups)]
LAST = 30                                                          # one second, two hops. Frame 31 is frame 1 again


def board(at=(0, 0, 0), turn=(0, 0, 0)):
    """Moves the surfboard: a shift from its place beside him and a turn about its middle."""
    p = arm.pose.bones['board']
    m = p.bone.matrix_local.to_3x3()
    p.rotation_mode = 'QUATERNION'
    p.location = m.transposed() @ V(at)
    p.rotation_quaternion = (m.transposed() @ poses['E3'](*turn) @ m).to_quaternion()


def lowest():
    bpy.context.view_layer.update()
    e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    low = min(m.vertices[i].co.z for i in BODY)
    e.to_mesh_clear()
    return low


def reach(side, goal, pole):
    """Puts a hand on a point, elbow towards the pole."""
    from mathutils import Matrix
    up, fore, hand = (arm.pose.bones[n + side] for n in ('upperarm.', 'forearm.', 'hand.'))
    bpy.context.view_layer.update()
    a, l1, l2 = up.head.copy(), (fore.head - up.head).length, (hand.head - fore.head).length
    d = V(goal) - a
    k = max(abs(l1 - l2) * 1.05, min(d.length, (l1 + l2) * .995))
    d = d.normalized()
    x = (l1 * l1 - l2 * l2 + k * k) / (2 * k)
    o = V(pole) - d * V(pole).dot(d)
    elbow = a + d * x + o.normalized() * max(0, l1 * l1 - x * x) ** .5
    for p, end in ((up, elbow), (fore, a + d * k)):
        bpy.context.view_layer.update()
        q = p.y_axis.rotation_difference(end - p.head)
        p.matrix = Matrix.Translation(p.head) @ (q.to_matrix() @ p.matrix.to_3x3()).to_4x4()


def hop(f):
    """Ow, ow, ow. Holds his right foot in both hands and hops on the left. The hop itself is in the clip, moving about is up to the game."""
    a = tau * (f - 1) / LAST
    h = abs(sin(a))                                                # two hops
    air, down = h ** .8, max(0, 1 - h * 2.6)                       # down: the knee gives when he lands
    s = sin(a)
    pose(arm, (6 + 6 * down, -9 + 5 * s, 10 * s), (0, 0, 0), (10 + 6 * down, 5 * s, 0), (8, 4 * s, 0), (-30 + 10 * down, 12 * s, 14 * sin(2 * a + .6)),
         ua=((-.50, -.75, -.40), (.45, -.75, -.40)), fa=((.45, -.80, -.30), (-.65, -.75, -.30)),
         th=((-.62, -.95, .42 + .05 * down), (.10, -.10 - .34 * down, -.95)), ca=((.66, -.62, -.12), (-.02, .10 + .52 * down, -.98)), foot=((-62, 0, 24), (4 + 26 * h, 0, 6)))
    bpy.context.view_layer.update()
    foot = arm.pose.bones['foot.R']
    m = foot.head.lerp(foot.tail, .1)
    reach('R', m + V((-.10, .02, -.03)), (-1, .2, -.4))
    reach('L', m + V((.12, .05, -.02)), (1, .2, -.4))
    board((.30, .34, -.18), (0, 10 + 4 * s, 10))
    p = arm.pose.bones['pelvis']
    p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, .30 * air - lowest()))


if len(sys.argv) > 1 and sys.argv[1] == 'look':
    from PIL import Image
    s = scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 60
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 330, 420; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    sheets = []
    for j in sys.argv[2:]:
        f, _, az = j.partition(':')
        az = radians(float(az or os.getenv('AZ', '-38'))); c.location = V((0, 0, 1.15)) + V((sin(az), -cos(az), .12)) * 5.6; c.rotation_euler = (V((0, 0, 1.1)) - c.location).to_track_quat('-Z', 'Y').to_euler()
        hop(int(f))
        s.render.filepath = HOME + '/work/s_.png'; bpy.ops.render.render(write_still=True)
        sheets.append(Image.open(s.render.filepath).convert('RGB'))
    n = min(6, len(sheets))
    sheet = Image.new('RGB', (330 * n, 420 * ((len(sheets) + n - 1) // n)))
    for k, i in enumerate(sheets): sheet.paste(i, (k % n * 330, k // n * 420))
    sheet.save(HOME + '/work/surfers.png')
    raise SystemExit

poses['clip'](arm, 'Surfer_Hop', LAST + 1, hop, 1)
poses['rest'](arm)
for t in arm.animation_data.nla_tracks: t.mute = False
for a in bpy.data.actions: a.use_fake_user = True
for i in bpy.data.images:                                          # he is only there to look at, so a small copy of the crowd's picture will do
    if i.size[0] > 1024:
        i.scale(1024, 1024)
        i.pack()
scene.frame_start, scene.frame_end = 1, LAST
bpy.ops.object.select_all(action='DESELECT')
kip.name = kip.data.name = 'Kip'
arm.hide_viewport = False
arm.select_set(True)
kip.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-hop.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/surfer-hop.blend')
print('OUT saved surfer-hop')
