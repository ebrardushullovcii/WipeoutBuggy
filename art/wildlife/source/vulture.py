"""The vulture. He is ready for the sea: diving mask, snorkel, flippers. When he hears a car he thinks it's the first wave."""
from kit import *

NAME, FLOOR = 'Vulture', 0
LINKS = (('SitIdle', 'MaskOn'), ('MaskOn', 'TakeOff'), ('TakeOff', 'Fly'), ('Fly', 'Land'), ('Land', 'SitIdle'))
STANDS = ('SitIdle', 'MaskOn')
DARK, PLUM, WARM, CREAM, SKIN, BLUSH = '2c2036', '4a3350', '7a5463', 'ffe9c8', 'f59a86', 'd8586a'
TEAL, TEAL2, CORAL, GOLD, HORN = '12b5ad', '0b7f86', 'ff5a47', 'ffc13b', '3a2a3c'

BONES = {
    'root': ((0, 0, 0), None),
    'body': ((0, .16, .62), 'root'),
    'ruff': ((0, -.12, 1.22), 'body'),
    'neck1': ((0, -.12, 1.24), 'body'),
    'neck2': ((0, -.34, 1.42), 'neck1'),
    'head': ((0, -.56, 1.44), 'neck2'),
    'jaw': ((0, -.70, 1.34), 'head'),
    'eye.L': ((.118, -.735, 1.505), 'head'), 'eye.R': ((-.118, -.735, 1.505), 'head'),
    'lid.L': ((.118, -.735, 1.505), 'head'), 'lid.R': ((-.118, -.735, 1.505), 'head'),
    'mask': ((0, -.56, 1.50), 'head'),
    'tail': ((0, .42, .50), 'body'),
    'fold.L': ((.38, -.10, 1.20), 'body'), 'fold.R': ((-.38, -.10, 1.20), 'body'),
    'wing1.L': ((.36, -.05, 1.12), 'body'), 'wing2.L': ((1.00, -.10, 1.16), 'wing1.L'), 'tip.L': ((1.56, -.20, 1.17), 'wing2.L'),
    'wing1.R': ((-.36, -.05, 1.12), 'body'), 'wing2.R': ((-1.00, -.10, 1.16), 'wing1.R'), 'tip.R': ((-1.56, -.20, 1.17), 'wing2.R'),
    'thigh.L': ((.20, .10, .56), 'body'), 'shin.L': ((.21, .02, .32), 'thigh.L'), 'foot.L': ((.21, .08, .09), 'shin.L'),
    'thigh.R': ((-.20, .10, .56), 'body'), 'shin.R': ((-.21, .02, .32), 'thigh.R'), 'foot.R': ((-.21, .08, .09), 'shin.R'),
}


def make(f):
    rng = Random(11)
    # ---- body, a hunched pear
    def coat(u, a, p):
        c = ramp(DARK, PLUM, PLUM, WARM)(u)
        belly = smooth(.0, -.9, sin(a)) if True else 0
        return mix(c, paint(WARM) * 1.15, .55 * belly * smooth(.1, .4, u))
    f.tube([(0, .50, .40), (0, .36, .50), (0, .17, .70), (0, .02, .95), (0, -.09, 1.17), (0, -.17, 1.31)],
           [(.08, .06), (.31, .24), (.47, .39), (.49, .40), (.36, .30), (.12, .10)], coat, 'body', 18, 10)
    # breast and back feathers, in rows like roof tiles
    if f.lod < 2:
        f.skin()
        for row, (z, w, many, long) in enumerate(((.52, .75, 5, .20), (.64, .95, 7, .21), (.76, 1.05, 8, .21), (.88, 1.08, 8, .21), (1.00, 1.05, 8, .21), (1.11, .95, 7, .20))):
            for i in range(many):
                k = (i + .5 + .5 * (row % 2)) / many * 2 - 1
                if k > 1:
                    continue
                a = k * w + rng.uniform(-.03, .03)
                shade = rng.uniform(.92, 1.10)
                f.tile((sin(a) * 1.2, -1.2 * cos(a), z), (0, .10, z), (sin(a) * .25, -.1, -1), long, w / many * .50, lambda u, r=ramp('5f4054', '81596a', 'a87c7c'), q=shade: r(u) * q, 'body', .12)
        for row, (y, z, w, many) in enumerate(((.42, .60, .55, 4), (.33, .74, .75, 5), (.23, .90, .85, 6), (.13, 1.05, .85, 6))):
            for i in range(many):
                a = ((i + .5 + .5 * (row % 2)) / many * 2 - 1) * w
                f.tile((sin(a) * 1.2, y + 1.2 * cos(a), z + .4), (0, .10, z - .15), (sin(a) * .3, .5, -1), .24, w / many * .52, ramp('3a2842', PLUM, '6e4f68'), 'body', .12)
    # ---- tail
    for i in range(5 if f.lod < 2 else 3):
        k = (i / (4 if f.lod < 2 else 2)) * 2 - 1
        f.feather((k * .10, .42, .50 - .02 * abs(k)), (k * .34, .95 - .10 * abs(k), .30), .105 if f.lod < 2 else .16, ramp(PLUM, DARK, DARK), 'tail', Z, .16, .03, 6, 4)
    # ---- ruff: a fat collar and two rows of tufts
    n, e = V((0, -.50, .866)), V((0, -.866, -.50))
    ring = lambda a, r, h: V((0, -.12, 1.25)) + X * (cos(a) * r * 1.15) + e * (sin(a) * r) + n * h
    if f.lod == 3:  # so few corners that a ring would crumple
        f.ball((0, -.12, 1.24), (.38, .33, .20), 'efd3ae', 'ruff', 16, 9, n)
    else:
        f.ball((0, -.10, 1.22), (.31, .25, .15), 'd9b48e', 'ruff', 10, 6, n)
        f.tube([ring(tau * i / 14, .220, .070) for i in range(15)], .064, ramp('efd3ae'), 'ruff', 6, 12, n, 3, caps=(0, 0))
    many = (17, 12, 0, 0)[f.lod]
    for row in range(3):
        for i in range(many):
            a = tau * (i + .5 * row) / many + rng.uniform(-.05, .05)
            b, t = ring(a, .26 - .045 * row, .02 + .064 * row), ring(a, .52 - .075 * row + rng.uniform(-.03, .03), -.15 + .12 * row + rng.uniform(-.02, .02))
            f.leaf(b, t, (ring(a + .1, 1, 0) - ring(a, 1, 0)).cross(t - b), .092 - .010 * row, ramp('dcb68c', CREAM, 'fffaf0'), 'ruff', 1, .42)
    # ---- bare neck, wrinkled
    skin = ramp(BLUSH, SKIN, SKIN)
    f.tube([(0, -.14, 1.22), (0, -.24, 1.36), (0, -.36, 1.43), (0, -.48, 1.44), (0, -.56, 1.44)], [.135, .118, .108, .112, .125], skin,
           lambda u, p: chain(['neck1', 'neck2', 'head'], [0, .52, .90])(u), 13, 15, Z, 3, .12, lambda u, a: 1 + .055 * sin(u * 34) * smooth(1, .7, u), (0, 0))
    # ---- head
    f.ball((0, -.60, 1.475), (.205, .215, .190), lambda u, a, p: mix(paint(BLUSH), paint(SKIN), smooth(.12, .5, u)), 'head', 14, 8, shine=.15)
    for s in (-1, 1):
        f.ball((s * .125, -.665, 1.385), (.085, .10, .075), SKIN, 'head', 9, 6, upto=1, shine=.15)
        f.eye((s * .118, -.735, 1.505), .098, 'eye.L' if s > 0 else 'eye.R', 'lid.L' if s > 0 else 'lid.R', ('b86a10', 'ffc23a'), ramp('b9506a', 'e27a80'), V((s * .30, -1, -.02)))
    # three proud hairs
    for i, (x, l) in enumerate(((-.05, .13), (.0, .19), (.05, .14))):
        f.tube([(x, -.52, 1.64), (x * 1.8, -.46, 1.66 + l * .6), (x * 3.2, -.38, 1.64 + l)], [.017, .012, .003], DARK, 'head', 5, 4, Y, 1)
    # beak: horn at the root, a big hook
    beak = ramp(('ffd45e', 0), ('ffb02e', .35), ('f58a22', .62), (HORN, .80), (DARK, 1))
    f.tube([(0, -.72, 1.425), (0, -.86, 1.440), (0, -.99, 1.405), (0, -1.060, 1.315), (0, -1.058, 1.225)], [(.115, .085), (.100, .082), (.076, .070), (.044, .046), (0, 0)], beak, 'head', 13, 9, Z, 3, .45)
    f.tube([(0, -.70, 1.350), (0, -.84, 1.335), (0, -.965, 1.318)], [(.092, .036), (.076, .034), (.020, .014)], ramp('f0962a', 'd8741e'), 'jaw', 9, 5, Z, 2, .3)
    for s in (-1, 1):
        f.ball((s * .072, -.885, 1.462), (.012, .022, .011), DARK, 'head', 6, 3, upto=0)
        # a worried brow of skin
        f.tube([(s * .035, -.795, 1.625), (s * .115, -.790, 1.640), (s * .205, -.715, 1.605)], [(.018, .018), (.030, .026), (.010, .010)], 'c4506a', 'head', 6, 4, Z, 1)
    # ---- mask, pushed up on the forehead. It turns around the middle of the head
    lift = M.Translation(V((0, -.56, 1.50))) @ M.Rotation(radians(-58), 4, 'X') @ M.Translation(V((0, .56, -1.50)))
    def oval(i, n, w, h, y):
        a = tau * i / n
        c, q = cos(a), sin(a)
        x, z = w * abs(c) ** .62 * (1 if c > 0 else -1), h * abs(q) ** .62 * (1 if q > 0 else -1)
        z += .045 * max(0, 1 - abs(x) / .07) * (1 if z < 0 else 0)  # room for the beak
        return lift @ V((x, y - .30 * (w * w - x * x) * 0 + .9 * x * x, 1.52 + z))
    many = 24
    f.tube([oval(i, many, .262, .142, -.880) for i in range(many + 1)], (.030, .046), lambda u, a, p: paint(TEAL) * (1.15 + .35 * sin(a)), 'mask', 6, 22, lift.to_3x3() @ Y, 3, .45, caps=(0, 0))
    f.tube([oval(i, many, .222, .106, -.918) for i in range(many + 1)], .015, 'e9fffb', 'mask', 4, 20, lift.to_3x3() @ Y, 1, .7, caps=(0, 0))
    if f.lod < 2:  # glints on glass that isn't there
        for x, w in ((-.15, .022), (-.10, .010), (.12, .018)):
            a, b = lift @ V((x - .035, -.915 + .9 * x * x, 1.455)), lift @ V((x + .035, -.915 + .9 * x * x, 1.590))
            f.tube([a, b], (w, .003), 'ffffff', 'mask', 4, 1, lift.to_3x3() @ Y, 1, .9, caps=(2, 2))
    strap = [lift @ V((s * x, y, z)) for s, x, y, z in ((1, .262, -.815, 1.52), (1, .245, -.66, 1.52), (1, .215, -.50, 1.52), (1, .12, -.385, 1.52), (1, 0, -.355, 1.52), (-1, .12, -.385, 1.52), (-1, .215, -.50, 1.52), (-1, .245, -.66, 1.52), (-1, .262, -.815, 1.52))]
    f.tube(strap, (.012, .030), TEAL2, 'mask', 6, 14, lift.to_3x3() @ Z, 2, .1)
    # snorkel, striped like a lighthouse
    def stripes(u, a, p):
        return paint(CORAL) if u < .16 or .44 < u < .60 or u > .88 else paint('fff4e2')
    f.tube([lift @ V(p) for p in ((.20, -.92, 1.36), (.285, -.86, 1.345), (.325, -.74, 1.42), (.330, -.66, 1.58), (.330, -.62, 1.76), (.325, -.56, 1.93))], .034, stripes, 'mask', 8, 14, Y, 3, .4, hard=(.16, .44, .60, .88))
    f.tube([lift @ V((.328, -.590, 1.85)), lift @ V((.325, -.555, 1.945))], .046, CORAL, 'mask', 9, 2, Y, 1, .4, caps=(2, 1))
    # ---- folded wings
    for s, n in ((1, 'L'), (-1, 'R')):
        b, before = 'fold.' + n, len(f.f)
        P = lambda x, y, z: V((s * x, y, z))
        f.tube([P(.33, -.20, 1.22), P(.46, -.10, 1.24), P(.53, .10, 1.00), P(.47, .34, .72), P(.33, .58, .47), P(.20, .78, .32)], [(.05, .07), (.105, .19), (.10, .25), (.085, .21), (.06, .13), (.004, .01)],
               lambda u, a, p: mix(paint(PLUM), paint(DARK), smooth(.25, .75, u)) * (1.1 + .25 * smooth(.6, 0, u)), b, 13, 11, V((0, .75, .7)))
        if f.lod < 2:
            f.skin(before)
            for row, (many, u0, u1, long, wide, cols) in enumerate(((5, .34, .86, .40, .080, (DARK, '241a2e', '1c1424')), (5, .22, .66, .28, .086, (PLUM, '5b3f5c', '7d5a70')), (5, .06, .44, .21, .084, (WARM, '946a74', 'c79a90')))):
                for i in range(many):
                    c = V(spline([(.46, -.10, 1.24), (.53, .10, 1.00), (.47, .34, .72), (.33, .58, .47)], mix(u0, u1, i / (many - 1))))
                    c += V((0, .05, .05)) * (row - 1)
                    f.tile((s * 1.5, c.y - .1, c.z + .15), (0, c.y, c.z), (0, .66, -.72), long, wide, ramp(*cols), b, .10, dome=.30)
        # ---- open wings, flat, as in the air
        w1, w2, tip = 'wing1.' + n, 'wing2.' + n, 'tip.' + n
        arm = lambda u, p: chain([w1, w2, tip], [0, .47, .86], .35)(u)
        f.tube([P(.26, .02, 1.10), P(.52, -.08, 1.14), P(1.00, -.12, 1.16), P(1.32, -.20, 1.17), P(1.60, -.22, 1.17), P(1.78, -.16, 1.17)], [(.21, .13), (.19, .10), (.135, .072), (.115, .055), (.08, .04), (.004, .004)],
               lambda u, a, p: mix(paint(WARM), paint(PLUM), .35 + .65 * smooth(.2, 1, u)) * (1.05 + .25 * sin(a)), arm, 10, 11)
        many = (8, 6, 4, 3)[f.lod]
        for i in range(many):  # secondaries
            q = i / (many - 1)
            x = mix(.36, 1.44, q)
            f.feather(P(x, .00 - .07 * q, 1.12 + .03 * q), P(x + .05 + .10 * q, .66 - .02 * q + .05 * sin(pi * q), 1.09 + .02 * q), .098 * 8 / many, ramp(PLUM, DARK, '211829'), w1 if x < .92 else w2, Z, .10, .05, 4, 3, start=.8)
        many = (6, 6, 5, 3)[f.lod]
        for i in range(many):  # the fingers
            q = i / (many - 1)
            a = radians(mix(64, -14, q))
            f.feather(P(1.46 + .12 * q, -.10 - .09 * q, 1.165), P(1.50 + .12 * q + cos(a) * mix(.56, .78, q), -.10 - .09 * q + sin(a) * mix(.66, .74, q), 1.20 + .05 * q), .074 * (1, 1, 1.2, 1.9)[f.lod], ramp(DARK, '241a2e', '171020'), tip, Z, .13, .07, 4, 3)
        many = (8, 6, 0, 0)[f.lod]
        for i in range(many):  # coverts, lighter
            q = i / (many - 1)
            x = mix(.40, 1.52, q)
            f.feather(P(x, -.12 - .07 * q, 1.195 - .02 * q), P(x + .06 + .06 * q, .24 - .07 * q, 1.165), .095, ramp(WARM, '946a74', 'c79a90'), w1 if x < .92 else w2, Z, .16, .07, 4, 2, 1, start=.8)
        # ---- legs: fluffy trousers, thin shins, flippers
        th, sh, ft = 'thigh.' + n, 'shin.' + n, 'foot.' + n
        f.tube([P(.18, .13, .68), P(.205, .07, .52), P(.21, .02, .36), P(.21, .03, .27)], [(.17, .19), (.165, .175), (.115, .12), (.05, .05)], ramp(PLUM, WARM, 'a57d80'), lambda u, p: chain([th, sh], [0, .72], .3)(u), 10, 6, Y)
        f.tube([P(.21, .02, .34), P(.21, .05, .22), P(.21, .08, .07)], [.042, .036, .044], ramp(BLUSH, SKIN), sh, 8, 4 if f.lod < 3 else 2, Y)
        f.ball(P(.21, .055, .095), (.072, .088, .068), TEAL2, ft, 9, 6, upto=2, shine=.3)
        f.tube([P(.21, .13, .055), P(.21, -.02, .062), P(.225, -.24, .040), P(.24, -.50, .030), P(.245, -.60, .034)], [(.050, .040), (.082, .040), (.135, .022), (.185, .014), (.165, .010)],
               lambda u, a, p: mix(paint(TEAL2), paint(TEAL) * 1.1, smooth(.1, .6, u)) * (1.12 if cos(a * 4) > 0 else .9), ft, 10, 5, Z, 3, .35)
        for k in (-1, 0, 1):
            f.tube([P(.21 + k * .03, -.04, .078), P(.228 + k * .075, -.26, .064), P(.243 + k * .125, -.57, .046)], [.014, .013, .008], '6ff0df', ft, 4, 3, Z, 1, .35)


def poses(r):
    HIDE = .001
    def base(open_=0.):
        """Folded or open wings. The other pair is there, but tiny."""
        p = {}
        for n in 'LR':
            p['fold.' + n] = dict(s=max(HIDE, 1 - open_))
            p['wing1.' + n] = dict(s=max(HIDE, open_), free=True)
        return p
    def lids(p, deg, l=None):
        for n in 'LR':
            p['lid.' + n] = dict(r=(deg if n == 'L' or l is None else l, 0, 0))
    def eyes(p, x=0, z=0, s=1.):
        for n in 'LR':
            p['eye.' + n] = dict(r=(x, 0, z), s=s)
            p.setdefault('lid.' + n, {})['s'] = s
    def stand(p, lift=0., spread=0., pat=(0, 0), z=0.):
        for i, (n, s) in enumerate((('L', 1), ('R', -1))):
            r.leg(p, 'thigh.' + n, 'shin.' + n, 'foot.' + n, (s * (.21 + spread), .08, .09 + z), (-pat[i], 0, s * 8), -Y)
    def flap(p, up, bend, tip, turn=0., tilt=0., sweep=0.):
        """up: the arm's angle, bend: more at the elbow, tip: more at the fingers, in degrees upward."""
        for n, s in (('L', 1), ('R', -1)):
            k = p.get('wing1.' + n, {})
            q = M.Rotation(radians(tilt), 4, 'X').to_quaternion() @ Euler((radians(turn), radians(-s * up), radians(s * sweep)), 'XYZ').to_quaternion()
            p['wing1.' + n] = dict(r=q, s=k.get('s', 1), free=True)
            p['wing2.' + n] = dict(r=(0, -s * bend, 0))
            p['tip.' + n] = dict(r=(0, -s * tip, 0))
    MASK_DOWN = 58
    blend = r.blend

    def sit(t, i):
        p = base()
        breath = wave(t, 3)
        look = keys(t, (0, 0), (.10, 0), (.16, 30), (.38, 30), (.46, -26), (.70, -26), (.78, 0), (1, 0))
        sag = .5 - .5 * cos(tau * t)
        p['body'] = dict(r=(-2 + 1.2 * breath, 2.0 * wave(t), 0), s=(1 + .010 * breath, 1 + .012 * breath, 1))
        p['ruff'] = dict(r=(2 * breath, 0, look * .12), s=1 + .025 * breath)
        p['neck1'] = dict(r=(6 + 5 * sag, 0, look * .28))
        p['neck2'] = dict(r=(10 + 4 * sag, 0, look * .30))
        p['head'] = dict(r=(-14 - 7 * sag, look * -.10, look * .55))
        blink = max(pulse(t, .20, .235), pulse(t, .56, .595), pulse(t, .60, .635))
        lids(p, mix(-6, 62, blink), mix(2, 62, blink))
        eyes(p, 3, look * .28)
        p['tail'] = dict(r=(5 * wave(t, 2) * smooth(.5, .6, t) * smooth(.95, .8, t), 0, 0))
        q = keys(t, (.80, 0), (.84, 1), (.87, 0), (.90, 1), (.93, 0))
        stand(p, pat=(16 * q, 0))
        return p

    def wave_(t, i):
        """He hears it. Neck up, eyes out, mask on, wings ready for the first wave ever."""
        up = keys(t, (0, 0), (.08, -.25), (.20, 1.08), (.28, 1))
        down = keys(t, (.36, 0), (.44, 1.10), (.48, .96), (.52, 1))
        arms = keys(t, (.50, 0), (.56, 1.06), (.60, 1))
        shake = wave(t, 13) * smooth(.60, .68, t)
        p = base(clamp(arms, 0, 1.05))
        p['body'] = dict(r=(-16 * up + 9 * arms, 1.5 * shake, 0), t=(0, 0, -.02 * up + .05 * arms + .012 * abs(shake)))
        p['ruff'] = dict(r=(4 * up, 0, 0), s=1 + .22 * up)
        p['neck1'] = dict(r=(mix(8, -46, up), 0, 0), t=(0, 0, .06 * up))
        p['neck2'] = dict(r=(mix(12, -22, up), 0, 0), t=(0, -.10 * up, .10 * up))
        p['head'] = dict(r=(mix(-18, 76, up) - 6 * pulse(t, .40, .52) + 1.5 * shake, 0, 0))
        p['mask'] = dict(r=(MASK_DOWN * down, 0, 0), s=1 + .16 * down)
        lids(p, mix(-4, -62, clamp(up)))
        eyes(p, -2, 0, 1 + .20 * clamp(up) + .10 * down)
        p['jaw'] = dict(r=(20 * pulse(t, .10, .40) + 24 * smooth(.62, .70, t) + 4 * shake, 0, 0))
        flap(p, mix(-30, 30, clamp(arms)) + 5 * shake, 12, 16 + 8 * shake, 0, 0, 0)
        tap = [max(0, wave(t, 9, k)) * smooth(.62, .68, t) for k in (0, .5)]
        stand(p, pat=[32 * x for x in tap])
        return blend(sit(0, 0), p, smooth(0, 4, i)) if 0 < i < 4 else p if i else sit(0, 0)

    def air(p, pitch, z=0., roll=0.):
        """Tips him from sitting to lying on the wind."""
        p['body'] = dict(r=(pitch, roll, 0), t=(0, -.05 * pitch / 55, z))
        for n, s in (('L', 1), ('R', -1)):
            p['thigh.' + n] = dict(r=(-14 - .55 * pitch, 0, 0))
            p['shin.' + n] = dict(r=(10 - .40 * pitch, 0, 0))
            p['foot.' + n] = dict(r=(60 * smooth(20, 50, pitch), 0, s * 9))
        p['tail'] = dict(r=(-.62 * pitch, 0, 0), s=(1.25, 1, 1))
        p['neck1'] = dict(r=(-.35 * pitch, 0, 0))
        p['neck2'] = dict(r=(-.05 * pitch, 0, 0))
        p['head'] = dict(r=(-.42 * pitch, 0, 0))

    def flying(t, power, z=0.):
        a = tau * t
        p = base(1)
        air(p, 58, z - .10 * sin(a - .35) * power)
        flap(p, 10 + 40 * sin(a) * power, 4 + 26 * sin(a - .95) * power, 14 + 28 * sin(a - 1.35) * power, -10 * cos(a) * power, 0, 4)
        p['mask'] = dict(r=(MASK_DOWN, 0, 0), s=1.16)
        lids(p, -46)
        eyes(p, 4, 0, 1.18)
        p['ruff'] = dict(s=1.02, r=(5 * sin(a - 1), 0, 0))
        for k, n in enumerate('LR'):  # he swims
            q = p['shin.' + n]['r']
            p['shin.' + n] = dict(r=(q[0] + 16 * sin(a * 2 + pi * k), 0, 0))
            q = p['foot.' + n]['r']
            p['foot.' + n] = dict(r=(q[0] + 20 * sin(a * 2 + pi * k - .8), 0, q[2]))
        return p

    def fly(t, i):
        return flying(t, 1.)

    def glide(t, i):
        p = flying(0, 0)
        w, v = wave(t), wave(t, 2, .2)
        p['body'] = dict(r=(58 + 1.5 * v, 5 * w, 0), t=(0, -.05, .04 * v))
        for n, s in (('L', 1), ('R', -1)):
            p['wing1.' + n] = dict(r=(0, -s * (15 + 2.5 * v) + 5 * w, s * 4), s=1, free=True)
            p['wing2.' + n] = dict(r=(0, -s * (3 + 1.5 * v), 0))
            p['tip.' + n] = dict(r=(0, -s * (20 + 5 * wave(t, 4, .1 * s)), 0))
            k = 0 if s > 0 else pi
            p['shin.' + n] = dict(r=(-13 + 13 * sin(tau * t * 5 + k), 0, 0))
            p['foot.' + n] = dict(r=(60 + 18 * sin(tau * t * 5 + k - .8), 0, s * 9))
        look = keys(t, (0, 0), (.2, 24), (.45, 24), (.6, -24), (.85, -24), (1, 0))
        h = p['head']['r']
        p['head'] = dict(r=(h[0] + 8 * abs(look) / 24, 0, look))
        return p

    def takeoff(t, i):
        """Two big flaps while the flippers run on the spot, and up. Starts from the end of Wave."""
        frame = i
        a = wave_(1, 54)
        p = flying((frame / 15) % 1, 1.15, 0)
        rise = smooth(8, 30, frame)
        p['body'] = dict(r=(mix(-20, 58, rise), 0, 0), t=(0, -.05 * rise, -.12 * pulse(frame, 0, 8) + mix(.10 * abs(sin(frame * .9)), 0, rise) * smooth(5, 9, frame) + (-.10 * sin(tau * (frame / 15) - .35)) * rise))
        if rise < 1:
            q = {}
            for k, (n, s) in enumerate((('L', 1), ('R', -1))):
                run = sin(frame * 1.25 + pi * k)
                p['thigh.' + n] = dict(r=(mix(44 * run, -14 - .55 * 58, rise), 0, 0))
                p['shin.' + n] = dict(r=(mix(-26 + 26 * run, 10 - .40 * 58, rise), 0, 0))
                p['foot.' + n] = dict(r=(mix(14 * run, 60, rise), 0, s * 9))
        f = smooth(0, 6, frame)
        if frame > 24:
            p = blend(p, flying(0, 1.), smooth(24, 30, frame))
        return blend(a, p, f) if f < 1 else p

    def land(t, i):
        """Comes in with his flippers first, brakes, and pretends nothing happened."""
        fr = i
        p = flying((fr / 10) % 1, .95 * smooth(0, 5, fr) + .001)
        k = smooth(0, 9, fr)
        air(p, mix(58, -26, k), 0)
        for n, s in (('L', 1), ('R', -1)):
            p['thigh.' + n] = dict(r=(mix(-46, 42, k), 0, 0))
            p['shin.' + n] = dict(r=(mix(-13, -18, k), 0, 0))
            p['foot.' + n] = dict(r=(mix(60, -34, k), 0, s * 9))
        end = sit(0, 0)
        if fr < 14:
            return blend(flying(fr / 30, 1.), p, smooth(0, 5, fr)) if fr < 5 else p
        f = smooth(14, 22, fr)
        q = blend(p, end, f)
        squash = pulse(fr, 17, 27)
        b = q['body']
        q['body'] = dict(t=b['t'] + V((0, 0, -.10 * squash)), r=b['r'], s=V((1 + .08 * squash, 1 + .08 * squash, 1 - .13 * squash)))
        up = smooth(26, 36, fr)
        q['mask'] = dict(r=(MASK_DOWN * (1 - up), 0, 0), s=1 + .16 * (1 - up))
        if fr > 20:
            g = {}
            g['body'] = q['body']
            stand(g)
            for n in 'LR':
                for b in ('thigh.', 'shin.', 'foot.'):
                    q[b + n] = g[b + n]
        for n in 'LR':
            q['lid.' + n] = dict(r=(mix(-46, -6 if n == 'L' else 2, smooth(24, 36, fr)), 0, 0))
        return q

    r.clip('SitIdle', 180, sit, 'Hunched, bored, looks left and right, taps a flipper', True)
    r.clip('MaskOn', 54, wave_, 'Hears the car and thinks the sea is here: neck up, mask on, wings ready', False)
    r.clip('TakeOff', 30, takeoff, 'Runs on the spot in his flippers, then up. Starts where MaskOn ends, ends where Fly starts', False)
    r.clip('Fly', 30, fly, 'Big slow beats, and he kicks with his flippers', True)
    r.clip('FlyGlide', 120, glide, 'Circles on the wind, still kicking', True)
    r.clip('Land', 42, land, 'Flippers first, then the mask goes back up. Ends where SitIdle starts', False)


def build(scene, mat):
    rig = Rig(NAME, BONES, scene)
    levels(scene, rig, mat, NAME, make)
    poses(rig)
    return rig
