"""The menu's pictures of the five cars and their drivers, and the two trucks from the side, on the same beach as everybody else's: photos.py <car> <side|hero|driver>...
side and hero go to art/<car>/renders, driver goes to art/drivers/<driver>/renders/hero.png. SPP=24 PCT=100 OUT=<folder> for a quick look elsewhere."""
import bpy, os, sys
from math import *
from mathutils import Vector as V
ART = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..')
PAIR = {'snow-cat': 'brrnard', 'popcorn-harvester': 'scaredy-crow', 'runaway-piano': 'bella-forte', 'lost-luggage': 'captain-jetlag', 'flying-saucer': 'auntie-gravity', 'tow-truck': 'tina-torque', 'ice-cream-truck': 'dj-coconut'}
LONG = {'tow-truck', 'ice-cream-truck'}  # almost six metres, so the camera stands further away
car = sys.argv[1]; who = PAIR[car]
# where the camera stands, what it looks at, its lens, the car's middle and turn, and where the buggy waits
VIEW = {'side': ((-9.2, .1, 1.45), (0, .1, 1.25), 50, (0, 0, 0), 0, None), 'hero': ((-3.65, -7.6, 2.0), (-.35, -.4, .95), 43, (-1.5, -.9, 0), .5, (2.2, 2.0, 0)), 'driver': ((-3.65, -7.24, 1.38), (-1.48, -.62, .815), 45, None, 0, (0, 0, 0))}


def bring(path, want, acts=lambda n: False):
    with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if want(n)]; b.actions = [n for n in a.actions if acts(n)]
    for o in b.objects: bpy.context.scene.collection.objects.link(o); o.hide_render = False
    return b.objects, b.actions


for view in sys.argv[2:]:
    bpy.ops.wm.open_mainfile(filepath=ART + '/hero-buggy/buggy.blend', load_ui=False); s = bpy.context.scene; D = bpy.data
    loc, look, lens, at, turn, buggy = VIEW[view]
    if view == 'side' and car in LONG: loc, look = (-11.8, .1, 1.75), (0, .1, 1.42)
    for l in s.view_layers: l.use = True
    wait = D.objects.new('Buggy', None); s.collection.objects.link(wait)
    for o in list(D.collections['HERO BUGGY'].all_objects):
        if buggy is None: o.hide_render = True
        elif not o.parent: o.parent = wait
    if buggy: wait.location = buggy
    if at:
        made, _ = bring(ART + f'/{car}/{car}.blend', lambda n: 'LOD' not in n); root = next(o for o in made if o.type == 'EMPTY' and not o.parent); seat = next(o for o in made if o.name.startswith('Spot_Driver')); root.location = at; root.rotation_euler.z = turn
    people, acts = bring(ART + f'/drivers/{who}/{who}.blend', lambda n: True, lambda n: n.endswith('Drive' if at else 'Garage')); rig = next(o for o in people if o.type == 'ARMATURE'); rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = acts[0]; rig.animation_data.action_slot = acts[0].slots[0]
    if at: rig.parent = seat; rig.location = (0, 0, 0)
    else: rig.location = (-2.84, -2.49, 0); rig.rotation_euler.z = .073
    if view == 'side':  # the garage shows it empty, like the others
        for o in people: o.hide_render = True
    s.frame_set(9 if at else 1)
    D.objects['Palms'].scale.x = 1.72 if view != 'side' else 1; D.objects['Islets'].location.x = -8.54 if view != 'side' else -5.039; D.objects['Islets'].scale.x = 1.28 if view != 'side' else 1
    c = s.camera; c.location = loc; c.data.lens = lens; c.rotation_euler = (V(look) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.dof.use_dof = False; D.objects['Shoreline • turntable'].rotation_euler.z = atan2(loc[0], -loc[1])
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.environ.get('SPP', 24)); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.render.use_motion_blur = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, int(os.environ.get('PCT', 100)); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'
    out = os.environ.get('OUT') or ART + (f'/{car}/renders' if at else f'/drivers/{who}/renders'); os.makedirs(out, exist_ok=True)
    s.render.filepath = os.path.join(out, {'driver': 'hero'}.get(view, view) + '.png' if not os.environ.get('OUT') else f'{car}-{view}.png'); bpy.ops.render.render(write_still=True); print('PHOTO', s.render.filepath)
