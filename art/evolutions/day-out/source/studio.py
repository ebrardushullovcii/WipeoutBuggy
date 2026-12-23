"""Large pictures on a plain background: python studio.py [name ...] [px]   -> work/studio-<name>.png    SPP sets the samples

VIEWS has a function per picture that says what is in it. Also used by spare-sheets/source/studio.py.
"""
import os
if 'HOME' not in globals():
    exec(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read())
WANT = [a for a in ARGS if not a.isdigit()]
PX = next((int(a) for a in ARGS if a.isdigit()), 1600)
OUT_ = []


def bring(path, keep=lambda n: True):
    """the objects of a finished file, without the lighter versions and lamps"""
    with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if keep(n) and n not in ('Key', 'Rim', 'Fill')]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    return {o.name: o for o in b.objects}


def show_mesh(o, M, clip_=None, f=1, root=None):
    """one posed mesh in the picture, placed relative to root"""
    play(clip_ or '')
    S = bpy.context.scene
    S.frame_set(f + 1)
    S.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    m = bpy.data.meshes.new_from_object(e, depsgraph=dg)
    m.transform(M @ (root.matrix_world.inverted() if root else I4) @ e.matrix_world)
    OUT_.append(m)
    return m


def lamp(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el)
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    l = bpy.data.lights.new('L', 'AREA')
    l.shape, l.size, l.energy, l.color = 'DISK', size * width, energy * size * size, colour
    o = bpy.data.objects.new('L', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = target + v * size * 2.2
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def picture(name, az, el, target, view, aspect, low=None):
    """view is the width in metres"""
    O, s = bpy.data.objects, bpy.context.scene
    for o in list(O): O.remove(o)
    for m in OUT_: s.collection.objects.link(O.new(m.name, m))
    target = V(target)
    a, e = radians(az), radians(el)
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    if low is None: low = min(p.co.z for m in OUT_ for p in m.vertices)
    k = max(1, view / 1.5)
    prof = [(-6 * k, 0)] + [(k * (1.6 + 1.2 * sin(t)), k * (1.2 - 1.2 * cos(t))) for t in (pi / 40 * j for j in range(21))] + [(2.8 * k, 9 * k)]
    g = bpy.data.meshes.new('floor')
    g.from_pydata([(x * k, y, z) for y, z in prof for x in (-14, 14)], [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    floor = O.new('floor', g)
    s.collection.objects.link(floor)
    floor.rotation_euler.z = a
    floor.location.z = low - .002
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (.40, .50, .60, 1)
    p.inputs['Roughness'].default_value = .95
    g.materials.append(m)
    s.render.engine = 'CYCLES'
    gpu()
    s.cycles.samples = int(os.getenv('SPP', '64'))
    s.cycles.use_denoising = s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .04
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    w = s.world.node_tree.nodes['Background']
    w.inputs[0].default_value = (.80, .88, 1, 1)
    w.inputs[1].default_value = .55
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32
    big = max(view, .8) * 1.3
    lamp(target, big, az - 42, 40, 38, (1, .95, .87), 1)
    lamp(target, big, az + 58, 16, 13, (.8, .9, 1), 1.4)
    lamp(target, big, az + 172, 46, 30, (1, 1, 1), .9)
    cam = O.new('c', bpy.data.cameras.new('c'))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.lens, cam.data.clip_start = 85, .01
    cam.location = target + v * view * 85 / 36 * 1.03
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    s.render.filepath = WORK + '/studio-%s.png' % name
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)


def go():
    """makes the pictures asked for"""
    for n in WANT or VIEWS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 24
        OUT_.clear()
        VIEWS[n]()


if NAME == 'DayOut':
    BIGGER = 1.7                        # how large they are in the game

    def day():
        return bring(HOME + '/day-out.blend', lambda n: '_LOD' not in n)

    def baby(O, name, clip_, f, x=0, y=0, turn=0, s=1, lod=''):
        r = O['Day_%s_Rig' % name]
        return show_mesh(O['Day_' + name + lod], Matrix.Translation((x, y, 0)) @ T(r=(0, 0, turn), s=s), clip_, f, r)

    def seat(O, x, y=0, who=None, f=1, back=None):
        """a seat of level 5, with a baby in it or with the new sign"""
        M = Matrix.Translation((x, y, 0))
        for n in ('Seat_Shell', 'Sign_Spring') + ((('Sign_Plate',)) if who else ()): show_mesh(O[n], M, 'Baby_Suck', f, O['BabySeat'])
        if who: show_mesh(O['Baby_' + who], M, 'Baby_Suck', f, O['BabySeat'])
        if back: show_mesh(back['Sign_Back'], M @ O['Sign'].matrix_world, None, 1, back['Seat_Back'])

    def level5():
        return bring(ART + '/last-weapons/roof-tower.blend', lambda n: '_LOD' not in n and not n.startswith(('Spot_', 'CarSpots', 'Shot')))

    def side_by_side():
        L, O = level5(), day()
        seat(L, -2.45, 0, 'Riptide', 1)
        seat(L, -1.98, 0, 'Riptide', 40)
        seat(L, -1.08, .45, back=O)
        seat(L, -.61, .45, back=O)
        baby(O, 'Riptide', 'Day_Fire', 6, .30, .05, 34, BIGGER)
        baby(O, 'Riptide', 'Day_Stand', 45, 1.42, .10, 4, BIGGER)
        baby(O, 'Riptide', 'Day_Walk', 4, 2.52, .05, -40, BIGGER)
        picture('level-5-and-day-out', 0, 9, (.14, 0, 1.08), 6.1, 2.35)

    def nine():
        O = day()
        names = ('Riptide', 'Kicker', 'Gusto', 'BigPhony', 'BrainFreeze', 'Livewire', 'Glare', 'Gurgle', 'Whistler')
        for i, n in enumerate(names):
            back = i % 2
            k, f = (('Day_Stand', 1), ('Day_Stand', 45), ('Day_Walk', 4), ('Day_Up', 6), ('Day_Stand', 30), ('Day_Walk', 10), ('Day_Stand', 45), ('Day_Up', 14), ('Day_Walk', 4))[i]
            baby(O, n, k, f, (i - 4) * .60, .42 * back, (-10, 12, 24, 0, -8, -26, 8, -6, -24)[i])
        picture('all-nine', 0, 11, (0, .1, .62), 5.7, 2.7)

    def steps():
        O = day()
        for i, (k, f, a) in enumerate((('Day_Climb', 7, 150), ('Day_Hop', 11, 24), ('Day_Hop', 33, 24), ('Day_Stand', 45, -14), ('Day_Fire', 6, 46), ('Day_Walk', 4, 64), ('Day_Up', 6, 150))):
            baby(O, 'Kicker', k, f, (i - 3) * .92, 0, a)
        picture('one-day-out', 0, 8, (0, 0, .62), 6.5, 3.6, 0)

    def one(name, who, clip_, f, az, el, target, view, aspect=1):
        def r():
            baby(day(), who, clip_, f)
            picture(name, az, el, target, view, aspect)
        return r

    def back_soon_():
        L, O = level5(), day()
        seat(L, 0, back=O)
        picture('back-after-lunch', -22, 10, (.02, 0, .52), 1.15, 1)

    def levels():
        O = bring(HOME + '/day-out.blend')
        for i, l in enumerate(('', '_LOD1', '_LOD2')):
            baby(O, 'Riptide', 'Day_Stand', 1, (i - 1) * .85, 0, -20, 1, l)
        picture('levels', 0, 8, (0, 0, .62), 2.7, 1.9)

    VIEWS = {'level-5-and-day-out': side_by_side, 'all-nine': nine, 'one-day-out': steps, 'back-after-lunch': back_soon_, 'levels': levels,
             'riptide': one('riptide', 'Riptide', 'Day_Stand', 1, -24, 8, (0, 0, .64), 1.42),
             'gurgle-fires': one('gurgle-fires', 'Gurgle', 'Day_Fire', 6, -48, 8, (0, -.08, .64), 1.45),
             'glare-walks': one('glare-walks', 'Glare', 'Day_Walk', 4, -52, 8, (0, 0, .64), 1.42),
             'whistler': one('whistler', 'Whistler', 'Day_Stand', 1, -24, 8, (0, 0, .64), 1.42),
             'duck': one('duck', 'Kicker', 'Day_Stand', 45, 146, 10, (0, .05, .62), 1.45),
             'face-and-bottle': one('face-and-bottle', 'Riptide', 'Day_Stand', 1, -18, 8, (0, -.08, .60), .62),
             'booties': one('booties', 'BrainFreeze', 'Day_Stand', 1, -26, 12, (0, -.03, .13), .50)}
    go()
