"""The bumper car's ghost, for the weapon that sends ghost cars after enemies: a bed sheet over a car that isn't there, held up by the pole like a tent.
Sheet, skeleton, clips, eyes and washing tag come from the scripts in art/more-ghost-cars and art/last-weapons, which are only read.
ghost.py drape           drops the sheet on the car       -> work/drape_bumper.blend
ghost.py build           ../bumper-car-ghost.blend, and work/export/bumper-car-ghost.glb with its two lighter versions
ghost.py check           opens the finished files again and compares them with the other ghosts, and drives the real wheels under the sheet
ghost.py look az:el:clip:frame ...    pictures -> work/ghost_<n>.png"""
import os, sys
MINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MORE = os.path.join(os.path.dirname(MINE), 'more-ghost-cars', 'source'); sys.path[:] = [p for p in sys.path if os.path.abspath(p or '.') != MINE + '/source']; ASK = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
__file__ = MORE + '/start.py'; text = open(__file__, encoding='utf8').read(); assert "WORK = HOME + '/work'" in text; exec(compile(text.replace("WORK = HOME + '/work'", "WORK = %r" % (MINE + '/work')), 'start.py', 'exec')); ARGS = ['bumper']
exec(compile(open(LAST + '/source/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
CARS = {'bumper': dict(file='bumper-car/' + ('bumper-car.blend' if os.path.exists(MINE + '/bumper-car.blend') else 'work/draft.blend'), coll='BUMPER CAR', skip=('Rack_', 'Bell'), limit=400, grow=.02, hem=.50, kx=.70, ky=.72, mesh=.075, fat=2)}
HOME = MINE; NAME = 'bumper-car-ghost'


def tent(c, b):
    """Somebody took it for a tent: a ring where the pole comes through, a pennant, and four ropes with pegs that never held anything."""
    top = max((v for v in (c.tree.ray_cast(V((.60 + dx, 1.04 + dy, 9)), -Z)[0] for dx in (-.06, 0, .06) for dy in (-.10, 0, .10)) if v), key=lambda p: p.z); p = V((top.x, top.y, top.z)); print('RESULT top of the tent', tuple(round(q, 2) for q in p))
    b.lathe([(.105, -.05), (.125, -.02), (.115, .012), (.075, .022), (.060, .010)], 'navy', 18, T(p)); b.tube([p, p + V((0, 0, .42))], .018, 'cream', 8, ends=True); b.ball(p + V((0, 0, .44)), (.042, .042, .042), 'yellow', 12, 7)
    v0, f0 = len(b.v), len(b.f); n = 8; G = []          # a pennant that already flies backwards
    for i in range(n + 1): t = i / n; y = .02 + .62 * t; h = .15 * (1 - t) + .006; x = .055 * sin(t * 5.5) * t; G.append([b.vt(p + V((x, y, .30 + h - .03 * t))), b.vt(p + V((x, y, .30 - h - .03 * t)))])
    for i in range(n):
        col = 'red' if i % 2 == 0 else 'cream'; b.fc([G[i][0], G[i][1], G[i + 1][1], G[i + 1][0]], col, [(.5, .5)] * 4); b.fc([G[i][0], G[i + 1][0], G[i + 1][1], G[i][1]], col, [(.5, .5)] * 4)
    for s in (-1, 1):
        for y in (-1.25, 1.35):          # ropes from a ring in the hem, each with its peg
            at = c.place(V((s * 9, y, .86)), (-s, 0, 0), .12, up=Z); q = at[0] + at[3] * .03; b.lathe([(.050, -.012), (.062, 0), (.050, .014), (.030, .010)], 'steel', 14, frame(at[1], at[2], at[3], q)); w = V((at[3].x, at[3].y, 0)).normalized(); e = q + w * .42 + V((0, 0, -.50)); b.tube([q, q + w * .26 + V((0, 0, -.16)), e], .013, 'orange', 6, sm=3, ends=True)
            b.tube([e + V((-s * .03, 0, .07)), e + V((s * .05, .02, -.15))], [.026, .007], 'wood', 7, ends=True); b.tube([e + V((-s * .03, 0, .045)), e + V((-s * .085, 0, .055))], .013, 'wood', 6, ends=True)


def words():
    global __file__
    __file__ = MORE + '/ghosts.py'; g = globals(); exec(compile(open(__file__, encoding='utf8').read(), 'ghosts.py', 'exec'), g)
    g['GC3'].clear(); g['GC3']['bumper'] = dict(eye=(.47, .98, .26, .33), hem=.46, tag=(-.10, 1.18, .80), puff=.45); g['NAMES'].clear(); g['NAMES']['bumper'] = 'BumperCar'; g['OWN'].clear(); g['OWN']['bumper'] = ('GhostTent_', tent)


if ASK[0] == 'drape':
    script = open(MORE + '/drape.py', encoding='utf8').read(); a = script.index("script = open("); HERE_ = HERE; script = script[a:].replace("exec(compile(open(HERE+'/cars.py',encoding='utf8').read(),'cars.py','exec'));", ''); exec(compile(script, 'drape.py', 'exec'))
if ASK[0] in ('build', 'look'):
    if ASK[0] == 'look':
        bpy.ops.wm.open_mainfile(filepath=HOME + '/%s.blend' % NAME); s = bpy.context.scene
        with bpy.data.libraries.load(HOME + '/' + CARS['bumper']['file'].split('/', 1)[1]) as (a, b): b.objects = [n for n in a.objects if n.startswith('Wheel') and 'LOD' not in n]
        for o in b.objects: M = o.matrix_basis.copy(); o.parent = None; s.collection.objects.link(o); o.matrix_basis = M
        gpu(); s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 640, 480; s.render.resolution_percentage = 100
        for i, q in enumerate(ASK[1:]):
            az, el, clip_, f = q.split(':'); play('Ghost_' + clip_); s.frame_set(int(f)); bpy.context.view_layer.update(); a, e = radians(float(az)), radians(float(el)); d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); c.lens = 50; o.location = V((0, 0, 1.45)) + d * 9.2; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; s.render.filepath = WORK + '/ghost_%d.png' % i; bpy.ops.render.render(write_still=True)
    else:
        words(); t = open(MORE + '/package.py', encoding='utf8').read(); i = t.index("NAME = 'more-ghost-cars'"); t = t[i:].replace("NAME = 'more-ghost-cars'; ", ''); exec(compile(open(LAST + '/source/lighter.py', encoding='utf8').read(), 'lighter.py', 'exec')); os.makedirs(WORK + '/export', exist_ok=True)
        for a, b in (("('GhostPaws', 'GhostStains', 'GhostPrice')", "('GhostTent',)"), ("HOME + '/%s%s.glb'", "WORK + '/export/%s%s.glb'"), ("//../last-weapons/", "//../last-weapons/"), ("build();", "build(('bumper',));")): assert a in t, a; t = t.replace(a, b)
        INSPECT = {}; words_ = INSPECT; exec(compile(t.replace('INSPECT.items()', '{}.items()'), 'package.py', 'exec'))
if ASK[0] == 'check':       # the test of the other ghosts, on this one
    t = open(MORE + '/verify.py', encoding='utf8').read(); t = t[t.index('from mathutils.bvhtree'):]
    for a, b in (("{'TowTruck': ('tow', 28, .20), 'IceCreamTruck': ('icecream', 32, .20), 'ShoppingCart': ('cart', 25, .12)}", "{'BumperCar': ('bumper', 24, .09)}"), ("HOME + '/more-ghost-cars'", "HOME + '/%s'" % NAME), ('len(meshes) == 36', 'len(meshes) == 12'), ('0, 0, .5)', '0, .09, .95)'), ('wheels 0.5 m too far out', 'wheels 0.95 m too far out'),          # these wheels are small and far inside
                 ("filepath=FILE + file + '.glb'", "filepath=WORK + '/export/%s' % NAME + file + '.glb'")): assert a in t, a; t = t.replace(a, b)
    exec(compile(t, 'verify.py', 'exec'))
