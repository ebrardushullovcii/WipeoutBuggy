"""Pictures of the finished file on a plain background.
python look.py sheet <clip> <first,last,step or a,b,c> [side degrees] [height] [lod]   many small frames of one clip -> ../work/sheet-<clip>-<side>.png
python look.py close <name ...> [px]                                                   large close-ups, see VIEWS -> ../work/close-<name>.png"""
import os, sys, time; os.environ.setdefault('QUIET', '1')
from dustin import *
OUT = os.path.join(HOME, 'work'); os.makedirs(OUT, exist_ok=True)


def load():
    """The skeleton with its meshes, at the origin."""
    s = reset()
    with bpy.data.libraries.load(os.path.join(HOME, 'dustin.blend')) as (a, b): b.objects = a.objects
    O = {o.name: o for o in b.objects}
    for o in O.values(): s.collection.objects.link(o); o.hide_set(False)
    return O
def play(O, clip, frame, lod=0):
    """Frame 1 is the first."""
    for x in O['Dustin'].animation_data.nla_tracks: x.mute = x.name != clip
    O['Dustin'].update_tag()
    for l in (0, 1, 2): O['Dustin_LOD%d' % l].hide_render = l != lod
    bpy.context.scene.frame_set(int(frame), subframe=frame % 1)
def light(size=3., tone=(.40, .50, .60), sun=1., floor=True):
    """A soft room, scaled to what's in it."""
    s = bpy.context.scene; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .6
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .3; room = bpy.data.objects.new('room', None); s.collection.objects.link(room)
    for az, el, e, col, wide in ((-42, 42, 40, (1, .95, .87), 1), (58, 16, 13, (.8, .9, 1), 1.4), (172, 46, 34, (1, 1, 1), .9)):
        l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * 1.3 * wide; l.energy = e * (size * 1.3) ** 2 * sun; l.color = col; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.parent = room; a, b = radians(az), radians(el); v = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b))); o.location = v * size * 2.8; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    if floor:
        n = 16; R_ = size * 3; prof = [(-R_ * 3, 0)] + [(R_ + R_ * .6 * sin(t), R_ * .6 * (1 - cos(t))) for t in np.linspace(0, pi / 2, n)] + [(R_ * 1.6, R_ * 5)]; me = bpy.data.meshes.new('floor'); me.from_pydata([(x, y, z) for y, z in prof for x in (-R_ * 6, R_ * 6)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('floor', me); s.collection.objects.link(o); o.parent = room
        m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*tone, 1); p.inputs['Roughness'].default_value = .95; me.materials.append(m)
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 2000; return room, c
def aim(room, c, at, az, el, wide):
    a, b = radians(az), radians(el); v = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b))); room.rotation_euler.z = a; room.location = (at[0], at[1], 0); c.location = V(at) + v * wide * 85 / 36; c.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
def shoot(path, w, h, spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.image_settings.compression = 15; s.render.filepath = path; bpy.ops.render.render(write_still=True)


# name: clip, frame, side, height, middle, width of the picture in metres, width : height
VIEWS = {'waits': ('Dustin_Idle', 12, 32, 10, (0, -.38, .66), 2.5, 1.25), 'sucks': ('Dustin_Suck_Loop', 6, 26, 5, (0, 0, .98), 2.7, 1), 'burps': ('Dustin_Burp', 16, 30, 7, (0, 0, .98), 2.8, 1), 'full': ('Dustin_Burp', 12, 18, 6, (0, 0, .92), 2.6, 1),
         'back': ('Dustin_Idle', 30, 148, 12, (0, -.1, .66), 2.4, 1.25), 'flies': ('Dustin_Fly', 5, 40, 6, (0, 0, 1.0), 2.8, 1), 'face': ('Dustin_Idle', 5, 14, 7, (0, -.3, .8), 1.5, 1.2)}
if __name__ == '__main__':
    A = sys.argv[1:]; O = load()
    if A[0] == 'sheet':
        from PIL import Image
        clip = A[1]; f = [int(x) for x in A[2].split(',')]; f = list(range(f[0], f[1] + 1, f[2])) if len(f) == 3 and f[2] < f[1] else f; az = float(A[3]) if len(A) > 3 else 60; el = float(A[4]) if len(A) > 4 else 8; lod = int(A[5]) if len(A) > 5 else 0; W, at = 3.2, (0, -.15, .95); room, c = light(3.2); T = []; px = 300
        for i in f: play(O, clip, i, lod); aim(room, c, at, az, el, W); tmp = OUT + '/t%d.png' % os.getpid(); shoot(tmp, px, px, 6); im = Image.open(tmp).convert('RGB'); T.append(im)
        n = min(6, len(T)); im = Image.new('RGB', (n * px, -(-len(T) // n) * px)); [im.paste(t, (i % n * px, i // n * px)) for i, t in enumerate(T)]; p = OUT + '/sheet-%s-%d.png' % (clip, az); im.save(p); os.remove(tmp); print('RESULT', p, f)
    else:
        px = next((int(a) for a in A if a.isdigit()), 1400); names = [a for a in A[1:] if not a.isdigit()] or list(VIEWS); room = None
        for n in names:
            clip, f, az, el, at, W, asp = VIEWS[n]; play(O, clip, f)
            for o in [o for o in bpy.data.objects if o.name.split('.')[0] in ('room', 'L', 'floor', 'cam')]: bpy.data.objects.remove(o)
            room, c = light(W); aim(room, c, at, az, el, W); t = time.time(); shoot(OUT + '/close-%s.png' % n, px, int(px / asp), int(os.getenv('SPP', '48'))); print('RESULT', n, round(time.time() - t), 's', flush=True)
