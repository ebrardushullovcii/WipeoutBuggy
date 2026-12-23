# Three coconuts have landed and three palms have come up. LEVEL5=1 shows today's coconut mortar from the same camera. Run by shot.py
AP = ROOT_ + '/angry-palm.blend'; WP = AR + '/weapons-and-items/weapons.blend'; OLD = os.getenv('LEVEL5') == '1'
stretch(int(os.getenv('RD', '4')), int(os.getenv('I0', '300')), back=10.5, side=2.4, up=6.0, look=(11.5, .4, 2.2)); q = random.Random(8); HERO = []; HOLES = []; WHITE = mat('trail', 'fff4d8', .5, .5)
# the mortar on the left rear fender, with the seedling in its barrel
MO = CM @ Matrix.Translation((.93, 1.02, 1.31)); TT = MO @ T_((0, 0, .10)) if 'T_' in globals() else MO @ Matrix.Translation((0, 0, .10)); BA = TT @ Matrix.Translation((0, 0, .26)) @ Matrix.Rotation(radians(24), 4, 'X')
_o = lib(WP); LAB.frame_set(16); _i = {n: _o[n].matrix_world.copy() for n in ('Mortar_Base', 'Mortar_Turntable', 'Mortar_Barrel')}; _r = _o['CoconutMortar'].matrix_world.inverted()
for n, M in (('Mortar_Base', MO), ('Mortar_Turntable', TT), ('Mortar_Barrel', BA)): place(still(WP, n, 'Mortar_Fire', 16), M @ (_r @ _i[n]).inverted())
def bomb(p, k, roll=0): place(still(WP, 'Coconut_Bomb'), facing(p, CAM, roll=roll) @ Matrix.Scale(k, 4)); HERO.append((p, .4 * k))
def arc(a, c, h, t0, t1, w=.13):
    f = lambda t: a.lerp(c, t) + Z * (4 * h * t * (1 - t)); m = Mesh(); L = np.linspace(t0, t1, 14); m.tube([f(t) for t in L], [1.7 * w * (.15 + .85 * (i / 13)) for i in range(14)], WHITE, 7); show(m, 'trail'); return f(t1)
def hurt(m, s_, n, r0, h1, hit=True):
    for i in range(n):
        a = tau * i / n + q.uniform(-.25, .25); r_ = r0 * q.uniform(.9, 1.6); p = road(m + r_ * cos(a) * .8, s_ + r_ * sin(a))[0] + Z * q.uniform(1.6, h1)
        if not hides(p, HERO, -.4): kid(facing(p, CAM, yaw=q.uniform(-100, 100), roll=q.uniform(-30, 30)), 'Surfer_Blasted', 1 + q.randrange(12))
def bonked(m, s_, yaw=0):
    p, an = road(m, s_); place(look(deal(p, _kq), 'Surfer_Bonked', 5 + q.randrange(5), 0, False), facing(p, CAM, yaw=yaw)); HOLES.append((m, s_, .9)); return p
if OLD:
    muz = BA @ V((0, 0, .8))
    for i, (m, s_, z, roll) in enumerate(((14.5, -4.0, 0, 0), (22, 5.4, 4.6, 14), (31, -4.5, 9.0, -12))):
        p = road(m, s_)[0]; place(still(WP, 'Coconut_Target'), lay(p + Z * .08, d2, 2) @ Matrix.Scale(2.2, 4)); HOLES.append((m, s_, 3.0))
        if z: bomb(arc(muz, p + Z * 1.2, 7 + i, .06, (.86, .72)[i - 1]), 2.3, roll)
        else:
            stars(p + Z * 2.0, 1.7, 7, .34); place(still(WP, 'Coconut_Halves'), facing(p + Z * 1.9, CAM) @ Matrix.Scale(2.3, 4)); hurt(m, s_, 11, 2.8, 5.0); puffs([road(m + 2.2 * cos(t), s_ + 2.2 * sin(t))[0] for t in np.linspace(0, tau, 10)[:-1]], .42)
else:
    place(still(AP, 'MortarSprout_Mesh', 'Sprout_Grumble', 9), BA)
    for m, s_, clip, f, yaw, lod in ((12.2, -3.2, 'Palm_Throw_R', 6, 8, ''), (18.5, 5.2, 'Palm_Grumble', 14, -6, ''), (25, 12.5, 'Palm_Throw_L', 12, 4, '')):
        p = road(m, s_)[0]; place(still(AP, 'AngryPalm_Mesh', clip, f), facing(p - Z * .05, CAM, yaw=yaw)); HERO.append((p + Z * 3.6, 2.7)); HOLES.append((m, s_, 2.6))
    A_ = road(12.2, -3.2)[0] + Z * 3.6; B_ = road(18.5, 5.2)[0] + Z * 4.0
    for a, (m, s_), h, t1, roll in ((A_ + n2 * 1.3 + Z * .9, (10.8, 2.0), 1.8, .60, 10), (A_ + Z * 1.6, (20, .4), 3.6, .52, -14), (B_ + n2 * 1.3 + Z, (14.0, 9.2), 2.2, .62, 20)):
        # what he throws: his own small coconuts
        c = bonked(m, s_, q.uniform(-30, 30)); e = arc(a, c + Z * 2.0, h, .22, t1, .10); place(still(WP, 'Coconut_Bomb'), facing(e, CAM, roll=roll) @ Matrix.Scale(1.32, 4))
    for m, s_ in ((9.8, -1.6), (16.6, -.8), (17.6, 3.0), (26, 3.4)): c = bonked(m, s_, q.uniform(-40, 40)); stars(c + Z * 2.5, .55, 4, .22)
    hurt(24, 5.0, 4, 3.4, 4.2)
if not OLD: HOLES += [(9.3, -3.0, 2.3), (15.2, 4.9, 2.6), (12.4, 4.4, 2.2), (11.2, 1.0, 2.0), (13.6, 1.4, 2.0)]
crowd(int(os.getenv('KIDS', '180')), HOLES, HERO, near=8, far=64)
views('level-5' if OLD else 'angry-palm', lens=30, ex=-.25)
