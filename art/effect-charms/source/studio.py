"""Large pictures of each piece on a plain background: python studio.py <view ...> [px] -> ../work/<view>.png. SPP=16 for a quick look."""
import os, sys
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py').read())
# view: [(rig or mesh, clip, frame, place, turn, size)], azimuth, height, target, width of the view, shape of the picture
VIEWS = {
    'wet-socks': ([('Charm_WetSocks', 'WetSocks_Drip', 33, (0, 0, 0), 0, 1)], 18, 4, (.015, 0, -.155), .42, 1),
    'grudge': ([('Charm_Grudge', 'Grudge_Flap', 60, (0, 0, 0), 0, 1), ('Charm_Grudge', 'Grudge_Flap', 1, (-.34, .02, 0), 10, 1)], 6, 4, (-.155, 0, -.09), .66, 1.25),
    'show-off': ([('Charm_ShowOff', 'ShowOff_Swing', 1, (0, 0, 0), 0, 1)], 14, 2, (0, 0, -.14), .40, 1),
    'snacks': ([('Charm_Snacks', 'Snacks_Swing', 1, (0, 0, 0), 0, 1)], 16, 16, (0, 0, -.125), .38, 1),
    'cactus-hug': ([('Charm_CactusHug', 'CactusHug_Wave', 1, (0, 0, 0), 0, 1), ('Charm_CactusHug', 'CactusHug_Hug', 20, (.36, 0, 0), 0, 1)], 8, 7, (.18, 0, -.145), .74, 1.45),
    'aerial': ([('Aerial', 'Aerial_Idle', 1, (0, 0, 0), 180, 1)], 0, 4, (0, 0, .82), 2.0, .62),
    'hot-dog': ([('Pickup_HotDog', 'HotDog_Bob', 1, (0, 0, 0), 0, 1)], 20, 14, (0, 0, .42), 1.25, 1.2),
    'grudge-side': ([('Charm_Grudge', 'Grudge_Flap', 60, (0, 0, 0), 0, 1), ('Charm_Grudge', 'Grudge_Flap', 28, (0, .34, 0), 0, 1)], 80, 4, (0, .17, -.12), .7, 1.4),
    'scores-back': ([('Score_6_5', 'Score_Pop', 25, (0, 0, 0), 0, 1), ('Score_7', 'Score_Pop', 25, (1.15, 0, 0), 0, 1)], 180, 3, (.57, 0, .53), 2.4, 1.6),
    'scores': ([('Score_6_5', 'Score_Pop', 25, (0, 0, 0), 0, 1), ('Score_7', 'Score_Pop', 25, (1.15, 0, 0), 0, 1)], 10, 3, (.57, 0, .53), 2.4, 1.6),
}
CHARMS = ('Charm_CactusHug', 'Charm_Snacks', 'Charm_ShowOff', 'Charm_Grudge', 'Charm_WetSocks')
CLIP = {'Charm_WetSocks': ('WetSocks_Drip', 33), 'Charm_Grudge': ('Grudge_Flap', 60), 'Charm_ShowOff': ('ShowOff_Swing', 8), 'Charm_Snacks': ('Snacks_Swing', 20), 'Charm_CactusHug': ('CactusHug_Wave', 12), 'Charm_CactusHug 2': ('CactusHug_Hug', 20)}
FILE = os.path.dirname(HERE) + '/effect-charms.blend'; PIECES = {}
def pieces():
    if not PIECES:
        with bpy.data.libraries.load(FILE) as (a, b): b.objects = a.objects
        for o in b.objects: bpy.context.scene.collection.objects.link(o); o.hide_render = True; PIECES[o.name] = o
        bpy.context.view_layer.update()
    return PIECES
def frozen(name, clip_, frame_, M=I4):
    """One piece in one moment, as a plain mesh, where M puts it."""
    O = pieces(); o = O[name]; r = o.find_armature() if o.modifiers else None
    if r:
        for t in r.animation_data.nla_tracks: t.mute = t.name != clip_
        for q in r.pose.bones: q.matrix_basis = I4.copy()
    bpy.context.scene.frame_set(int(frame_)); bpy.context.view_layer.update(); base = (r or o).matrix_world.inverted(); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); m.transform(M @ base @ o.matrix_world); q = bpy.data.objects.new('shown', m); bpy.context.scene.collection.objects.link(q); return q
def dressed(M, charms=CHARMS, sizes=(1.3,) * 6, clip_=('Aerial_Idle', 1), extra=0, lod=''):
    """The aerial with charms on its hooks, the lowest first. Charms hang straight down and face backwards, to the player."""
    O = pieces(); out = [frozen('Aerial' + lod, *clip_, M)]; r = O['Aerial_Rig']; base = r.matrix_world.inverted(); H = [(base @ O['Hook_%d' % (i + 1)].matrix_world).translation.copy() for i in range(6)]
    for i, (n, k) in enumerate(zip(charms, sizes)): c, f = CLIP.get(n, ('', 1)); out.append(frozen(n.split()[0] + lod, c, f + extra, M @ T(H[i], (0, 0, 180), k)))
    return out
def studio():
    s = bpy.context.scene; g = bpy.data.meshes.new('floor'); n = 24; R_ = 60.; prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32; return o
def soft(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
def shoot(name, az, el, target, width, aspect, floor=None, px=PX, lens=85):
    s = bpy.context.scene; target = V(target); a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.lens = lens; c.clip_start = .01; c.clip_end = 900; o.location = target + v * width * lens / 36; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    if floor is not None: floor.rotation_euler = (0, 0, a); floor.location.z = target.z + (floor.get('z') if floor.get('z') is not None else -width / aspect * .56)
    size = max(width, width / aspect); soft(target, size, az - 38, 48, 26, (1, .95, .87), 1.0); soft(target, size, az + 60, 24, 9, (.78, .9, 1), 1.4); soft(target, size, az + 170, 50, 18, (.9, .97, 1), .8)
    s.render.resolution_x = px; s.render.resolution_y = int(px / aspect); s.render.resolution_percentage = 100; s.render.filepath = os.path.dirname(HERE) + '/work/%s.png' % name; bpy.ops.render.render(write_still=True)


if __name__ == '__main__' and 'STUDIO' not in globals():
    os.makedirs(os.path.dirname(HERE) + '/work', exist_ok=True)
    for name in WANT or [*VIEWS, 'charms', 'enemy']:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.world = bpy.data.worlds.new('w'); PIECES.clear(); bpy.context.scene.render.fps = 30; f = studio()
        if name == 'charms': dressed(I4, CHARMS + ('Charm_CactusHug 2',), (1, 1, 1, 1, 1, 1)); f['z'] = -.87; shoot(name, 180, 3, (0, .06, .87), 1.95, .62, f)
        elif name == 'levels':
            for i, k in enumerate((.8, 1, 1.3)): dressed(T((1.15 * (1 - i), 0, 0)), CHARMS + ('Charm_WetSocks',), (k,) * 6)
            f['z'] = -.9; shoot(name, 180, 3, (0, .06, .86), 3.7, 1.7, f)
        elif name in ('enemy', 'feet', 'heels'): exec(open(HERE + '/enemy.py').read())
        else:
            L, az, el, target, width, aspect = VIEWS[name]
            for n, c, fr, p, rz, k in L: frozen(n, c, fr, T(p, (0, 0, rz), k))
            if name in ('hot-dog', 'scores', 'aerial'): f['z'] = -V(target).z
            shoot(name, az, el, target, width, aspect, f)
