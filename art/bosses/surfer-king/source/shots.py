"""Stills. blender -b -P shots.py -- king|wave|crowd|driver|plug|lineup|damage|wipeout|float|board|face [percent] [samples]
100 percent goes to renders, everything smaller to work. DEV=GPU uses the graphics card.
Borrows the beach stage, buggy and water effects from ../../source and the mixed crowd from ../../../surfers/crowd, and never changes them."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from base import *; sys.path.remove(HERE)
a_ = sys.argv[sys.argv.index('--') + 1:]; SHOT = a_[0]; PCT_ = int(a_[1]) if len(a_) > 1 else 40; SPP_ = int(a_[2]) if len(a_) > 2 else 12; KING = ROOT; MINE = device
st_mod = module('crowdstage', os.path.join(ART, 'surfers', 'crowd', 'source', 'stage.py')); BEACH = SHOT in ('lineup', 'damage', 'wipeout', 'float', 'board')
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [SHOT if SHOT in ('damage', 'wipeout') else 'lineup', str(PCT_), str(SPP_), os.path.join(KING, 'renders' if PCT_ >= 100 else 'work')]
t = open(os.path.join(BOSS, 'shots.py'), encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")]
t = t.replace("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n", '', 1).replace('import anim\n', 'import anim\ngpu = MINE\n', 1)
exec(compile(t, 'boss shots', 'exec')); NAME = SHOT


def king(clip, frame, step, loc, ang, **k):
    """Frozen at a frame counted from 1."""
    obs = source('bosses/surfer-king/surfer-king.blend', 'king'); my.use(next(o for o in obs if o.type == 'ARMATURE'), clip, frame); e = empty(loc, ang, **k); put(snap([o for o in obs if o.type == 'MESH' and str(step) in o.name.split('_')[1]]), e); return e
def big_wave(clip, frame, loc, ang, **k):
    obs = source('bosses/surfer-king/kings-wave.blend', 'wave'); my.use(next(o for o in obs if o.type == 'ARMATURE'), clip, frame); e = empty(loc, ang, **k); put(snap([o for o in obs if o.type == 'MESH']), e); return e


def dam():
    """A plain stage for the last fight: dry river bed, rock on both sides and the biggest dam behind him."""
    for o in list(S.objects):
        if o.name not in act.objects and o.name not in D.collections['HERO BUGGY'].all_objects: o.hide_render = True
    for o in list(S.objects):
        if o.type == 'LIGHT': D.objects.remove(o)
    st_mod.plain(); S.view_settings.exposure = -.15; wall = mat('dam', 'cdbfa6', .85); band = mat('dam band', 'a8987f', .9); dark = mat('dam dark', '4b4238', .9); rock = [mat('rock%d' % i, c, .9) for i, c in enumerate(('b5764a', '9c5f3c', 'c98a58'))]; m = Mesh(); R, H, C0 = 190, 40, V((0, 58 - 190, 0)); r = random.Random(4); P = lambda x, z, out=0: C0 + V((sin(x / R) * (R - out), cos(x / R) * (R - out), z))
    def slab(x0, x1, z0, z1, out, mt, back=0):
        o = len(m.v); m.v += [P(x, z, q) for q in (back, out) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        for f in ((4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (3, 7, 6, 2), (1, 2, 6, 5), (0, 4, 7, 3)): m.face([o + i for i in f], mt)
    for i in range(-24, 24): slab(i * 4, i * 4 + 4, 0, H, 0, wall, -6)
    for z in range(5, H, 5): [slab(i * 4, i * 4 + 4, z, z + .22, .1, band) for i in range(-24, 24)]
    for i in range(-7, 8): slab(i * 13 - 1.3, i * 13 + 1.3, 0, H - 3, 3.2, wall)
    for i in range(-24, 24): slab(i * 4, i * 4 + 4, H, H + 1.4, 1.6, band, -6)
    for i in (-2, 2):      # open gates, water shoots out
        x = i * 13 + 6.5 * (1 if i > 0 else -1); slab(x - 3, x + 3, 22, 29, .1, dark)
        for j in range(9): u = x - 2.5 + j * .62; q0 = P(u, 23.5, 0); m.tube([q0 + V((0, -1 - 7 * e, -23.5 * e * e)) for e in np.linspace(0, 1, 9)], [.55 + .35 * e for e in np.linspace(0, 1, 9)], W[j % 6], 7)
        for j in range(34): m.ball(P(x + r.uniform(-6, 6), r.uniform(0, 2.4), 8 + r.uniform(-3, 4)), r.uniform(.6, 1.7), FOAM, 9, 6)
    for s in (-1, 1):
        for i in range(46): d_ = r.uniform(0, 1); m.ball((s * (50 + 26 * d_ + r.uniform(-5, 5)), 52 - i * 2.3 + r.uniform(-5, 5), r.uniform(-3, 5) + 20 * d_), (r.uniform(7, 14), r.uniform(7, 13), r.uniform(6, 15)), rock[r.randrange(3)], 7, 5)
    o = show(m, 'dam'); return o


def crowd(spots, face=0, clip='Run'):
    """spots: (x, y). They all run towards the camera side."""
    arm, O = st_mod.load(); L = list(st_mod.LOOKS); r = random.Random(3); K_ = {}; c = V(CAM[0]); F_ = [1, 4, 7, 10, 13, 16]
    for i, (x, y) in enumerate(spots):
        d = (V((x, y, 1)) - c).length; k = (L[(i * 5 + r.randrange(2)) % 6], 1 if d < 30 else 2 if d < 60 else 3, r.choice(F_))
        if k not in K_: K_[k] = st_mod.skinned(arm, O[k[0], k[1]], clip, k[2])
        st_mod.put(K_[k], (x, y, 0), face + r.uniform(-.2, .2), 0, act)
    for o in list(O.values()) + [arm]: o.hide_render = True
def around(n, x, y0, y1, clear, gap=1.15, seed=8):
    """n places around the king, none closer than gap and none inside an area of clear."""
    r = random.Random(seed); out = []; t_ = 0
    while len(out) < n and t_ < 60000:
        t_ += 1; p = (r.uniform(-x, x), r.uniform(y0, y1))
        if any(((p[0] - cx) / rx) ** 2 + ((p[1] - cy) / ry) ** 2 < 1 for cx, cy, rx, ry in clear) or any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < gap ** 2 for q in out): continue
        out.append(p)
    print('CROWD', len(out)); return out


CAM = {'king': ((-10.5, -32.5, 3.0), (.6, 0, 7.9), 24.5), 'wave': ((-24, -42, 7.5), (0, -8, 5.4), 29), 'crowd': ((-13, -78, 34), (0, 2, 4), 33), 'driver': ((3.5, -47, 2.3), (0, 0, 7.4), 24), 'plug': ((9.5, 33, 5.6), (.4, 0, 6.6), 27), 'face': ((-2.6, -15.4, 15.4), (.1, 0, 13.9), 50)}.get(SHOT)
if SHOT in ('king', 'wave', 'crowd', 'driver', 'plug', 'face'): dam(); D.collections['HERO BUGGY'].hide_render = True
if SHOT == 'king':
    king('Ride', 5, 0, (0, 0, 0), radians(-6)); crowd(around(130, 30, -21, 26, [(0, 0, 11, 11), (-7.5, -24, 5.5, 11)])); buggy((-5.6, -20.5, 0), radians(158)); shoot(*CAM, None, (1600, 1000))
if SHOT == 'wave':
    king('Big_Wave', 64, 0, (0, 4, 0), radians(-4)); big_wave('Roll', 5, (-1.5, -15, 0), radians(-6)); crowd(around(90, 34, -14, 34, [(0, 2, 13, 14), (-2, -14, 13, 9), (-18, -30, 9, 16)])); buggy((-11.5, -27.5, 0), radians(40)); shoot(*CAM, None, (1600, 1000))
if SHOT == 'crowd':
    king('Ride', 20, 0, (0, 0, 0), 0); crowd(around(300, 34, -34, 34, [(0, 0, 10.6, 10.6)])); shoot(*CAM, None, (1600, 1000))
if SHOT == 'driver':
    king('Attack', 18, 1, (0, 0, 0), radians(-3)); crowd(around(150, 26, -36, 20, [(0, 0, 11, 11), (3, -44, 4, 16)])); shoot(*CAM, None, (1600, 900))
if SHOT == 'plug':
    king('Ride', 12, 1, (0, 0, 0), 0); crowd(around(120, 40, -60, 10, [(0, 0, 11, 11)])); buggy((4.0, 16.5, 0), radians(-8)); shoot(*CAM, None, (1600, 1000))
if SHOT == 'face': king('Ride', 5, 0, (0, 0, 0), 0); shoot(*CAM, None, (1200, 1000))
if SHOT == 'float':
    king('Float', 8, 3, (0, 0, .1), radians(-14)); puddle((0, 0, -.02), 60, 44, seed=5); froth((0, .2, 0), (3.4, 3.2), 34, .3); shoot((-3, -15.5, 4.2), (0, 0, 2.6), 34, -.2)
if SHOT == 'board':
    with D.libraries.load(KING + '/kings-board.blend') as (x, y): y.objects = x.objects
    for o in y.objects: act.objects.link(o); o.location = (0, 0, 1.1)
    e = buggy((0, .3, 1.1), 0); T = Matrix.Translation((0, 0, .4)) @ Matrix.Rotation(radians(28), 4, 'Z'); bpy.context.view_layer.update()
    for o in list(y.objects) + [e]: o.matrix_world = T @ o.matrix_world
    shoot((-7.5, -14, 5.4), (0, 0, 1.9), 38, -.2)
if SHOT == 'lineup':
    king('Ride', 10, 0, (-1.5, 3.5, 0), radians(-3)); boss('giant', 'Walk', 4, 0, (15.4, 2, 0), radians(-14)); boss('van', 'Drive', 3, 0, (-19.4, 2.5, 0), radians(24)); buggy((-9.5, -8.4, 0), radians(20)); surfer((-4.6, -9.6, 0), radians(6), False, 1); surfer((6.8, -8.6, 0), radians(-8), True, 1); cannon((26.5, 5, 0), radians(-25), 6)
    shoot((1.6, -56, 7.2), (1.6, 0, 8.4), 40, -.2, (1700, 900))
if SHOT == 'damage':
    D.collections['HERO BUGGY'].hide_render = True
    for i, (c, f) in enumerate((('Ride', 5), ('Ride', 30), ('Ride', 14), ('Wipeout', 206))): king(c, f, i, ((-32.5, -12.4, 7.8, 28.6)[i], (0, 0, 0, -4)[i], 0), radians((8, 2, -3, -10)[i]))
    shoot((-2, -92, 12), (-2, 0, 8.6), 40, -.2, (1800, 580))
if SHOT == 'wipeout':
    king('Wipeout', 195, 3, (0, 0, 0), radians(-8)); r = random.Random(2)
    for i in range(9): e = radians(-62 + 124 * i / 8); surfer((sin(e) * 11.5, .5 + cos(e) * 7.0, 0), -e * .75, False, (1, 5, 10, 15)[i % 4])
    buggy((-10.4, -2.6, 0), radians(128)); shoot((-2.2, -25, 4.8), (-1.7, 0, 4.0), 35, -.2)
