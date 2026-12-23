"""Pictures and the film. VIEWS=all,compare,Tuna,...,film  OUT=folder  PCT=100  SPP=48. Runs on the CPU, or DEV=GPU."""
import bpy, json, os, sys, random
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *

OUT = os.path.abspath(os.getenv('OUT', os.path.join(HERE, 'work'))); os.makedirs(OUT, exist_ok=True)
PCT, SPP = int(os.getenv('PCT', 30)), int(os.getenv('SPP', 8))
BIKE = os.path.join(ART, 'motorcycle')


def scene(path):
    with bpy.data.libraries.load(path) as (src, dst): dst.scenes = src.scenes[:1]
    return dst.scenes[0]


def bike(at=(0, 0, 0), heading=0):
    """One more motorcycle that shares its meshes with the first."""
    global parts
    if 'parts' not in globals(): parts = list(scene(os.path.join(BIKE, 'motorcycle.blend')).objects)
    new = {o: o.copy() for o in parts}
    for o, c in new.items():
        s.collection.objects.link(c); c.parent = new.get(o.parent); c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    root = next(c for o, c in new.items() if o.name.startswith('Scorchfin_Lean'))
    root.location = at; root.rotation_euler = (0, 0, radians(heading))
    return root, {o.name: c for o, c in new.items()}


def ride(nick, root, clips='riding-actions.blend', clip='Ride'):
    if nick == 'Nana':   # the finished local rider, for comparison
        path = os.path.join(ART, 'drivers', 'nana-nitro', 'nana-nitro.blend'); clips = os.path.join(BIKE, 'riding-actions.blend')
        with bpy.data.libraries.load(path) as (src, dst): dst.objects = src.objects[:]
        for ob in dst.objects: s.collection.objects.link(ob)
        rig = next(o for o in dst.objects if o.type == 'ARMATURE')
    else: rig, _ = load(nick)
    with bpy.data.libraries.load(os.path.join(HERE, clips)) as (src, dst): dst.actions = ['%s_%s' % (nick, clip)]
    rig.animation_data_create(); rig.animation_data.action = dst.actions[0]; rig.animation_data.action_slot = dst.actions[0].slots[0]
    for bar in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(bar)
    rig.parent = root; return rig


def shift(rig, frames):
    """Start a loop later, so eight riders side by side don't move in step."""
    act = rig.animation_data.action.copy(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    for bag in act.layers[0].strips[0].channelbags:
        for c in bag.fcurves:
            for k in c.keyframe_points: k.co.x += frames
            c.modifiers.new('CYCLES')


def aim(loc, target, lens, stop=None):
    loc, target = V(loc), V(target); cam = s.camera
    cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (target - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.use_dof = bool(stop)
    if stop: cam.data.dof.aperture_fstop = stop; cam.data.dof.focus_distance = (loc - target).length


def quality(x, y):
    s.render.engine = 'CYCLES'; c = s.cycles; c.samples = SPP; c.max_bounces = 4; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    if os.getenv('DEV') == 'GPU':
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL' if sys.platform == 'darwin' else 'OPTIX'
        p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; c.device = 'GPU'
    else: c.device = 'CPU'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = x, y, PCT
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
    s.render.use_motion_blur = False; s.render.use_persistent_data = True


def beach(turn=0):
    global s
    s = scene(os.path.join(ART, 'hero-buggy', 'buggy.blend')); bpy.context.window.scene = s
    bpy.data.collections['HERO BUGGY'].hide_render = True
    s.camera = s.camera.copy(); s.collection.objects.link(s.camera); s.camera.data = s.camera.data.copy()
    stage = bpy.data.objects['Shoreline • turntable']; stage.rotation_euler.z = turn
    return stage


def studio():
    """Plain background with the beach's own lamps."""
    beach()
    for ob in bpy.data.objects['Shoreline • turntable'].children: ob.hide_render = True
    w = bpy.data.worlds.new('Plain'); w.use_nodes = True; s.world = w
    w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .72, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85


def fire(roots, bank):
    """The motorcycle's own fire trail, built once and shared by every bike."""
    keep = s.camera, s.camera.rotation_euler.copy(); had = set(bpy.data.objects); f = s.frame_current
    dummy = bpy.data.objects.new('Fire root', None); s.collection.objects.link(dummy)
    first, names = bike(); names = {k.split('.')[0]: v for k, v in names.items()}
    space = dict(bpy=bpy, V=V, M=M, random=random, os=os, s=s, view='riders', root=dummy, cam=s.camera, scene=scene, stage=bpy.data.objects.new('No stage', None),
                 bike=type('B', (), dict(objects=names)), **{k: globals()[k] for k in ('radians', 'pi', 'tau', 'sin', 'cos', 'atan2', 'sqrt', 'exp')})
    code = open(os.path.join(BIKE, 'source', 'effects.py')).read(); exec(code, space)
    s.camera.rotation_euler = keep[1]; s.render.use_motion_blur = False; s.frame_set(f)
    made = [o for o in bpy.data.objects if o not in had and o.type in ('MESH', 'LIGHT') and o not in names.values()]
    lamps = [o for o in made if o.type == 'LIGHT'][1:]
    made = [o for o in made if o not in lamps]
    for o in names.values(): o.hide_render = True
    for root in roots:
        root.rotation_euler.y = radians(bank); root.location.z = -.002   # tires on the sand
        ground = M.Translation((root.location.x, root.location.y, 0)) @ M.Rotation(root.rotation_euler.z, 4, 'Z')
        for o in made:
            c = o.copy(); c.animation_data_clear(); s.collection.objects.link(c); c.matrix_world = ground @ M.Translation(o.location)
    for o in made + lamps: o.hide_render = True


def shoot(name):
    s.render.filepath = os.path.join(OUT, name + '.jpg'); bpy.ops.render.render(write_still=True)


# Frame, camera azimuth in degrees from straight ahead, camera height, look-at height, lens
CLOSE = dict(Tuna=(4, -31, 1.62, 1.215, 68), Coconut=(1, -25, 1.60, 1.225, 70), Kevin=(35, -22, 1.66, 1.205, 68), Lou=(3, -36, 1.66, 1.225, 56),
             Puddle=(2, -28, 1.50, 1.20, 64), Floats=(13, -26, 1.62, 1.28, 58), Torque=(28, -34, 1.52, 1.16, 57), Pinchy=(1, -22, 1.62, 1.20, 64))
# x, y, heading, frames later. Front row first
LINE = dict(Coconut=(-2.95, -3.0, 40, 0), Torque=(-1.0, -3.3, 28, 0), Pinchy=(1.0, -3.3, 17, 0), Tuna=(3.0, -3.0, 5, 3),
            Puddle=(-3.95, -.2, 40, 4), Kevin=(-1.95, -.5, 30, 0), Lou=(.1, -.5, 22, 30), Floats=(2.2, -.4, 11, 14))

if __name__ == '__main__':
    for view in os.getenv('VIEWS', 'all').split(','):
        bpy.ops.wm.read_factory_settings(use_empty=True); globals().pop('parts', None)
        if view == 'all':
            beach(); quality(2400, 1350); roots = []
            for nick, (x, y, h, late) in LINE.items():
                root, _ = bike((x, y, 0), h); shift(ride(nick, root), -late); roots.append(root)
            s.frame_set(1); aim((0, -11.8, 3.9), (-.1, -1.6, 1.0), 40); fire(roots, 9); shoot('all-eight')
        elif view == 'compare':
            beach(); quality(2400, 1200); roots = []
            for nick, x, h in (('Tuna', -1.9, 20), ('Nana', 0, 6), ('Torque', 1.9, -8)):
                root, _ = bike((x, 0, 0), h); ride(nick, root); roots.append(root)
            s.frame_set(6); aim((-2.1, -7.2, 1.9), (-.12, -.1, .86), 50); fire(roots, 0); shoot('next-to-nana')
        elif view.startswith('film-'):   # 48 pictures of one rider, source/film.py puts the eight together
            nick = view[5:]; studio(); quality(480, 480); s.render.resolution_percentage = 100
            s.cycles.denoising_prefilter = s.cycles.denoising_quality = 'FAST'
            root, _ = bike(); rig = ride(nick, root); a = radians(-30); aim((sin(a) * 2.9, -cos(a) * 2.9, 1.68), (-.12, 0, 1.2), 55)
            me = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig); seen = []
            for f in range(1, 49):   # the bike stands still, so after the first picture only the part where the rider moves is drawn
                s.frame_set(f); ob = me.evaluated_get(bpy.context.evaluated_depsgraph_get())
                seen += [world_to_camera_view(s, s.camera, ob.matrix_world @ v.co) for v in list(ob.data.vertices)[::5]]
            box = [max(0, min(p.x for p in seen) - .05), max(0, min(p.y for p in seen) - .05), min(1, max(p.x for p in seen) + .05), min(1, max(p.y for p in seen) + .05)]
            for f in range(1, 49):
                s.frame_set(f); s.render.use_border = f > 1; s.render.use_crop_to_border = False
                s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = box
                shoot('film/%s_%02d' % (nick, f))
            json.dump(box, open(os.path.join(OUT, 'film', nick + '.json'), 'w'))
        else:
            f, az, up, look, lens = CLOSE[view]; studio(); quality(1600, 1600)
            root, _ = bike(); ride(view, root); s.frame_set(f)
            a = radians(az); aim((sin(a) * 2.75, -cos(a) * 2.75, up), (-.13, 0, look), lens); shoot(view)
