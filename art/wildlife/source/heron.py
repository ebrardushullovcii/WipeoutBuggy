"""The heron. She stands in water for a living and hates wet feet, so she wears rubber boots. When a car comes she's a reed."""
from kit import *

NAME, FLOOR = 'Heron', 0
LINKS = (('StandIdle', 'Startle'), ('Startle', 'ReedIdle'), ('ReedIdle', 'TakeOff'), ('TakeOff', 'Fly'), ('Fly', 'Land'), ('Land', 'StandIdle'))
STANDS = ('StandIdle', 'Startle', 'ReedIdle')
SLATE, BLUE, PALE, WHITE, INK = '3c5470', '7fa3bf', 'c3d9e4', 'fdf6e8', '1d2740'
BILL, BILL2, BOOT, BOOT2, SOLE, LEG = 'ffb42e', 'ee7d22', 'ffd02e', 'f2a916', 'e8503f', '8b7a58'
NECK = (0, -.30, 1.42)

BONES = {
    'root': ((0, 0, 0), None),
    'body': ((0, .06, 1.22), 'root'),
    'neck1': (NECK, 'body'),
    'neck2': ((0, -.30, 1.66), 'neck1'),
    'neck3': ((0, -.30, 1.90), 'neck2'),
    'neck4': ((0, -.30, 2.12), 'neck3'),
    'head': ((0, -.30, 2.30), 'neck4'),
    'jaw': ((0, -.44, 2.345), 'head'),
    'eye.L': ((.098, -.425, 2.425), 'head'), 'eye.R': ((-.098, -.425, 2.425), 'head'),
    'lid.L': ((.098, -.425, 2.425), 'head'), 'lid.R': ((-.098, -.425, 2.425), 'head'),
    'crest': ((0, -.20, 2.47), 'head'),
    'bib': ((0, -.42, 1.36), 'body'),
    'tail': ((0, .52, 1.10), 'body'),
    'fold.L': ((.20, -.20, 1.42), 'body'), 'fold.R': ((-.20, -.20, 1.42), 'body'),
    'wing1.L': ((.20, -.12, 1.40), 'body'), 'wing2.L': ((.78, -.20, 1.44), 'wing1.L'), 'tip.L': ((1.24, -.26, 1.45), 'wing2.L'),
    'wing1.R': ((-.20, -.12, 1.40), 'body'), 'wing2.R': ((-.78, -.20, 1.44), 'wing1.R'), 'tip.R': ((-1.24, -.26, 1.45), 'wing2.R'),
    'thigh.L': ((.13, .10, 1.06), 'body'), 'shin.L': ((.13, .20, .66), 'thigh.L'), 'foot.L': ((.13, .10, .16), 'shin.L'),
    'thigh.R': ((-.13, .10, 1.06), 'body'), 'shin.R': ((-.13, .20, .66), 'thigh.R'), 'foot.R': ((-.13, .10, .16), 'shin.R'),
}


def make(f):
    rng = Random(5)
    # ---- body, a plump drop
    def coat(u, a, p):
        c = ramp(SLATE, BLUE, BLUE, PALE)(u)
        return mix(c, paint(WHITE), .85 * smooth(-.25, -.8, sin(a)) * smooth(.15, .5, u))
    f.tube([(0, .66, 1.05), (0, .48, 1.11), (0, .18, 1.17), (0, -.10, 1.27), (0, -.28, 1.38), (0, -.33, 1.50)],
           [(.05, .04), (.17, .14), (.31, .27), (.33, .29), (.23, .21), (.11, .10)], coat, 'body', 18, 10)
    if f.lod < 2:
        f.skin()
        for row, (y, w, many) in enumerate(((.40, .9, 4), (.24, 1.0, 5), (.08, 1.0, 5), (-.08, .95, 5))):  # the back
            for i in range(many):
                a = ((i + .5 + .5 * (row % 2)) / many * 2 - 1) * w
                f.tile((sin(a) * .9, y - .1, 1.2 + .9 * cos(a)), (0, y, 1.18), (0, 1, -.15), .22, .074, ramp('5b7996', BLUE, 'a8c4d6'), 'body', .10)
        for row, (z, y, w, many) in enumerate(((1.10, .10, .9, 5), (1.17, -.02, 1.0, 6), (1.26, -.12, 1.0, 6))):  # the chest
            for i in range(many):
                a = ((i + .5 + .5 * (row % 2)) / many * 2 - 1) * w
                f.tile((sin(a) * .9, y - .9 * cos(a), z - .25), (0, y, z), (0, .3, -1), .17, .062, ramp('d9dfe2', WHITE, 'fffaf0'), 'body', .10)
    # long thin plumes on the chest
    for i in range((7, 5, 0, 0)[f.lod]):
        k = i / (6 if f.lod == 0 else 4) * 2 - 1
        f.feather((k * .10, -.415 + .05 * k * k, 1.42), (k * .19, -.50 + .10 * k * k, 1.06 + .09 * abs(k)), .036, ramp(PALE, WHITE, PALE), 'bib', V((0, -1, .2)), .35, .10, 4, 3, start=.8)
    # ---- tail
    for i in range(5 if f.lod < 2 else 3):
        k = i / (4 if f.lod < 2 else 2) * 2 - 1
        f.feather((k * .07, .50, 1.11), (k * .19, .92 - .06 * abs(k), .98), .075 if f.lod < 2 else .12, ramp(BLUE, SLATE, INK), 'tail', Z, .16, .03)
    # ---- the neck, straight in the file. White in front with a row of black dashes
    def throat(u, a, p):
        front = smooth(.15, .75, -sin(a - 0)) if False else smooth(.02, .09, -(p.y + .30))
        c = mix(mix(paint(BLUE), paint(PALE), .35), paint(WHITE), front)
        return c
    who = chain(['neck1', 'neck2', 'neck3', 'neck4', 'head'], [0, .27, .53, .77, .97], .8)
    f.tube([(0, -.27, 1.38), (0, -.30, 1.55), (0, -.30, 1.80), (0, -.30, 2.05), (0, -.30, 2.33)], [(.150, .165), (.112, .118), (.088, .092), (.082, .086), (.092, .098)], throat, lambda u, p: who((p.z - 1.42) / .90), 12, 18, Y, caps=(0, 0))
    if f.lod < 2:
        for i in range(8):
            z = 1.55 + i * .092
            u = (z - 1.42) / .90
            r = spline([(.165,), (.118,), (.092,), (.086,), (.098,)], (z - 1.38) / .95)[0]
            for s in (-1, 1):
                x = s * (.030 + .004 * (i % 2))
                f.tube([(x, -.304 - r, z + .030), (x * 1.1, -.307 - r, z - .030)], [(.012, .008), (.008, .006)], INK, who(u), 4, 2, Y, 1)
    # ---- head
    f.ball((0, -.36, 2.395), (.140, .205, .128), lambda u, a, p: mix(paint(WHITE), paint(WHITE), 1), 'head', 14, 8)
    for s in (-1, 1):
        f.eye((s * .098, -.425, 2.425), .086, 'eye.L' if s > 0 else 'eye.R', 'lid.L' if s > 0 else 'lid.R', ('d2571c', 'ffc93a'), ramp('5b7996', BLUE), V((s * .42, -1, -.04)))
        # the black brow that runs back into two plumes
        f.tube([(s * .060, -.520, 2.525), (s * .125, -.440, 2.545), (s * .125, -.300, 2.515), (s * .070, -.170, 2.470)], [(.014, .014), (.030, .026), (.036, .034), (.030, .030)], INK, 'head', 6, 7, Z, 2)
        f.feather((s * .055, -.20, 2.475), (s * .130, .34, 2.30 + .03 * s), .030, INK, 'crest', Z, .5, .10, 4, 5, 2, start=.9)
    f.tube([(0, -.50, 2.500), (0, -.38, 2.535), (0, -.22, 2.490)], [(.050, .014), (.066, .016), (.040, .012)], ramp(WHITE, PALE), 'head', 7, 4, Z, 1)
    f.tube([(0, -.50, 2.395), (0, -.66, 2.385), (0, -.88, 2.360), (0, -1.10, 2.330)], [(.066, .056), (.050, .042), (.030, .026), (.004, .004)], ramp((BILL2, 0), (BILL, .25), (BILL, .7), (BILL2, 1)), 'head', 10, 7, Z, 3, .4)
    f.tube([(0, -.48, 2.345), (0, -.66, 2.345), (0, -.88, 2.332), (0, -1.07, 2.318)], [(.054, .030), (.040, .024), (.024, .015), (.003, .003)], ramp(BILL2, 'd8601c'), 'jaw', 8, 5, Z, 2, .3)
    # ---- folded wings
    for s, n in ((1, 'L'), (-1, 'R')):
        P = lambda x, y, z: V((s * x, y, z))
        b, before = 'fold.' + n, len(f.f)
        f.tube([P(.17, -.28, 1.40), P(.27, -.18, 1.39), P(.335, .06, 1.27), P(.29, .34, 1.13), P(.17, .62, 1.03), P(.06, .82, .98)], [(.03, .05), (.075, .13), (.075, .18), (.065, .15), (.045, .09), (0, 0)],
               lambda u, a, p: mix(paint(BLUE), paint(SLATE), smooth(.35, .8, u)), b, 11, 9, V((0, .4, .9)))
        if f.lod < 2:
            f.skin(before)
            for row, (many, u0, u1, long, wide, cols) in enumerate(((5, .30, .88, .34, .070, (SLATE, INK, INK)), (5, .16, .64, .24, .072, (SLATE, '5b7996', '6d8dab')), (4, .06, .42, .19, .070, (BLUE, '9dbdd2', PALE)))):
                for i in range(many):
                    c = V(spline([(.27, -.18, 1.39), (.335, .06, 1.27), (.29, .34, 1.13), (.17, .62, 1.03)], mix(u0, u1, i / (many - 1)))) + V((0, .02, .045)) * (row - 1)
                    f.tile((s * 1.2, c.y - .05, c.z + .12), (0, c.y, c.z), (0, .90, -.42), long, wide, ramp(*cols), b, .10, dome=.30)
            for i in range(3):  # loose plumes over the back
                f.feather(P(.20 - .04 * i, -.05 + .05 * i, 1.43), P(.24 - .05 * i, .66 + .06 * i, 1.13 + .02 * i), .034, ramp(PALE, WHITE, PALE), b, P(1, 0, 1), .4, .10, 4, 4)
        # ---- open wings
        w1, w2, tip = 'wing1.' + n, 'wing2.' + n, 'tip.' + n
        arm = lambda u, p: chain([w1, w2, tip], [0, .47, .86], .35)(u)
        f.tube([P(.10, -.06, 1.39), P(.40, -.13, 1.42), P(.78, -.18, 1.44), P(1.06, -.25, 1.45), P(1.30, -.28, 1.45), P(1.46, -.23, 1.45)], [(.15, .085), (.135, .070), (.100, .052), (.085, .042), (.058, .030), (0, 0)],
               lambda u, a, p: mix(paint(PALE), paint(BLUE), .3 + .7 * smooth(.1, .7, u)) * (1 + .12 * sin(a)), arm, 9, 9)
        many = (8, 6, 4, 3)[f.lod]
        for i in range(many):
            q = i / (many - 1)
            x = mix(.20, 1.14, q)
            f.feather(P(x, -.06 - .08 * q, 1.405 + .03 * q), P(x + .04 + .09 * q, .46 - .05 * q + .04 * sin(pi * q), 1.39 + .02 * q), .080 * 8 / many, ramp(BLUE, SLATE, INK), w1 if x < .70 else w2, Z, .10, .05, start=.8)
        many = (6, 6, 5, 3)[f.lod]
        for i in range(many):
            q = i / (many - 1)
            a = radians(mix(66, -8, q))
            f.feather(P(1.16 + .10 * q, -.16 - .08 * q, 1.445), P(1.19 + .10 * q + cos(a) * mix(.44, .60, q), -.16 - .08 * q + sin(a) * mix(.50, .56, q), 1.47 + .04 * q), .060 * (1, 1, 1.2, 1.9)[f.lod], ramp(SLATE, INK, '10172a'), tip, Z, .13, .07)
        many = (7, 5, 0, 0)[f.lod]
        for i in range(many):
            q = i / (many - 1)
            x = mix(.24, 1.20, q)
            f.feather(P(x, -.14 - .07 * q, 1.460 - .01 * q), P(x + .04 + .05 * q, .15 - .08 * q, 1.440), .085, ramp(BLUE, '9dbdd2', PALE), w1 if x < .70 else w2, Z, .16, .07, 4, 2, 1, start=.8)
        # ---- legs like sticks with knots, in big rubber boots
        th, sh, ft = 'thigh.' + n, 'shin.' + n, 'foot.' + n
        f.tube([P(.12, .08, 1.18), P(.13, .12, 1.02), P(.13, .16, .86)], [(.115, .125), (.085, .090), (.030, .030)], ramp(PALE, WHITE), th, 9, 5, Y, caps=(0, 0))
        f.tube([P(.13, .14, .92), P(.13, .20, .66)], [.026, .028], LEG, th, 6, 2, Y, 3)
        f.ball(P(.13, .20, .66), (.042, .046, .046), 'a08c62', sh, 8, 5, upto=2)
        f.tube([P(.13, .20, .66), P(.13, .15, .40), P(.13, .10, .20)], [.028, .024, .030], LEG, sh, 6, 3, Y, 3)
        boot = lambda u, a, p: mix(paint(BOOT2), paint(BOOT), smooth(.05, .3, p.z)) * (1.08 if p.y < 0 else 1)
        f.tube([P(.13, .110, .475), P(.13, .105, .455), P(.13, .100, .30), P(.13, .095, .16), P(.13, .10, .065)], [(.090, .096), (.098, .105), (.086, .092), (.082, .092), (.090, .100)], boot, ft, 12, 6, Y, 3, .75, caps=(0, 2))
        f.ball(P(.13, .108, .452), (.086, .092, .012), '4a3a20', ft, 12, 3, upto=1)
        f.tube([P(.13, .110, .485), P(.13, .107, .440)], [(.105, .112), (.105, .112)], WHITE, ft, 12, 1, Y, 1, .6, caps=(0, 0))
        f.tube([P(.13, .17, .085), P(.13, .06, .105), P(.132, -.10, .095), P(.135, -.24, .080), P(.135, -.315, .065)], [(.085, .055), (.092, .080), (.100, .074), (.092, .056), (.045, .025)], boot, ft, 11, 7, Z, 3, .75)
        f.tube([P(.13, .215, .022), P(.13, .10, .022), P(.133, -.12, .022), P(.136, -.27, .022), P(.136, -.345, .022)], [(.055, .022), (.104, .022), (.114, .022), (.104, .022), (.050, .022)], SOLE, ft, 8, 6, Z, 2, .3)


def poses(r):
    HIDE = .001
    REST_HEAD = V((0, -.30, 2.30))

    def base(open_=0.):
        p = {}
        for n in 'LR':
            p['fold.' + n] = dict(s=max(HIDE, 1 - open_))
            p['wing1.' + n] = dict(s=max(HIDE, open_), free=True)
        return p

    def neck(p, s1, look=0., head=0., reach=0., roll=0.):
        """s1: how deep the S is. 0 is straight up like a reed, 1 is resting. head: her own nod on top of level."""
        a = (22, -62, -18, 62)
        x = [k * s1 for k in a]
        for i, k in enumerate(x):
            p['neck%d' % (i + 1)] = dict(r=(k, 0, look * (.05, .10, .15, .20)[i]), t=(0, 0, reach * .05))
        tilt = p.get('body', {}).get('r', (0, 0, 0))[0]
        p['head'] = dict(r=(-sum(x) - tilt + head, roll, look * .5))

    def lids(p, deg):
        for n in 'LR':
            p['lid.' + n] = dict(r=(deg, 0, 0))

    def eyes(p, x=0, l=0, rr=None, s=1.):
        for n in 'LR':
            p['eye.' + n] = dict(r=(x, 0, l if n == 'L' or rr is None else rr), s=s)
            p.setdefault('lid.' + n, {})['s'] = s

    def one_leg(p, tuck=1., x=.05, shake=0.):
        """Weight on her right boot. The other one is pulled up out of the wet."""
        r.leg(p, 'thigh.R', 'shin.R', 'foot.R', (-x, .06, .16), (0, 0, 0), Y)
        r.leg(p, 'thigh.L', 'shin.L', 'foot.L', (.13 - .01 * tuck, .10 - .16 * tuck, .16 + .42 * tuck), (-30 * tuck + shake, 0, 6), Y)

    def flap(p, up, bend, tip, turn=0., sweep=0.):
        for n, s in (('L', 1), ('R', -1)):
            k = p.get('wing1.' + n, {})
            p['wing1.' + n] = dict(r=(turn, -s * up, s * sweep), s=k.get('s', 1), free=True)
            p['wing2.' + n] = dict(r=(0, -s * bend, 0))
            p['tip.' + n] = dict(r=(0, -s * tip, 0))

    def stand(t, i):
        p = base()
        b = wave(t, 2)
        p['body'] = dict(r=(-4 + .8 * b, 3, 0), t=(-.06, 0, .004 * b), s=(1 + .012 * b, 1, 1 + .012 * b))
        # She checks her boot, sighs, and looks at the lake
        down = keys(t, (.42, 0), (.50, 1), (.66, 1), (.74, 0))
        look = keys(t, (0, 0), (.08, 0), (.13, -34), (.30, -34), (.36, 0), (.44, 0), (.50, 18), (.66, 18), (.74, 0), (1, 0))
        neck(p, 1 + .05 * b, look, 4 + 36 * down)
        lids(p, mix(-14, 62, max(pulse(t, .20, .225), pulse(t, .56, .585), pulse(t, .86, .885), pulse(t, .90, .925))) + 10 * down)
        eyes(p, 3 + 8 * down, look * .2)
        p['crest'] = dict(r=(4 * b + 10 * down, 0, 0))
        p['bib'] = dict(r=(3 * wave(t, 2, .3), 0, 0))
        drip = smooth(.52, .55, t) * smooth(.66, .63, t)
        one_leg(p, 1 + .06 * b, .05, 16 * wave(t, 26) * drip)
        return p

    def reed(t, i, enter=1.):
        """Straight as a stick, bill to the sky. Nobody here but us reeds. One eye checks whether it works."""
        p = base()
        k = enter
        sway = 3.2 * wave(t, 1) * k
        p['body'] = dict(r=(-4 - 24 * k, 3 + .5 * sway, 0), t=(-.06, 0, .03 * k), s=(1 - .10 * k, 1 - .04 * k, 1 + .05 * k))
        neck(p, 1 - k, 0, -66 * k, 1.1 * k)
        for j in range(1, 5):
            q = p['neck%d' % j]
            q['r'] = (q['r'][0] + (6 if j == 1 else 0) * k, sway * .5, 0)
            q['s'] = (1 - .16 * k, 1 - .16 * k, 1)
        # the S leans on the body, so stand it up again
        q = p['neck1']['r']
        p['neck1']['r'] = (q[0] + 26 * k, q[1], q[2])
        p['head']['r'] = (-sum(p['neck%d' % j]['r'][0] for j in range(1, 5)) - p['body']['r'][0] - 70 * k, 0, 0)
        peek = keys(t, (.22, 0), (.27, 1), (.42, 1), (.45, -1), (.62, -1), (.66, 0)) * k
        lids(p, mix(-14, -52, k))
        eyes(p, 52 * k, 34 * peek, 34 * peek, 1 + .12 * k)
        p['crest'] = dict(r=(52 * k, 0, 0))
        p['bib'] = dict(r=(6 * k, 0, 0))
        one_leg(p, 1 + .25 * k, .05)
        return p

    def startle(t, i):
        """Sees the car. Every feather up, then straight into being a reed."""
        k = keys(t, (.0, 0), (.16, -.12), (.42, 1.10), (.55, .96), (.70, 1))
        jolt = pulse(t, .02, .30)
        p = reed(0, 0, clamp(k, -.2, 1.12))
        p['fold.L'] = dict(s=1, r=(0, -16 * jolt, 0))
        p['fold.R'] = dict(s=1, r=(0, 16 * jolt, 0))
        s = 1 + .30 * jolt + .12 * clamp(k)
        for n in 'LR':
            p['eye.' + n]['s'] = p['lid.' + n]['s'] = s
        p['jaw'] = dict(r=(24 * jolt, 0, 0))
        return r.blend(stand(0, 0), p, smooth(0, 4, i))

    def flying(t, power=1., z=0.):
        a = tau * t
        p = base(1)
        p['body'] = dict(r=(6 + 3 * sin(a + 1), 0, 0), t=(0, 0, z - .09 * sin(a - .4) * power))
        flap(p, 10 + 38 * sin(a) * power, 2 + 24 * sin(a - .95) * power, 10 + 26 * sin(a - 1.4) * power, -12 * cos(a) * power, 2)
        neck(p, 1.12 + .05 * sin(a), 0, 4 - 4 * sin(a - .5))
        lids(p, -16)
        eyes(p, 2)
        p['crest'] = dict(r=(16 + 8 * sin(a - 1.4), 0, 0))
        p['bib'] = dict(r=(40 + 10 * sin(a - 1), 0, 0))
        for k, n in enumerate('LR'):  # the legs trail behind and the boots are heavy
            w = 5 * sin(a - .9 + k)
            p['thigh.' + n] = dict(r=(70 + w, 0, 0))
            p['shin.' + n] = dict(r=(-4 + w - 8 * sin(a - 1.3), 0, 0))
            p['foot.' + n] = dict(r=(26 + 12 * sin(a - 1.8 + k), 0, (5, -5)[k]))
        return p

    def fly(t, i):
        return flying(t)

    def glide(t, i):
        p = flying(0, 0)
        w = wave(t)
        p['body'] = dict(r=(5, 6 * w, 0), t=(0, 0, .03 * wave(t, 2)))
        flap(p, 13 + 2 * wave(t, 2), 2, 14 + 5 * wave(t, 3), 0, 4)
        look = keys(t, (.1, 0), (.25, 26), (.5, 26), (.65, -20), (.85, -20), (1, 0))
        neck(p, 1.12, look, 10 * abs(look) / 26)
        one = keys(t, (.40, 0), (.45, 1), (.70, 1), (.76, 0))  # is that boot loose?
        p['foot.L'] = dict(r=(26 + 22 * one * wave(t, 16), 0, 5))
        return p

    blend = r.blend

    def takeoff(t, i):
        """Gives up on being a reed. Runs three steps in the boots and is gone. Ends where Fly starts."""
        end = flying((i - 34) / 24 % 1, 1.1 if i < 28 else mix(1.1, 1, smooth(28, 34, i)))
        run = i / 34
        p = dict(end)
        rise = smooth(16, 32, i)
        p['body'] = dict(r=(mix(-14, end['body']['r'][0], rise), 0, 0), t=(0, 0, mix(.05 * abs(sin(i * .62)) - .06, end['body']['t'][2], rise)))
        neck(p, mix(.45, 1.12, rise), 0, 4)
        lids(p, mix(-52, -16, rise))
        eyes(p, 2, 0, None, 1 + .16 * (1 - rise))
        p['crest'] = dict(r=(mix(-10, 16, rise), 0, 0))
        p['jaw'] = dict(r=(26 * smooth(4, 8, i) * smooth(26, 18, i), 0, 0))
        q = dict(body=p['body'])
        for k, (n, s) in enumerate((('L', 1), ('R', -1))):
            a = i * .62 + pi * k
            r.leg(q, 'thigh.' + n, 'shin.' + n, 'foot.' + n, (s * .13, .10 - .30 * cos(a), .16 + .26 * max(0, sin(a))), (-22 * cos(a) - 14 * max(0, sin(a)), 0, s * 4), Y)
        for n in 'LR':
            for b in ('thigh.', 'shin.', 'foot.'):
                p[b + n] = q[b + n]
        p = blend(p, end, rise) if rise else p
        f = smooth(0, 5, i)
        return blend(reed(1, 0), p, f) if f < 1 else p

    def land(t, i):
        """Boots first, one hop, shakes off a drop, and stands on one leg as if she had always been there."""
        k = smooth(0, 10, i)
        p = flying(i / 12 % 1, 1. * smooth(26, 14, i) + .01)
        p['body'] = dict(r=(mix(6, -26, k), 0, 0), t=(0, 0, .12 * k * smooth(20, 14, i)))
        neck(p, mix(1.12, .7, k), 0, 6)
        for q, (n, s) in enumerate((('L', 1), ('R', -1))):
            p['thigh.' + n] = dict(r=(mix(70, -10, k), 0, 0))
            p['shin.' + n] = dict(r=(mix(-4, 14, k), 0, 0))
            p['foot.' + n] = dict(r=(mix(26, 18, k), 0, s * 5))
        lids(p, -30)
        end = stand(0, 0)
        if i < 14:
            return blend(flying(i / 24), p, smooth(0, 5, i)) if i < 5 else p
        f = smooth(14, 26, i)
        q = blend(p, end, f)
        dip = pulse(i, 17, 30)
        g = dict(body=dict(r=(mix(-26, -4, f), 3 * f, 0), t=(-.06 * f, 0, -.12 * dip + .12 * smooth(20, 14, i))))
        q['body'] = g['body']
        up = smooth(28, 38, i)
        r.leg(g, 'thigh.R', 'shin.R', 'foot.R', (mix(-.13, -.05, f), .06, .16), (0, 0, 0), Y)
        r.leg(g, 'thigh.L', 'shin.L', 'foot.L', (.13 - .01 * up, .10 - .16 * up, .16 + .42 * up), (-30 * up + 20 * sin(i * 2.6) * pulse(i, 34, 46), 0, 6), Y)
        if i >= 17:
            for n in 'LR':
                for b in ('thigh.', 'shin.', 'foot.'):
                    q[b + n] = g[b + n]
        return q

    r.clip('StandIdle', 210, stand, 'On one leg, keeps the other boot out of the wet, checks it and shakes it', True)
    r.clip('Startle', 24, startle, 'Sees the car and turns into a reed. Starts at StandIdle, ends where ReedIdle starts', False)
    r.clip('ReedIdle', 120, reed, 'Straight up, bill to the sky, sways like the others. Only the eyes move', True)
    r.clip('TakeOff', 34, takeoff, 'Runs three steps in the boots and flies. Starts at ReedIdle, ends where Fly starts', False)
    r.clip('Fly', 24, fly, 'Neck in an S, heavy boots behind', True)
    r.clip('FlyGlide', 120, glide, 'Checks whether a boot is loose', True)
    r.clip('Land', 48, land, 'Boots first, one hop, then up on one leg. Ends where StandIdle starts', False)


def build(scene, mat):
    rig = Rig(NAME, BONES, scene)
    levels(scene, rig, mat, NAME, make)
    poses(rig)
    return rig
