"""The three snowmen that march down the road and hug people. One skeleton of 14 bones, four clips, three looks.

python snowman.py                         -> ../snowman.blend and ../snowman.glb
python snowman.py look out.png March 1,8,16,24 [azimuth] [look number or all]     small check pictures

Every piece belongs to one bone only, so there is nothing to bend. Feet at the origin, front to -Y."""
from kit import *

HOME = os.path.dirname(HERE); LOOKS = ('Topper', 'Sparky', 'Bobble'); SIZE = .88
UP, FO = .80, .78                                         # upper and lower arm
REST = dict(root=O, puddle=O, hips=V((0, 0, .52)), chest=V((0, 0, 1.78)), head=V((0, 0, 2.72)), hat=V((0, .04, 3.52)), nose=V((0, -.58, 3.08)), spark=V((0, 0, 1.9)), **{'foot.L': V((.44, .05, .52)), 'foot.R': V((-.44, .05, .52)), 'arm.L': V((.62, -.05, 2.34)), 'arm.R': V((-.62, -.05, 2.34)), 'fore.L': V((.62 + UP, -.05, 2.34)), 'fore.R': V((-.62 - UP, -.05, 2.34))})
PARENT = {b: None if b == 'root' else 'root' for b in REST}                          # all hang on the root, because snow that is squeezed must not squeeze what sits on it
side = lambda b: 1 if b.endswith('.L') else -1
def home(b): return Matrix.Translation(REST[b]) @ (Matrix.Rotation(-side(b) * pi / 2, 4, 'Y') if b[:3] in ('arm', 'for') else Matrix())           # where the bone's own axes are. Arms hang along their -Z


def draw(look):
    """{bone: (first vertex, last vertex)}. Each piece is drawn round its own pivot"""
    start(); span = {}; r_ = random.Random(look + 3); snow_ = lambda i, j: snow if (i + j) % 7 else white
    def bone(b, m=None): k = span.get('_', 0); moved(k, home(b) if m is None else m); span[b] = (k, len(G.vs)); span['_'] = len(G.vs)
    n = 34; wob = lambda a: 1 + .13 * sin(3 * a + 1) + .07 * sin(5 * a); join([[V((cos(tau * j / n) * 1.45, sin(tau * j / n) * 1.25, 0)) * wob(tau * j / n) * f + Z * z for j in range(n)] for f, z in ((1, .0), (.97, .05), (.8, .06))], water, n, True, True); [ball(V((.9 * cos(a), .7 * sin(a), .06)), (.26, .22, .12), snow, 9, 5) for a in (.4, 2.0, 3.3, 5.0)]; bone('puddle')
    for b in ('foot.L', 'foot.R'):                        # boots with thick soles, like the famous one's
        ball(V((0, .02, -.10)), (.27, .30, .34), rub, 14, 8); ball(V((0, -.24, -.24)), (.30, .42, .24), rub, 16, 8); box(V((0, -.16, -.45)), (.62, .98, .14), leather, .03, radius=.26); ring(V((0, .03, .10)), Z, .25, .07, leather, 16, 6)
        for k in range(3): pipe([V((-.13, -.27 - .10 * k, .02 - .035 * k)), V((.13, -.30 - .10 * k, .0 - .035 * k))], .025, ivory, 5)
        bone(b)
    c = Z * .75; ball(c, (.98, .95, .90), snow, 26, 14); f = lambda x, z: V((x, -.955 * sqrt(max(0, 1 - (x / .98) ** 2 - ((z - .75) / .90) ** 2)), z)); pts = [f(.36 - .05 * k, .36 + .13 * k) for k in range(7)]; thread(pts, [p - c for p in pts], .026, .19, .11)
    for z in (.62, .94): ball(f(-.12, z), .085, rub, 10, 6)
    bone('hips')
    c = Z * .50; ball(c, (.75, .72, .68), white, 26, 14)
    for z, col in ((.96, (red, violet, tang)[look]), (.82, (ivory, yellow, ivory)[look])): level(z, .56 if z > .9 else .60, .16, col, .06, 24)
    p = V((-.30, -.53, .86)); beam(p, p + V((-.10, -.24, -.70)), (.27, .10), (red, violet, tang)[look], .03); beam(p + V((-.06, -.16, -.50)), p + V((-.09, -.21, -.62)), (.28, .11), (ivory, yellow, ivory)[look], .02); ball(p, .16, (berry, plum, red)[look], 10, 6)
    for s in (-1, 1): d = V((s, 0, .08)); q = V((s * .50, .0, .98)); rod(q, q + d * .34, .085, steel, 10); disk(q + d * .36, d, .17, .09, steel, 6, .015); ball(q + d * .43, .06, arc, 8, 5)
    bone('chest')
    c = Z * .40; ball(c, (.66, .63, .60), white, 26, 15); g = lambda x, z: V((x, -.64 * sqrt(max(0, 1 - (x / .66) ** 2 - ((z - .40) / .60) ** 2)), z))
    for x, z, r, iris in ((-.23, .53, .155, cobalt), (.23, .56, .20, violet)):                  # one eye asleep, one wide open, like dad
        q = g(x, z); d = (q - c).normalized(); u = Z.cross(d).normalized(); w = d.cross(u); ball(q, (r * 1.13, r * 1.13, .05), navy, 20, 7, (u, w, d)); ball(q + d * .02, (r, r, r * .55), ivory, 20, 10, (u, w, d)); a = r * (.62 if x < 0 else .52); e = q + d * (.02 + r * .45); ball(e, (a, a, .05), iris, 16, 7, (u, w, d)); ball(e + d * .025, (a * .66, a * .66, .04), rub, 14, 7, (u, w, d)); ball(e + d * .055 + u * a * .3 + w * a * .32, a * .2, white, 8, 5)
        if x < 0: rows = [[q + d * .03 + (u * cos(t) + d * .62 * sin(t)) * cos(b_) * r * 1.10 + w * sin(b_) * r * 1.10 for t in [pi * i / 14 for i in range(15)]] for b_ in [radians(8 + 82 * j / 6) for j in range(7)]]; join([q_[::-1] for q_ in rows], sky, 15, True, False, wrap=False); pipe(rows[0], .022, navy, 6)
    arcs = [(-.33, .17), (-.24, .085), (-.12, .03), (.02, .015), (.16, .045), (.28, .11), (.37, .21)]
    pts = [g(x, z + .02) for x, z in arcs]; pipe([p + (p - c).normalized() * .005 for p in pts], [.018, .034, .042, .044, .042, .034, .018], rub, 8); ball(pts[0], .045, cheek, 9, 5); ball(pts[-1], .045, cheek, 9, 5)
    q = g(.09, .035); box(q + V((0, -.02, -.055)), (.095, .05, .11), ivory, .012)             # one tooth
    for x in (-.46, .47): q = g(x, .27); ball(q, (.09, .035, .075), cheek, 12, 6)
    pts = [g(-.10 + .02 * k, .72 + .055 * k) for k in range(5)]; thread(pts, [p - c for p in pts], .026, .09, .085); bone('head')
    lat(O, F + Z * .10, [(-.04, .115), (.05, .12), (.22, .095), (.30, .092)], tang, 14); lat(F * .29 + Z * .03, F - Z * .28, [(0, .092), (.16, .07), (.34, .035), (.42, .008)], tang, 14); [ring((F + Z * .1) * t, F + Z * .1, .115 - .07 * t, .012, orange, 14, 5) for t in (.10, .21)]; bone('nose')
    if look == 0: q = X * .06; lat(O, q + Z, [(-.10, .40), (-.09, .72), (-.03, .74), (-.02, .46), (.10, .43), (.62, .47), (.66, .44), (.665, .02)], navy, 26); lat(O, q + Z, [(-.02, .475), (.16, .455)], red, 26, False); ring((q + Z) * -.06, q + Z, .73, .03, red, 26, 5); ball(V((.36, -.32, .10)), (.10, .06, .10), gold, 10, 6)
    if look == 1:
        for i, (a, l) in enumerate(((-50, .74), (-22, 1.0), (6, 1.15), (32, .98), (58, .74))):
            e = V((sin(radians(a)), .10 * (-1) ** i, cos(radians(a)))).normalized(); g_ = e.cross(F).normalized(); s = 1 if a > 0 else -1; p = e * .10 - Z * .32 + X * .30 * sin(radians(a)); rod(p + e * .18, p + e * .34, .155, navy, 12, .02); pipe([p + e * .28, p + e * l * .52 - g_ * .07 * s, p + e * l * .56 + g_ * .10 * s, p + e * l * .80 - g_ * .07 * s, p + e * l * .84 + g_ * .08 * s, p + e * l * 1.22], [.115, .125, .13, .10, .09, .008], yellow, 4)
    if look == 2:
        k = len(G.vs); lat(O, Z, [(-.26, .50), (-.27, .655), (-.22, .675), (-.06, .655), (-.03, .60)], red, 26); join([[polar(tau * i / 24) * r + Z * z for i in range(24)] for z, r in ((-.05, .605), (.12, .55), (.27, .40), (.36, .20), (.38, .02))], aqua, 24, True, False, colors=lambda i, j: mint if (i // 3) % 2 else aqua); ball(Z * .46, .17, white, 12, 7); [ball(Z * .46 + polar(i * tau / 6) * .11, .085, snow, 7, 5) for i in range(6)]; moved(k, Matrix.Rotation(radians(8), 4, 'Y'))
    bone('hat')
    for b in ('arm.L', 'arm.R'): ball(O, .13, wood, 9, 6); rod(O, -Z * UP, .078, wood, 9, 0, .068); rod(-Z * .42, -Z * .52 + V((0, -.17, -.05)), .035, wood, 6, 0, .012); bone(b)
    for b in ('fore.L', 'fore.R'):
        ball(O, .085, wood, 9, 6); rod(O, -Z * FO, .068, wood, 9, 0, .06); disk(-Z * (FO - .03), Z, .155, .13, ivory, 14, .03); ball(-Z * (FO + .20), (.145, .20, .24), red, 14, 8); ball(-Z * (FO + .10) + V((-side(b) * .06, -.19, 0)), (.075, .09, .13), red, 9, 6); bone(b)
    r_ = random.Random(4)
    for k in range(6): a = tau * k / 6 + .3; d = polar(a); zap(d * 1.15 + Z * (.9 * (-1) ** k), polar(a + .9) * 1.25 - Z * (.5 * (-1) ** k), .035, 5, .20, r_)
    zap(V((-.6, -.4, 1.5)), V((.6, -.4, 1.9)), .035, 5, .2, r_); bone('spark'); del span['_']; return span


# ---------------------------------------------------------------- poses
def E(x=0, y=0, z=0): return Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')
def soft(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def bell(f, a, b): return sin(pi * (f - a) / (b - a)) ** 2 if a < f < b else 0.
def aim(d, x):
    z = -V(d).normalized(); q = (x - z * x.dot(z)).normalized(); return Matrix((q, z.cross(q), z)).transposed().to_4x4()


# arms: direction of the upper and the lower arm for his left (+X). The right one is mirrored, unless arms_r is given
STILL = dict(lift=0., lean=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), hat=(0, 0, 0), hat_up=0., squash=1., up=(.42, -.90, .08), fore=(-.06, -1, .06), up_r=None, fore_r=None, foot_l=(0, 0, 0, 0), foot_r=(0, 0, 0, 0), puddle=0., spark=0., shift=(0, 0, 0), sink=0., gone=0., nose=(0, 0))
mirror = lambda v: (-v[0], v[1], v[2])


def mix(a, b, u):
    a = {**a, 'up_r': a['up_r'] or mirror(a['up']), 'fore_r': a['fore_r'] or mirror(a['fore'])}; b = {**b, 'up_r': b['up_r'] or mirror(b['up']), 'fore_r': b['fore_r'] or mirror(b['fore'])}
    return {k: tuple(p + (q - p) * u for p, q in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}


def along(f, table):
    """softly from pose to pose: (frame, changes against the pose before)"""
    now = dict(STILL); last = None
    for at, change in table:
        now = {**now, **change}
        if last and f <= at: return mix(last[1], now, soft((f - last[0]) / (at - last[0])))
        last = (at, dict(now))
    return dict(now)


def march(f):
    """stiff legs, stiff arms, very determined. He only wants a cuddle"""
    w = tau * (f - 1) / 30; s, c = sin(w), cos(w); step = lambda p: (0, -.46 * sin(p), .34 * max(0, cos(p)) ** 1.3, -26 * max(0, cos(p)) * (1 if sin(p) < 0 else -.7))
    return {**STILL, 'lift': .06 * abs(c), 'shift': (-.13 * c, 0, 0), 'lean': (-3, 9 * c, 5 * s), 'chest': (0, -6 * c, -4 * s), 'head': (-4, -7 * cos(w - .5), 4 * s), 'hat': (0, 5 * cos(w - .9), 0), 'hat_up': .05 * bell((f + 7) % 15, 0, 9), 'up': (.42, -.90, .08 + .07 * s), 'fore': (-.06, -1, .06 + .10 * sin(w - .4)), 'up_r': (-.42, -.90, .08 - .07 * s), 'fore_r': (.06, -1, .06 - .10 * sin(w - .4)), 'foot_l': step(w), 'foot_r': step(w + pi), 'nose': (0, 3 * s)}


JUMP, LANDS = 46, 30
def jump(f):
    """out of the fridge. The tower or the game carries him through the air; he lands in frame 30"""
    t = min(f, LANDS) / 30; flap = 38 * sin(f * 1.35) * (1 if f < LANDS - 2 else 0)
    air = {**STILL, 'up': (.80, -.10, .62 + .010 * flap), 'fore': (.45, -.25, .90 - .014 * flap), 'up_r': (-.80, -.10, .62 - .010 * flap), 'fore_r': (-.45, -.25, .90 + .014 * flap), 'lean': (-10 + 14 * t, 5 * sin(f * .5), 0), 'head': (-10 * t, 6 * sin(f * .5 + 1), 0), 'hat_up': .30 * soft(t), 'foot_l': (.10, -.10 * sin(f * .8), .10, -20), 'foot_r': (-.10, .10 * sin(f * .8), .10, -20), 'squash': 1.05}
    if f <= LANDS - 1: return mix({**STILL, 'squash': .92}, air, soft((f - 1) / 5))
    q = along(f, [(LANDS - 1, air), (LANDS + 2, dict(squash=.66, lean=(4, 0, 0), head=(10, 0, 0), hat_up=.42, up=(.86, -.40, -.30), fore=(.70, -.40, -.50), up_r=(-.86, -.40, -.30), fore_r=(-.70, -.40, -.50), foot_l=(.12, 0, 0, 0), foot_r=(-.12, 0, 0, 0))), (LANDS + 6, dict(squash=1.14, hat_up=.10, head=(-12, 0, 0), up=(.30, -.40, .86), fore=(.10, -.30, .95), up_r=(-.30, -.40, .86), fore_r=(-.10, -.30, .95), foot_l=(0, 0, .16, 0), foot_r=(0, 0, .16, 0))), (LANDS + 10, dict(squash=.93, hat_up=0., foot_l=(0, 0, 0, 0), foot_r=(0, 0, 0, 0), up=STILL['up'], fore=STILL['fore'], up_r=mirror(STILL['up']), fore_r=mirror(STILL['fore']))), (JUMP, march(1))])
    return {**q, 'spark': (.75 + .4 * (f % 2)) if LANDS + 1 <= f <= LANDS + 9 else 0.}


HUG = 46
def hug(f):
    """arms wide, whoomp, a long squeeze with some rocking. The surfer is off the ground from frame 13 to 40"""
    open_ = dict(lean=(9, 0, 0), chest=(6, 0, 0), head=(-10, 0, 0), shift=(0, 0, 0), up=(.93, -.30, .24), fore=(.70, -.55, .42), up_r=(-.93, -.30, .24), fore_r=(-.70, -.55, .42), foot_l=(0, 0, 0, 0), foot_r=(0, 0, 0, 0), hat_up=0., lift=0.)
    shut = dict(lean=(-7, 0, 0), chest=(-4, 0, 0), head=(7, 13, 14), up=(.78, -.76, -.22), fore=(-.80, -.62, -.04), up_r=(-.78, -.76, -.08), fore_r=(.80, -.62, .10))
    q = along(f, [(1, march(1)), (8, open_), (13, shut), (17, dict(lean=(11, 0, 0), squash=.93)), (38, {}), (42, dict(lean=(2, 0, 0), head=(0, 0, 0), chest=(0, 0, 0), squash=1.02, up=open_['up'], fore=open_['fore'], up_r=open_['up_r'], fore_r=open_['fore_r'])), (HUG, march(1))]); r = sin((f - 17) / 21 * tau * 1.5) * soft((f - 15) / 4) * (1 - soft((f - 36) / 4)); k = abs(r)
    q['lean'] = tuple(a + b for a, b in zip(q['lean'], (0, 11 * r, 0))); q['foot_l'] = tuple(a + b for a, b in zip(q['foot_l'], (0, 0, .13 * max(0, r), 0))); q['foot_r'] = tuple(a + b for a, b in zip(q['foot_r'], (0, 0, .13 * max(0, -r), 0))); q['squash'] *= 1 - .04 * bell(f, 17, 24) + .02 * k; return q


MELT = 46
def melt(f):
    """he was warm for a moment. Only his boots, his nose and his hat are left"""
    q = along(f, [(1, march(1)), (8, dict(lean=(0, 0, 0), chest=(0, 0, 0), head=(-14, 0, 0), foot_l=(0, 0, 0, 0), foot_r=(0, 0, 0, 0), shift=(0, 0, 0), up=(.80, -.30, .55), fore=(.50, -.20, .85), up_r=(-.80, -.30, .55), fore_r=(-.50, -.20, .85), puddle=.25)), (22, dict(sink=.45, squash=.72, head=(10, 8, 0), up=(.90, -.35, -.10), fore=(.80, -.30, .40), up_r=(-.90, -.35, -.10), fore_r=(-.80, -.30, .40), puddle=.8)), (38, dict(sink=1., squash=.14, head=(0, 0, 0), hat=(0, 12, 0), up=(.95, -.30, -.04), fore=(.95, -.25, .0), up_r=(-.95, -.30, -.04), fore_r=(-.95, -.25, .0), foot_l=(.10, 0, 0, 0), foot_r=(-.10, 0, 0, 0), puddle=1.12, gone=1., nose=(1, 0))), (MELT, dict(puddle=1.))]); return q


CLIPS = {'Snowman_Jump': (JUMP, jump, False), 'Snowman_March': (31, march, True), 'Snowman_Hug': (HUG, hug, False), 'Snowman_Melt': (MELT, melt, False)}


def world(p):
    """where every bone is, from the pose"""
    w = {'root': Matrix()}; tiny = lambda k: Matrix.Scale(max(.001, k), 4); T_ = Matrix.Translation; q = p['squash']; wide = min(1.22, q ** -.5); k = max(.001, 1 - p['gone']); fat = Matrix.Diagonal((wide * k, wide * k, q * k, 1)); s = p['sink']
    w['puddle'] = tiny(p['puddle']); w['spark'] = T_(REST['spark']) @ tiny(p['spark'])
    for b, v in (('foot.L', p['foot_l']), ('foot.R', p['foot_r'])): w[b] = T_(REST[b] + V(v[:3])) @ E(v[3])
    hips = T_(V(p['shift']) + Z * (.52 * (1 - .72 * s) + p['lift'])) @ E(*p['lean']); w['hips'] = hips @ fat @ Matrix.Diagonal((1 + .30 * s, 1 + .30 * s, 1, 1)); gap = 1.26 * q * (1 - .15 * s)
    chest = hips @ T_(Z * gap) @ E(*p['chest']); w['chest'] = chest @ fat @ Matrix.Diagonal((1 + .15 * s, 1 + .15 * s, 1, 1)); head = chest @ T_(Z * .94 * (q * .8 + .2 * (1 - s))) @ E(*p['head']); w['head'] = head @ Matrix.Diagonal(((1 + .4 * s) * k, (1 + .4 * s) * k, max(.10, 1 - .9 * s) * k, 1)); flat = max(.10, 1 - .9 * s)
    w['hat'] = head @ T_(V((0, .04, .80 * flat + .04 * s + p['hat_up']))) @ E(*p['hat']); w['nose'] = head @ T_(V((0, -.58 - .55 * s, .36 * flat + .06 * s))) @ E(p['nose'][0] * 20, 0, p['nose'][1] + 40 * p['nose'][0])
    for b, u, f in (('L', p['up'], p['fore']), ('R', p['up_r'] or mirror(p['up']), p['fore_r'] or mirror(p['fore']))):
        r = chest.to_3x3(); a = chest @ (V((REST['arm.' + b].x, -.05, .56 * (q * .85 + .15 * (1 - s))))); d1, d2 = r @ V(u).normalized(), r @ V(f).normalized(); x = r @ X; w['arm.' + b] = T_(a) @ aim(d1, x if abs(d1.dot(x)) < .97 else r @ Y); w['fore.' + b] = T_(a + d1 * UP) @ aim(d2, x if abs(d2.dot(x)) < .97 else r @ Y)
    return w


# ---------------------------------------------------------------- the file
def meshes():
    """the skeleton and the three looks"""
    s = bpy.context.scene; big = Matrix.Scale(SIZE, 4); data = bpy.data.armatures.new('Snowman'); arm = bpy.data.objects.new('Snowman', data); s.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for b in REST: e = data.edit_bones.new(b); m = big @ home(b); e.head = m.translation; e.tail = m.translation + m.to_3x3() @ (Z * .3); e.align_roll(m.to_3x3() @ -Y); e.parent = data.edit_bones.get(PARENT[b]) if PARENT[b] else None
    bpy.ops.object.mode_set(mode='OBJECT'); out = []
    for i, name in enumerate(LOOKS):
        span = draw(i); moved(0, big); o = finish('Snowman_' + name, O, None, MATS, 50); o.parent = arm; o.modifiers.new('Skeleton', 'ARMATURE').object = arm; out.append(o); start()
        for b, (a, z) in span.items(): o.vertex_groups.new(name=b).add(range(a, z), 1, 'REPLACE')
    for p in arm.pose.bones: p.rotation_mode = 'QUATERNION'
    return arm, out


def put(arm, p):
    """a pose onto the bones. Parents first, so their matrix is known"""
    big = Matrix.Scale(SIZE, 4); small = big.inverted(); W = world(p); have = {}
    for b in REST:
        bone = arm.data.bones[b]; want = big @ W[b] @ home(b).inverted() @ small @ bone.matrix_local; have[b] = want; q = PARENT[b]
        rest = arm.data.bones[q].matrix_local.inverted() @ bone.matrix_local if q else bone.matrix_local; arm.pose.bones[b].matrix_basis = rest.inverted() @ (have[q].inverted() @ want if q else want)


def record(arm):
    """bakes every clip"""
    bpy.context.scene.render.fps = 30
    for name, (frames, fn, loop) in CLIPS.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; d = arm.animation_data or arm.animation_data_create(); slot = act.slots.new('OBJECT', 'Snowman'); d.action = act; d.action_slot = slot; got = {b: [] for b in REST}
        for f in range(1, frames + 1):
            put(arm, fn(1 if loop and f == frames else f))
            for b in REST:
                l, q, z = arm.pose.bones[b].matrix_basis.decompose(); q = -q if got[b] and q.dot(got[b][-1][1]) < 0 else q; got[b].append((l, q, z))
        for b, v in got.items():
            for path_, k, n in (('location', 0, 3), ('rotation_quaternion', 1, 4), ('scale', 2, 3)):
                for i in range(n):
                    c = act.fcurve_ensure_for_datablock(arm, 'pose.bones["%s"].%s' % (b, path_), index=i); c.keyframe_points.add(frames); c.keyframe_points.foreach_set('co', [x for f, e in enumerate(v) for x in (f + 1, e[k][i])]); [setattr(k_, 'interpolation', 'LINEAR') for k_ in c.keyframe_points]; c.update()
        d.action = None; t = d.nla_tracks.new(); t.name = name; q = t.strips.new(name, 1, act); q.action_slot = slot; t.mute = True
    for p in arm.pose.bones: p.matrix_basis = Matrix()


def lighter(arm, looks):
    for tag, ratio in (('LOD1', .42), ('LOD2', .13)):
        for o in looks:
            c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.name = c.data.name = o.name + '_' + tag; c.modifiers.clear(); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply(modifier='d'); c.modifiers.new('Skeleton', 'ARMATURE').object = arm; c.hide_viewport = c.hide_render = True; yield c


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'; materials(); arm, looks = meshes()
    if sys.argv[1:2] == ['look']:
        import look; from PIL import Image
        _, _, out, clip, frames, *more = sys.argv; az = more[0] if more else '-30'; who = [int(more[1])] if len(more) > 1 and more[1] != 'all' else (0, 1, 2); look.stage(8); got = []; px = 420
        for i, o in enumerate(looks): o.hide_render = i not in who; o.location.x = 0
        for n, f in enumerate(frames.split(',')):
            for i, o in enumerate(looks): o.hide_render = i != (who[n % len(who)])
            put(arm, CLIPS['Snowman_' + clip][1](int(f))); look.shoot('work/_s.png', [float(az), 8, 5.2, 0, -.3, 1.75], px); got.append(Image.open('work/_s.png').convert('RGB'))
        n = min(4, len(got)); s = Image.new('RGB', (px * n, px * -(-len(got) // n))); [s.paste(g, (i % n * px, i // n * px)) for i, g in enumerate(got)]; s.save(out); print('OUT', [tris(o) for o in looks]); raise SystemExit
    record(arm); all_ = looks + list(lighter(arm, looks)); bpy.context.scene.frame_end = 46
    for i in bpy.data.images: i.filepath = i.filepath_raw = '//' + i.name; [setattr(q, 'filepath', '//' + i.name) for q in i.packed_files]
    for k, o in enumerate(looks): o.location = O
    for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
    for o in all_: o.hide_viewport = False
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=HOME + '/snowman.glb', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True)
    for o in all_: o.hide_viewport = o.hide_render = o is not looks[0]
    # both pictures are in frankenfridge.blend already, so this file only points at them in source/maps
    for i in bpy.data.images: i.filepath = '//source/maps/' + i.name; i.unpack(method='REMOVE')
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=HOME + '/snowman.blend', compress=True); print('OUT', {o.name: tris(o) for o in all_}, round(os.path.getsize(HOME + '/snowman.blend') / 1e6, 2), 'MB')
