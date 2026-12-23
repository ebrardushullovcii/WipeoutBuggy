"""The race, the tub and the hero buggy in one scene. Used by shots.py."""
import json
from base import *
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0)
import rider


def open_race(): bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE, 'race-canyon.blend'), load_ui=False)
def link(names, file):
    with bpy.data.libraries.load(file) as (a, b): b.objects = [n for n in names if n in a.objects]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return b.objects
def piece():
    D = json.load(open(HOME + '/bathtub.json')); p = D['place']; rig, o = link(['Pipe Tub rig', 'Pipe Tub'], HOME + '/bathtub.blend'); arm, kip = link(['surfer-desert', 'surfer-kip_LOD0'], HOME + '/surfer-bathtub.blend'); rig.matrix_world = Matrix.Translation((p['x'], p['y'], p['z'])) @ rot('Z', p['yaw']); rider.sit(arm, rig); return rig, arm
def show(rig, arm, f):
    c = 'Launch' if f <= END else 'Float'; g = f if f <= END else (f - END) % 60 + 1; play(rig, 'Tub_' + c, g); play(arm, 'Tub_Rider_' + c, g); play(rig, 'Tub_' + c, g)
def car():
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Photo buggy', None); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'ZXY'; return o
def camera():
    c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); bpy.context.scene.collection.objects.link(c); c.data.clip_end = 6000; c.data.lens_unit = 'FOV'; bpy.context.scene.camera = c; return c
def road(a, u=0, h=0): return V([float(q) for q in R.cross(a, u)]) + V((0, 0, h))
def drive(car, cam, a, u=0, h=0, fov=90):
    """The game's own camera: 6.6 m behind the car and 2.9 m up."""
    t = float(R.line(a)[2]); d = V((cos(t), sin(t), 0)); p = road(a, u, h); q = road(a + 4, u, h) - road(a - 4, u, h); n = atan2(q.z, hypot(q.x, q.y)); l = a - R.J[2]
    if 0 < l < 30: v = 26.4; n = .32 - l / 80; p.z = float(R.grade(R.J[2] - .1)) + max(-4.2, l * .30 - 4.9 * (l / v) ** 2) + h     # in the air
    car.location = p; car.rotation_euler = (-n, 0, t + pi / 2); cam.data.angle = radians(fov)
    e = p - d * 6.6 + Z * 2.9; cam.location = e; cam.rotation_euler = (p + d * 12 + Z * (1.4 + 12 * tan(n)) - e).to_track_quat('-Z', 'Y').to_euler()
def look(cam, eye, at_, fov): cam.location = eye; cam.data.angle = radians(fov); cam.rotation_euler = (V(at_) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
def shoot(name, w=1600, h=900):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', 12)); s.cycles.use_denoising = True; s.render.use_persistent_data = True; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = int(os.getenv('PCT', 50)); out = os.path.join(HOME, os.getenv('OUT', 'work')); os.makedirs(out, exist_ok=True); s.render.image_settings.file_format = 'PNG'; s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)
