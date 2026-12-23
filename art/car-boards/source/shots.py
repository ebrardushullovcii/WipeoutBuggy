"""Pictures. The lake ones use the scene of the last ride, so run ../../map-dam/pieces/last-ride/source/props.py once before.

python shots.py all|chase [percent]      [samples]           on the lake of the giant dam
python shots.py film [percent] [samples]                    120 frames in work/film; EVERY=3 PART=0, 1 and 2 share them out, finished ones are skipped
python shots.py car "Tow Truck" [percent] [samples] [back]    one car on its board, plain background
python shots.py top|under [percent] [samples]                 all six boards alone
Everything lands in ../work."""
import json
import os
import sys

ASK = sys.argv[1:] + [''] * 5; WHAT = ASK[0]
NAME = ASK[1] if WHAT == 'car' else ''; PCT, SPP = [int(q or d) for q, d in zip(ASK[2:4] if NAME else ASK[1:3], (50, 16))]
from common import ART, HOME, kit, tool
from kit import *
import cars
from common import HOME

WORK = os.path.join(HOME, 'work'); os.makedirs(WORK, exist_ok=True); INFO = json.load(open(os.path.join(HOME, 'car-boards.json')))['boards']; LAST = ('map-dam', 'pieces', 'last-ride', 'source')


def boards(names):
    """Brings the boards in. Gives {name: (rig, car)}."""
    with bpy.data.libraries.load(os.path.join(HOME, 'car-boards.blend')) as (a, b): b.objects = [n for n in a.objects if any(n in (k + ' board rig', 'Board ' + k, 'Wake ' + k) for k in names)]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return {k: (next(o for o in b.objects if o.name.startswith(k + ' board rig')), cars.load(k)[0]) for k in names}
def ride(pair, clip_, f, M):
    """Puts board and car at M. The car follows the bone that is there for it."""
    rig, car = pair; rig.matrix_world = M; play(rig, clip_, f); b = rig.pose.bones['car']; car.matrix_world = M @ b.matrix @ b.bone.matrix_local.inverted()


def lake():
    old = sys.argv; sys.argv = ['shots.py', 'rings', str(PCT), str(SPP), 'work']; L = tool('lake', *LAST, 'shots.py'); sys.argv = old; L.HOME = HOME; return L
def cruise(L, t):
    """Where the last ride is at second t, but on the water instead of on the king's board."""
    d = L.heading(t); p = L.where(t); p.z = L.level(t); return Matrix.Translation(p) @ Matrix.Rotation(L.yaw(d), 4, 'Z')


def all_six():
    L = lake(); t = 30.6; z = L.level(t); L.water(z); L.tank(); M = cruise(L, t) @ rot('Z', 180); G = boards(list(INFO))                 # they come towards you, the dam behind them
    for (n, x, y, turn), f in zip((('Buggy', 0, -2.5, 0), ('Monster Truck', 5.2, 2.2, 5), ('Ice Cream Truck', -5.0, 1.8, -5), ('Tow Truck', 10.6, 6.5, 9), ('Motorcycle', -9.2, 4.4, -9), ('Shopping Cart', -13.0, 7.6, -11)), (1, 9, 17, 25, 33, 41)):
        ride(G[n], 'Board_Surf', f, M @ at(x, y, INFO[n]['water_below_wheels']) @ rot('Z', turn))
    L.camera(M @ V((-1.0, -14.5, 5.6)), M @ V((-1.0, 3, .9)), 23); L.shoot('all-six', 1600, 900)


def chase():
    L = lake(); t = 29.35; z = L.level(t); L.water(z); L.tank(); M = cruise(L, t); G = boards(['Buggy']); ride(G['Buggy'], 'Board_Surf', 9, M @ at(0, 0, INFO['Buggy']['water_below_wheels']))
    L.crowd(M, z, [(7, 4), (9.5, 9.5), (5, 14), (13, 15), (-9, 8), (8, 22), (17, 24), (1, 28), (-7, 36), (12, 33), (22, 34), (3, 44), (-14, 47), (16, 48)]); L.camera(M @ V((.4, 9.2, 4.0)), M @ V((-.6, -14, 1.2)), 22); L.shoot('chase', 1600, 900)


def film():
    """A jump into the lake: the board flips out in the air, takes the landing, surfs, and folds away in the next jump."""
    L = lake(); t = 29.35; z = L.level(t); L.water(z); L.tank(); G = boards(['Buggy']); up = INFO['Buggy']['water_below_wheels']; M0 = cruise(L, t); L.crowd(M0, z, [(7, 14), (-9, 22), (8, 32), (15, 40), (-7, 52), (12, 60), (4, 70), (-14, 64)])
    cam = None; s = bpy.context.scene; out = os.path.join(WORK, 'film'); os.makedirs(out, exist_ok=True); down = 27
    for i in range(1, 121):
        q = i / 30; y = -15 * q; h = max(0., 3.4 * (1 - (i / down) ** 2)) if i < down else max(0., 2.6 * (1 - ((i - 114) / 14) ** 2)) if i > 100 else 0; x = 0 if i < 45 else 1.6 * sin((i - 45) / 60 * pi) ; lean = 0 if i < 45 else -7 * cos((i - 45) / 60 * pi) * ease((i - 45) / 10) * ease((112 - i) / 10); M = M0 @ at(x, y, up + h) @ rot('Z', lean * .8) @ rot('X', -9 * (1 - i / down) if i < down else -7 * ease((i - 98) / 8)) @ rot('Y', lean * .6)
        c, f = ('Board_Flip_Out', max(1, i - 6)) if i < 25 else ('Board_Land', max(1, i - down + 1)) if i < down + 16 else ('Board_Surf', (i - down - 16) % 48 + 1) if i < 104 else ('Board_Fold_In', min(16, i - 103))
        ride(G['Buggy'], c, f, M)
        for o in G['Buggy'][0].children: o.hide_render = i < 7 or i > 118 or o.name.startswith('Wake') and h > .05           # no foam in the air
        if cam: bpy.data.objects.remove(cam)
        L.camera(M0 @ V((4.6 - .02 * i, y + 8.6, 3.5 + .25 * h)), M0 @ V((x * .6, y - 3, .7 + .75 * h)), 24); cam = s.camera
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, PCT; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.use_persistent_data = True; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95; s.render.filepath = os.path.join(out, '%03d.jpg' % i)
        if i % int(os.getenv('EVERY', 1)) == int(os.getenv('PART', 0)) and not os.path.exists(s.render.filepath): bpy.ops.render.render(write_still=True)


def studio(name, target, az, el, view, w, h, floor, sea=None):
    S = tool('studio', *LAST, 'studio.py'); S.light(target, view / 2, SPP, floor=floor); S.HOME = HOME; s = bpy.context.scene
    if sea is not None:
        g = bpy.data.meshes.new('sea'); g.from_pydata([(-150, -150, sea), (150, -150, sea), (150, 150, sea), (-150, 150, sea)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('sea', g); s.collection.objects.link(o); m = bpy.data.materials.new('sea'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.03, .30, .35, 1); p.inputs['Roughness'].default_value = .35; g.materials.append(m)
    S.aim(target, az, el, view); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, PCT; s.render.filepath = os.path.join(WORK, name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', name)


def car(n, back):
    bpy.ops.wm.read_factory_settings(use_empty=True); G = boards([n]); ride(G[n], 'Board_Surf', 1, Matrix()); q = INFO[n]; long = q['tail_y'] - q['nose_y']; key = n.lower().replace(' ', '-')
    studio(key + ('-back' if back else ''), V((0, (q['tail_y'] + q['nose_y']) / 2, .75)), 168 if back else -38, 30, long * (1.12 if back else 1.16), 1600, 1000, -4, -q['water_below_wheels'])


def alone(below):
    bpy.ops.wm.read_factory_settings(use_empty=True); G = boards(list(INFO)); x = 0; turn = rot('Y', 180) if below else Matrix()
    for n, (rig, c) in G.items():
        w = INFO[n]['size'][0] * .5 + .25; x += w; play(rig, 'Board_Fold_In', 1); rig.matrix_world = at(x, 0, 0) @ turn; x += w
        for o in [c, *c.children_recursive]: bpy.data.objects.remove(o)
        for o in rig.children: o.hide_render = o.name.startswith('Wake')
    studio('under' if below else 'top', V((x / 2, .1, 0)), 0 if below else 180, 58, x * 1.03, 1920, 900, -1.2)


if WHAT == 'car': car(NAME, 'back' in ASK)
elif WHAT in ('top', 'under'): alone(WHAT == 'under')
else: {'all': all_six, 'chase': chase, 'film': film}[WHAT]()
