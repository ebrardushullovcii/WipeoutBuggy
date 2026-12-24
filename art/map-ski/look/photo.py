"""Pictures from the driver's seat, with the real buggy and the real tank. Runs on the finished file.

  python photo.py [view ...]          PCT, SPP, OUT, BUGGY and TANK (a .glb of the finished tank, with _trim next to it) are optional"""
import json, os, sys
from math import *
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
HERE = Path(__file__).resolve().parent; MAP = HERE.parent; plan = json.loads((MAP / 'work/map.json').read_text()); polar = lambda deg, r: (r * cos(radians(deg)), r * sin(radians(deg)))
# name: car x, y, heading in degrees, how far the camera looks up
CAR = {'start': (-7, -52, 118, 3.4), 'west-slope': (*polar(162.5, 258), -17.5, 0.), 'ski-jump': (*polar(57.5, 276), 237.5, -5.), 'foot-of-the-jump': (74, 118, 58, 7.), 'igloos': (133, -52, 14, 1.5), 'rink': (-150, -46, 24, 1.), 'up-the-valley': (-16, 44, 97, 5.), 'red-run': (150, 43, 24, 5.), 'under-the-lift': (-34, 88, 124, 5.), 'snowman': (-44, 176, 100, 9.),
       'cannon': (-156, -34, 150, 5.), 'black-run': (-118, -150, 190, 4.), 'nameless-run': (128, -164, -4, 4.), 'gate': (134, 212, 57.5, 5.), 'village': (150, -40, -62, 3.), 'doormat': (-226, 161, -48.4, -4.)}
AIR = {'overview': ((-90, -520, 270), (0, 0, 10), 30), 'plan': ((0, 0, 700), None, 0), 'valley': ((-250, -190, 92), (60, 60, 12), 24), 'behind-the-snowman': ((-104, 286, 72), (-54, 270, 50), 22)}
if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or [*CAR, *AIR]; bpy.ops.wm.open_mainfile(filepath=os.getenv('FILE', str(MAP / 'ski-look.blend'))); s = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    ground = next(o for o in s.objects if o.name.endswith('ground')); ht = lambda x, y: ground.ray_cast(V((x, y, 200)), V((0, 0, -1)))[1].z
    for o in s.objects:
        if o.type == 'MESH' and (o.data.name.split('.')[0].endswith(' Solid') or o.data.name.startswith(('Cache', 'Snow cannon • spring')) or o.name.startswith(('Garage', 'Tank '))): o.hide_render = True
    old = set(bpy.data.objects); tank = os.getenv('TANK')
    if tank:
        for f in (tank, tank.replace('.glb', '_trim.glb')): bpy.ops.import_scene.gltf(filepath=f)
        base = V((float(k) for k in os.getenv('TANK_AT', '0 0 0').split())); by = V((0, 0, plan['tank'])) - base
        for o in set(bpy.data.objects) - old:
            if o.parent is None: o.location += by
    with bpy.data.libraries.load(os.path.abspath(os.getenv('BUGGY', str(MAP.parent / 'hero-buggy/buggy.blend')))) as (a, b): b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '16')); s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.render.resolution_percentage = int(os.getenv('PCT', '60'))
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; eye = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); s.collection.objects.link(eye); eye.data.clip_end = 6000; s.camera = eye; s.render.use_persistent_data = True
    for n in want:
        if n in CAR:
            a, b, d, up = CAR[n]; t = radians(d); h = [ht(a + cos(t) * i - sin(t) * j, b + sin(t) * i + cos(t) * j) for i in (1.05, -1.05) for j in (-1, 1)]; z = sum(h) / 4; e = (a - 7.6 * cos(t), b - 7.6 * sin(t)); eye.location = (*e, max(z + 3.6, ht(*e) + 1.6)); look = V((a + 9 * cos(t), b + 9 * sin(t), z + up)); eye.data.type = 'PERSP'; eye.data.lens = 20
            car.location = (a, b, z); car.rotation_euler = (Matrix.Rotation(t + pi / 2, 3, 'Z') @ Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler()
        elif n in AIR:
            car.location = (0, -30, -900); p, look, lens = AIR[n]; eye.location = p; look = V(look) if look else V((0, .01, 0))
            if lens: eye.data.type = 'PERSP'; eye.data.lens = lens
            else: eye.data.type = 'ORTHO'; eye.data.ortho_scale = 1040
        else:                                                      # any place: name=x,y,z,to x,y,z,lens
            n, k = n.split("=") if "=" in n else ("close", n); k = [float(q) for q in k.split(",")]; car.location = (0, -30, -900); eye.location = k[:3]; look = V(k[3:6]); eye.data.type = 'PERSP'; eye.data.lens = k[6]
        eye.rotation_euler = (look - eye.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.abspath(os.path.join(os.getenv('OUT', str(MAP / 'work/look')), n + '.jpg')); bpy.ops.render.render(write_still=True); print('PICTURE', n)
