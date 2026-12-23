"""The animals on their maps, with the buggy, and beside a finished driver for comparison.

  python scenes.py <map .blend> <hero-buggy folder's parent> <folder> <scene> [size %] [samples]

desert, desert-close: redwater-look.blend. dam, dam-close: the finished corner that map-dam/source/look.py writes."""
import sys
from math import radians, degrees, cos, sin, pi, atan
from pathlib import Path
import bpy
from mathutils import Vector as V, Matrix as M
HERE = Path(__file__).resolve().parent
blend, art, out, want, pct, spp = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], int((sys.argv + [50])[5]), int((sys.argv + [0, 16])[6] if len(sys.argv) > 6 else 16)
bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()))
s = bpy.context.scene
s.render.engine = 'CYCLES'
for o in s.objects:
    if o.type != 'MESH' and o.type != 'LIGHT':
        o.hide_render = o.hide_render or o.type == 'ARMATURE'
bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()
GROUND = next(o for o in s.objects if o.name.endswith('• ground'))


def drop(x, y, top=None):
    """Height of whatever is there, roofs and signs too, or only of the ground."""
    if top is None:
        return GROUND.matrix_world @ GROUND.ray_cast(GROUND.matrix_world.inverted() @ V((x, y, 99)), V((0, 0, -1)))[1]
    hit = s.ray_cast(DG, V((x, y, top)), V((0, 0, -1)))
    return hit[1] if hit[0] else V((x, y, 0))


class Place:
    """Metres ahead and to the right of a point with a heading."""
    def __init__(p, x, y, deg):
        p.o, p.t = V((x, y, 0)), radians(deg)
        p.ahead, p.right = V((cos(p.t), sin(p.t), 0)), V((sin(p.t), -cos(p.t), 0))
        p.deg = deg

    def at(p, right, ahead, up=0., top=None):
        q = p.o + p.ahead * ahead + p.right * right
        return drop(q.x, q.y, top) + V((0, 0, up))


kits = {}


def animal(name, clip, frame, at, face, size=1., lod=0, tilt=0., bank=0.):
    """face: the way it looks, in degrees around Z, 0 is east."""
    file = HERE.parent / (name + '.blend')
    with bpy.data.libraries.load(str(file)) as (a, b):
        b.objects = [n for n in a.objects if n == name or n.endswith('_LOD%d' % lod)]
        b.actions = [clip]
    rig = next(o for o in b.objects if o.type == 'ARMATURE')
    for o in b.objects:
        s.collection.objects.link(o)
        o.hide_render = False
    act = b.actions[0]
    rig.animation_data.action = act
    rig.animation_data.action_slot = act.slots[0]
    s.frame_set(int(frame))
    keep = [(p, p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for p in rig.pose.bones]
    rig.animation_data_clear()
    for p, l, q, z in keep:
        p.location, p.rotation_quaternion, p.scale = l, q, z
    rig.location = at
    rig.rotation_euler = (M.Rotation(radians(face + 90), 3, 'Z') @ M.Rotation(radians(tilt), 3, 'X') @ M.Rotation(radians(bank), 3, 'Y')).to_euler()
    rig.scale = (size,) * 3
    return rig


def crumbs(at, face):
    """Captain Crumbs, one of the finished drivers, as the yardstick."""
    with bpy.data.libraries.load(str(art / 'drivers/captain-crumbs/captain-crumbs.blend')) as (a, b):
        b.objects = list(a.objects)
        b.actions = ['Garage']
    rig = next(o for o in b.objects if o.type == 'ARMATURE')
    for o in b.objects:
        s.collection.objects.link(o)
    rig.animation_data_create()
    rig.animation_data.action = b.actions[0]
    rig.animation_data.action_slot = b.actions[0].slots[0]
    rig.location, rig.rotation_mode = at, 'XYZ'
    rig.rotation_euler = (0, 0, radians(face + 90))


def buggy(p, x=0., y=0., deg=0.):
    with bpy.data.libraries.load(str(art / 'hero-buggy/buggy.blend')) as (a, b):
        b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None)
    s.collection.objects.link(car)
    car.instance_type, car.instance_collection = 'COLLECTION', b.collections[0]
    q = p.o + p.ahead * y + p.right * x
    t = p.t + radians(deg)
    h = [drop(q.x + cos(t) * i - sin(t) * j, q.y + sin(t) * i + cos(t) * j).z for i in (1.05, -1.05) for j in (-1, 1)]
    car.location = (q.x, q.y, sum(h) / 4)
    car.rotation_euler = (M.Rotation(t + pi / 2, 3, 'Z') @ M.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ M.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler()
    return sum(h) / 4


def eye(at, to, lens):
    cam = bpy.data.objects.new('Look', bpy.data.cameras.new('Look'))
    s.collection.objects.link(cam)
    cam.data.lens, cam.data.clip_end = lens, 4000
    cam.location = at
    cam.rotation_euler = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler()
    s.camera = cam


def seat(p, look=1.6):
    """The game's camera behind the car."""
    z = buggy(p)
    e = p.o - p.ahead * 6.6
    eye((e.x, e.y, max(z + 2.9, drop(e.x, e.y).z + 1.5)), p.o + p.ahead * 9 + V((0, 0, z + look)), 22.2)


def shoot(name, w=1600, h=900):
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, pct
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces, s.cycles.diffuse_bounces = spp, True, 4, 2
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.filepath = str(out.resolve() / (name + '.png'))
    s.frame_set(0)
    bpy.ops.render.render(write_still=True)


if want == 'desert':
    p = Place(95, -90, 173)
    seat(p, 1.9)
    d = p.deg
    animal('Vulture', 'SitIdle', 100, p.at(8.6, 7.6, 0, 8), d + 200)
    animal('Vulture', 'MaskOn', 48, p.at(-3.3, 4.6), d + 165)
    animal('Vulture', 'FlyGlide', 20, p.at(-1.6, 10, 5.6), d + 215, bank=-14)
    animal('Vulture', 'Fly', 8, p.at(3.4, 17, 8.5), d + 120, lod=1)
    animal('Vulture', 'FlyGlide', 60, p.at(-13, 34, 10), d + 300, lod=1, bank=12)
    animal('Tumbleweed', 'RollLoop', 9, p.at(3.5, 3.4, .93), d + 112)
    animal('Tumbleweed', 'Peek', 22, p.at(-6.6, 8.6, .93), d + 190)
    animal('Tumbleweed', 'DashLoop', 4, p.at(-5.0, 19, .93), d + 60, lod=1)
if want == 'desert-close':
    p = Place(95, -90, 173)
    buggy(p, 3.9, 3.4, 215)
    d = p.deg
    animal('Vulture', 'SitIdle', 0, p.at(.55, 1.0), d + 188)
    animal('Tumbleweed', 'Peek', 22, p.at(-1.75, 1.7, .93), d + 172)
    crumbs(p.at(2.15, .55), d + 188)
    c, a = p.at(.3, -4.6, 1.35), p.at(.3, 2, 1.0)
    eye(c, a, 32)
if want == 'dam':
    p = Place(-122, 70, 70)
    seat(p, 1.7)
    d = p.deg
    animal('Heron', 'Startle', 10, p.at(-3.6, 6.6), d + 200)
    animal('Heron', 'ReedIdle', 40, p.at(-6.1, 10.5), d + 175)
    animal('Heron', 'StandIdle', 30, p.at(-10.0, 15), d + 250)
    animal('Heron', 'Fly', 8, p.at(3.4, 15, 3.6), d + 250)
    animal('Heron', 'TakeOff', 18, p.at(-1.6, 17), d + 60, lod=1)
    animal('Beaver', 'RunLoop', 4, p.at(2.5, 6.0), d + 140)
    animal('Beaver', 'Slap', 31, p.at(5.0, 8.0), d + 205)
    animal('Beaver', 'GnawIdle', 40, p.at(6.6, 12.5, 0, 60), d + 215)
if want == 'dam-close':
    p = Place(-122, 70, 70)
    buggy(p, 3.9, 4.0, 215)
    d = p.deg
    animal('Heron', 'StandIdle', 0, p.at(-1.35, 1.6), d + 172)
    animal('Beaver', 'GnawIdle', 0, p.at(.45, .9), d + 184)
    crumbs(p.at(2.1, .6), d + 188)
    eye(p.at(.3, -4.7, 1.45), p.at(.3, 2, 1.2), 30)
shoot(want)
